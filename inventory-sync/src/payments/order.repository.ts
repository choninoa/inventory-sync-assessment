import { Injectable } from '@nestjs/common';
import { InjectModel } from '@nestjs/mongoose';
import { Model } from 'mongoose';
import { Order } from './schemas/order.schema';

/**
 * Every state change is a conditional update on the current status, so the
 * check and the write are one atomic operation. That is what stops two
 * concurrent calls from both reaching the gateway.
 */
@Injectable()
export class OrderRepository {
  constructor(@InjectModel(Order.name) private readonly model: Model<Order>) {}

  /** pending -> charging. Returns null if someone else already claimed it. */
  claim(orderId: string, idempotencyKey: string): Promise<Order | null> {
    return this.model
      .findOneAndUpdate(
        { _id: orderId, status: 'pending' },
        { $set: { status: 'charging', idempotencyKey } },
        { new: true },
      )
      .lean<Order>()
      .exec();
  }

  /** charging -> paid. Returns null if the order moved on in the meantime. */
  markPaid(orderId: string, chargeId: string): Promise<Order | null> {
    return this.model
      .findOneAndUpdate(
        { _id: orderId, status: 'charging' },
        { $set: { status: 'paid', chargeId } },
        { new: true },
      )
      .lean<Order>()
      .exec();
  }

  /** charging -> pending, so a failed charge can be retried. */
  async release(orderId: string, failureReason: string): Promise<void> {
    await this.model
      .updateOne(
        { _id: orderId, status: 'charging' },
        { $set: { status: 'pending', failureReason } },
      )
      .exec();
  }

  findById(orderId: string): Promise<Order | null> {
    return this.model.findById(orderId).lean<Order>().exec();
  }
}
