import { Product } from '../schemas/product.schema';

export class ProductResponseDto {
  sku: string;
  name: string;
  stock: number;
  price: number;
  warehouse: string;
  updatedAt: string;

  static from(product: Product): ProductResponseDto {
    return {
      sku: product.sku,
      name: product.name,
      stock: product.stock,
      price: product.price,
      warehouse: product.warehouse,
      updatedAt: product.providerUpdatedAt.toISOString(),
    };
  }
}
