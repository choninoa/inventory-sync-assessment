import { Prop, Schema, SchemaFactory } from '@nestjs/mongoose';

@Schema({ collection: 'products', timestamps: true })
export class Product {
  @Prop({ required: true, unique: true })
  sku: string;

  @Prop({ required: true })
  name: string;

  @Prop({ required: true })
  stock: number;

  @Prop({ required: true })
  price: number;

  @Prop({ required: true })
  warehouse: string;

  /** Every write is conditional on this moving forward (B4). */
  @Prop({ required: true, index: true })
  providerUpdatedAt: Date;

  @Prop({ required: true })
  lastEventId: string;
}

export const ProductSchema = SchemaFactory.createForClass(Product);
