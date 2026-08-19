import { Prop, Schema, SchemaFactory } from '@nestjs/mongoose';

/**
 * `charging` is what the original code was missing: without it there is no way
 * to tell "nobody has paid yet" from "a charge is in flight".
 */
export type OrderStatus = 'pending' | 'charging' | 'paid' | 'failed';

@Schema({ collection: 'orders', timestamps: true })
export class Order {
  @Prop({ required: true })
  customerId: string;

  /** The amount belongs to the order, never to the caller. */
  @Prop({ required: true })
  amount: number;

  @Prop({ required: true, enum: ['pending', 'charging', 'paid', 'failed'], default: 'pending' })
  status: OrderStatus;

  @Prop()
  chargeId?: string;

  @Prop()
  idempotencyKey?: string;

  @Prop()
  failureReason?: string;
}

export const OrderSchema = SchemaFactory.createForClass(Order);
