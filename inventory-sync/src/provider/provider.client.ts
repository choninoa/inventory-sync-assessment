import { Injectable } from '@nestjs/common';
import { ConfigService } from '@nestjs/config';
import { ProviderConfig } from '../config/configuration';
import {
  ProviderPermanentError,
  ProviderRateLimitError,
  ProviderUnavailableError,
} from './provider.errors';
import { MetricsService } from '../metrics/metrics.service';

export interface ProductDetail {
  sku: string;
  name: string;
  stock: number;
  price: number;
  warehouse: string;
  updatedAt: string;
}

@Injectable()
export class ProviderClient {
  private readonly config: ProviderConfig;

  constructor(
    config: ConfigService,
    private readonly metrics: MetricsService,
  ) {
    this.config = config.getOrThrow<ProviderConfig>('provider');
  }

  async fetchProduct(sku: string): Promise<ProductDetail> {
    const stop = this.metrics.providerLatency.startTimer();
    let response: Response;

    try {
      response = await fetch(`${this.config.baseUrl}/products/${encodeURIComponent(sku)}`, {
        headers: { authorization: `Bearer ${this.config.apiKey}` },
        // The provider can legitimately take 8s, but an unbounded call would
        // pin a worker slot forever and silently drain our concurrency budget.
        signal: AbortSignal.timeout(this.config.timeoutMs),
      });
    } catch (error) {
      stop({ outcome: 'error' });
      throw new ProviderUnavailableError(`provider unreachable: ${String(error)}`);
    }

    stop({ outcome: String(response.status) });
    this.metrics.providerResponses.inc({ status: String(response.status) });

    if (response.status === 429) throw new ProviderRateLimitError(this.retryAfterMs(response));
    if (response.status >= 500) {
      throw new ProviderUnavailableError(`provider returned ${response.status}`);
    }
    if (!response.ok) throw new ProviderPermanentError(`provider returned ${response.status}`);

    return (await response.json()) as ProductDetail;
  }

  private retryAfterMs(response: Response): number {
    const seconds = Number(response.headers.get('retry-after'));
    return Number.isFinite(seconds) && seconds > 0 ? seconds * 1000 : 1000;
  }
}
