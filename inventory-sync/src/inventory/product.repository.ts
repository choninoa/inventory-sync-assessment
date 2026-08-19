import { Injectable } from '@nestjs/common';
import { InjectModel } from '@nestjs/mongoose';
import { Model } from 'mongoose';
import { Product } from './schemas/product.schema';
import { ProductDetail } from '../provider/provider.client';
import { ApplyResult } from './types/sync-product.job';

const DUPLICATE_KEY = 11000;

const isDuplicateKey = (error: unknown): boolean =>
  (error as { code?: number }).code === DUPLICATE_KEY;

@Injectable()
export class ProductRepository {
  constructor(@InjectModel(Product.name) private readonly model: Model<Product>) {}

  /**
   * B4 -- the newer provider timestamp wins, whichever job finishes last.
   * The comparison lives inside the query, so check and write are one atomic
   * operation and no competing worker can slip between them.
   */
  async applyIfNewer(
    detail: ProductDetail,
    eventId: string,
    providerUpdatedAt: Date,
  ): Promise<ApplyResult> {
    try {
      const result = await this.model.updateOne(
        {
          sku: detail.sku,
          $or: [
            { providerUpdatedAt: { $lt: providerUpdatedAt } },
            { providerUpdatedAt: { $exists: false } },
          ],
        },
        {
          $set: {
            name: detail.name,
            stock: detail.stock,
            price: detail.price,
            warehouse: detail.warehouse,
            providerUpdatedAt,
            lastEventId: eventId,
          },
          $setOnInsert: { sku: detail.sku },
        },
        { upsert: true },
      );

      return result.matchedCount || result.upsertedCount ? 'applied' : 'stale';
    } catch (error) {
      // Another worker inserted this SKU first: its state is at least as fresh.
      if (isDuplicateKey(error)) return 'stale';
      throw error;
    }
  }

  findBySku(sku: string): Promise<Product | null> {
    return this.model.findOne({ sku }).lean<Product>().exec();
  }
}
