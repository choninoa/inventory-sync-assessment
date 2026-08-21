import { Injectable } from '@nestjs/common';
import { InjectQueue } from '@nestjs/bullmq';
import { Queue } from 'bullmq';
import { INVENTORY_QUEUE } from '../config/configuration';
import { StockChangedDto } from './dto/stock-changed.dto';
import { SyncProductJob } from '../inventory/types/sync-product.job';
import { MetricsService } from '../metrics/metrics.service';

/**
 * B1 -- the receiver only enqueues: no provider call, no database write, so it
 * answers in single-digit ms at the 83 webhooks/s peak.
 */
@Injectable()
export class WebhooksService {
  constructor(
    @InjectQueue(INVENTORY_QUEUE) private readonly queue: Queue<SyncProductJob>,
    private readonly metrics: MetricsService,
  ) {}

  async enqueue(dto: StockChangedDto): Promise<void> {
    this.metrics.webhooksReceived.inc();

    await this.queue.add(
      'sync-product',
      { ...dto, receivedAt: new Date().toISOString() },
      {
        // A1 -- BullMQ ignores an add() for an existing id, so a redelivered
        // webhook never becomes a second job. Cheap first layer; the conditional
        // write in ProductRepository is the durable one.
        jobId: dto.eventId,
        attempts: 8,
        // A4 -- full jitter (`jitter: 1` spreads each retry uniformly over
        // [0, 2^n x delay]). Without it every job that failed during the same
        // outage retries in lockstep and knocks the provider over again.
        backoff: { type: 'exponential', delay: 1000, jitter: 1 },
        removeOnComplete: { age: 3600, count: 10_000 },
        removeOnFail: false,
      },
    );
  }
}
