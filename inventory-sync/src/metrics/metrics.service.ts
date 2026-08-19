import { Injectable } from '@nestjs/common';
import { InjectQueue } from '@nestjs/bullmq';
import { Queue } from 'bullmq';
import { Counter, Gauge, Histogram, Registry } from 'prom-client';
import { INVENTORY_DLQ, INVENTORY_QUEUE } from '../config/configuration';

/** B5 -- one metric per question asked during an incident. */
@Injectable()
export class MetricsService {
  private readonly registry = new Registry();

  /** A drop to zero is a provider outage that no error rate would show. */
  readonly webhooksReceived = new Counter({
    name: 'webhooks_received_total',
    help: 'Webhooks accepted by the receiver',
    registers: [this.registry],
  });

  /** What the 3 consuming teams actually feel. The SLO. */
  readonly syncLag = new Histogram({
    name: 'inventory_sync_lag_seconds',
    help: 'Webhook received -> stock persisted',
    buckets: [1, 5, 30, 60, 300, 900],
    registers: [this.registry],
  });

  /** Sustained growth means under-provisioned or provider degraded. */
  readonly queueDepth = new Gauge({
    name: 'inventory_queue_depth',
    help: 'Jobs in the queue by state',
    labelNames: ['state'] as const,
    registers: [this.registry],
  });

  readonly jobsProcessed = new Counter({
    name: 'inventory_jobs_processed_total',
    help: 'Jobs completed, split by applied vs stale',
    labelNames: ['result'] as const,
    registers: [this.registry],
  });

  readonly jobDuration = new Histogram({
    name: 'inventory_job_duration_seconds',
    help: 'Time to process one sync job',
    labelNames: ['result'] as const,
    buckets: [0.5, 1, 2, 4, 8, 12, 30],
    registers: [this.registry],
  });

  /** Should be zero. Anything here is stock we are not serving. */
  readonly jobsDeadLettered = new Counter({
    name: 'inventory_jobs_dead_lettered_total',
    help: 'Jobs that exhausted their retries',
    registers: [this.registry],
  });

  /** Sustained hits mean the limiter is mis-tuned or we share the quota. */
  readonly rateLimitHits = new Counter({
    name: 'provider_rate_limit_hits_total',
    help: '429s received from the provider',
    registers: [this.registry],
  });

  /** Separates "they are slow" from "we are slow". */
  readonly providerLatency = new Histogram({
    name: 'provider_request_duration_seconds',
    help: 'Latency of the provider detail call',
    labelNames: ['outcome'] as const,
    buckets: [0.5, 1, 2, 4, 8, 10],
    registers: [this.registry],
  });

  readonly providerResponses = new Counter({
    name: 'provider_responses_total',
    help: 'Provider responses by status code',
    labelNames: ['status'] as const,
    registers: [this.registry],
  });

  constructor(
    @InjectQueue(INVENTORY_QUEUE) private readonly queue: Queue,
    @InjectQueue(INVENTORY_DLQ) private readonly deadLetter: Queue,
  ) {}

  async scrape(): Promise<string> {
    const counts = await this.queue.getJobCounts('waiting', 'active', 'delayed', 'failed');
    for (const [state, value] of Object.entries(counts)) {
      this.queueDepth.set({ state }, value);
    }
    this.queueDepth.set({ state: 'dead-letter' }, await this.deadLetter.getWaitingCount());

    return this.registry.metrics();
  }
}
