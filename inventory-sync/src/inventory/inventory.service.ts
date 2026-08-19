import { Injectable, NotFoundException } from '@nestjs/common';
import { ProductRepository } from './product.repository';
import { ProductResponseDto } from './dto/product.response.dto';
import { ProviderClient } from '../provider/provider.client';
import { MetricsService } from '../metrics/metrics.service';
import { ApplyResult, SyncProductJob } from './types/sync-product.job';

@Injectable()
export class InventoryService {
  constructor(
    private readonly products: ProductRepository,
    private readonly provider: ProviderClient,
    private readonly metrics: MetricsService,
  ) {}

  /** B1 -- one job: fetch the full detail, then one conditional write. */
  async syncProduct(job: SyncProductJob): Promise<ApplyResult> {
    const detail = await this.provider.fetchProduct(job.sku);
    const result = await this.products.applyIfNewer(detail, job.eventId, new Date(job.occurredAt));

    this.metrics.syncLag.observe((Date.now() - new Date(job.receivedAt).getTime()) / 1000);
    this.metrics.jobsProcessed.inc({ result });

    return result;
  }

  async findBySku(sku: string): Promise<ProductResponseDto> {
    const product = await this.products.findBySku(sku);
    if (!product) throw new NotFoundException(`product ${sku} not found`);
    return ProductResponseDto.from(product);
  }
}
