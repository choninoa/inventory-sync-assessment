import { Test } from '@nestjs/testing';
import { getModelToken } from '@nestjs/mongoose';
import { ProductRepository } from './product.repository';
import { Product } from './schemas/product.schema';
import { ProductDetail } from '../provider/provider.client';

/**
 * B4 -- two webhooks 100 ms apart: the newer provider timestamp wins whichever
 * job finishes last. The fake honours the one filter that matters,
 * `providerUpdatedAt: { $lt }`, and the events are applied in reverse order.
 */

interface UpdateFilter {
  sku: string;
}

interface UpdatePayload {
  $set: Partial<Product>;
  $setOnInsert: { sku: string };
}

class FakeProductModel {
  constructor(private readonly products: Map<string, Product>) {}

  updateOne(
    filter: UpdateFilter,
    update: UpdatePayload,
  ): Promise<{ matchedCount: number; upsertedCount: number }> {
    const stored = this.products.get(filter.sku);

    if (!stored) {
      this.products.set(filter.sku, { ...update.$setOnInsert, ...update.$set } as Product);
      return Promise.resolve({ matchedCount: 0, upsertedCount: 1 });
    }

    if (stored.providerUpdatedAt >= update.$set.providerUpdatedAt!) {
      return Promise.resolve({ matchedCount: 0, upsertedCount: 0 });
    }

    Object.assign(stored, update.$set);
    return Promise.resolve({ matchedCount: 1, upsertedCount: 0 });
  }
}

describe('ProductRepository.applyIfNewer', () => {
  let repository: ProductRepository;
  let products: Map<string, Product>;

  const detail = (stock: number): ProductDetail => ({
    sku: 'SKU-1',
    name: 'Widget',
    stock,
    price: 10,
    warehouse: 'MAD',
    updatedAt: new Date().toISOString(),
  });

  beforeEach(async () => {
    products = new Map();
    const moduleRef = await Test.createTestingModule({
      providers: [
        ProductRepository,
        { provide: getModelToken(Product.name), useValue: new FakeProductModel(products) },
      ],
    }).compile();

    repository = moduleRef.get(ProductRepository);
  });

  it('keeps the newest provider state even when the jobs finish out of order', async () => {
    const older = new Date('2026-08-19T10:00:00.000Z');
    const newer = new Date('2026-08-19T10:00:00.100Z');

    await expect(repository.applyIfNewer(detail(5), 'evt-newer', newer)).resolves.toBe('applied');
    await expect(repository.applyIfNewer(detail(99), 'evt-older', older)).resolves.toBe('stale');

    expect(products.get('SKU-1')).toMatchObject({ stock: 5, lastEventId: 'evt-newer' });
  });

  it('is idempotent: replaying the same event changes nothing', async () => {
    const occurredAt = new Date('2026-08-19T10:00:00.000Z');

    await repository.applyIfNewer(detail(7), 'evt-1', occurredAt);
    await expect(repository.applyIfNewer(detail(7), 'evt-1', occurredAt)).resolves.toBe('stale');

    expect(products.get('SKU-1')?.stock).toBe(7);
  });
});
