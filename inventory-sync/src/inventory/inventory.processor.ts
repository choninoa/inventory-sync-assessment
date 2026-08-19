import { InjectQueue, OnWorkerEvent, Processor, WorkerHost } from '@nestjs/bullmq';
import { Logger } from '@nestjs/common';
import { Job, Queue, UnrecoverableError, Worker } from 'bullmq';
import { INVENTORY_DLQ, INVENTORY_QUEUE, workerOptions } from '../config/configuration';
import { InventoryService } from './inventory.service';
import { ApplyResult, SyncProductJob } from './types/sync-product.job';
import { ProviderPermanentError, ProviderRateLimitError } from '../provider/provider.errors';
import { MetricsService } from '../metrics/metrics.service';

@Processor(INVENTORY_QUEUE, {
  ...workerOptions,
  // B3 -- a job whose worker died has its lock expire and is picked up again.
  stalledInterval: 30_000,
  maxStalledCount: 3,
  settings: {
    // A4 -- full jitter. Without it every job that failed during the same
    // outage retries in lockstep and knocks the provider over again.
    backoffStrategy: (attemptsMade: number): number =>
      Math.round(Math.random() * Math.min(1000 * 2 ** attemptsMade, 60_000)),
  },
})
export class InventoryProcessor extends WorkerHost {
  private readonly logger = new Logger(InventoryProcessor.name);

  constructor(
    private readonly inventory: InventoryService,
    private readonly metrics: MetricsService,
    @InjectQueue(INVENTORY_DLQ) private readonly deadLetter: Queue<SyncProductJob>,
  ) {
    super();
  }

  async process(job: Job<SyncProductJob>): Promise<ApplyResult> {
    const stop = this.metrics.jobDuration.startTimer();
    try {
      const result = await this.inventory.syncProduct(job.data);
      stop({ result });
      return result;
    } catch (error) {
      stop({ result: 'error' });

      if (error instanceof ProviderRateLimitError) {
        // A4/B2 -- pause the whole worker for Retry-After. Retrying just this
        // job would burn an attempt while the other 79 keep hammering.
        await this.worker.rateLimit(error.retryAfterMs);
        this.metrics.rateLimitHits.inc();
        throw Worker.RateLimitError();
      }

      // A 404 will still be a 404 in eight retries.
      if (error instanceof ProviderPermanentError) throw new UnrecoverableError(error.message);

      // 503 / timeout: bubble up so BullMQ applies the jittered backoff.
      throw error;
    }
  }

  /** A4 -- exhausted jobs are kept and replayable, never discarded. */
  @OnWorkerEvent('failed')
  async onFailed(job: Job<SyncProductJob> | undefined, error: Error): Promise<void> {
    if (!job) return;

    const exhausted = job.attemptsMade >= (job.opts.attempts ?? 1);
    if (!exhausted && !(error instanceof UnrecoverableError)) return;

    await this.deadLetter.add('dead-letter', job.data, {
      jobId: job.data.eventId,
      removeOnComplete: false,
      removeOnFail: false,
    });
    this.metrics.jobsDeadLettered.inc();
    this.logger.error(`dead-lettered ${job.data.eventId} (${job.data.sku}): ${error.message}`);
  }
}
