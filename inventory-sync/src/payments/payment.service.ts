import { ConflictException, Injectable, Logger, NotFoundException } from '@nestjs/common';
import { OrderRepository } from './order.repository';
import { GatewayClient } from './gateway.client';
import { Order } from './schemas/order.schema';

/**
 * Derived rather than stored: a retry, or the sweeper that reconciles orders
 * stuck in `charging`, computes the same key from the same order id. The
 * gateway is what enforces the idempotency; this is only the key it keys on.
 */
const idempotencyKeyFor = (orderId: string): string => `order:${orderId}`;

/**
 * Part C -- the original did `read -> if paid return -> charge -> save`, a
 * check-then-act race: two concurrent calls both read `pending` and the
 * customer is charged twice. The fix is to claim the order atomically before
 * anyone talks to the gateway.
 */
@Injectable()
export class PaymentService {
  private readonly logger = new Logger(PaymentService.name);

  constructor(
    private readonly orders: OrderRepository,
    private readonly gateway: GatewayClient,
  ) {}

  async processPayment(orderId: string): Promise<Order> {
    const claimed = await this.orders.claim(orderId);
    if (!claimed) return this.resolveUnclaimed(orderId);

    const chargeId = await this.charge(claimed, orderId);

    const paid = await this.orders.markPaid(orderId, chargeId);
    if (!paid) {
      // Money left the customer but we could not record it. It stays in
      // `charging` for reconciliation -- rolling back to `pending` is exactly
      // what would charge them a second time.
      this.logger.error(`order ${orderId} charged (${chargeId}) but not marked paid`);
      throw new ConflictException('payment recorded out of band, pending reconciliation');
    }

    return paid;
  }

  private async charge(order: Order, orderId: string): Promise<string> {
    try {
      const charge = await this.gateway.charge({
        customerId: order.customerId,
        amount: order.amount,
        idempotencyKey: idempotencyKeyFor(orderId),
      });
      return charge.id;
    } catch (error) {
      await this.orders.release(orderId, (error as Error).message);
      throw error;
    }
  }

  private async resolveUnclaimed(orderId: string): Promise<Order> {
    const order = await this.orders.findById(orderId);
    if (!order) throw new NotFoundException(`order ${orderId} not found`);

    // Paying an already paid order is a no-op, not an error.
    if (order.status === 'paid') return order;

    throw new ConflictException(`order ${orderId} is ${order.status}`);
  }
}
