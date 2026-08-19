import { Test } from '@nestjs/testing';
import { ConflictException, NotFoundException } from '@nestjs/common';
import { PaymentService } from './payment.service';
import { OrderRepository } from './order.repository';
import { GatewayClient } from './gateway.client';
import { Order, OrderStatus } from './schemas/order.schema';

/**
 * C3 -- the first test is the double charge: the only defect on the list whose
 * blast radius is irreversible. A fake that mocks the atomicity away would
 * prove nothing, so it keeps the conditional-update semantics the fix relies on.
 */

const ORDER_ID = 'order-1';

class FakeOrderRepository implements Partial<OrderRepository> {
  constructor(private readonly orders: Map<string, Order>) {}

  private transition(orderId: string, from: OrderStatus, changes: Partial<Order>): Order | null {
    const order = this.orders.get(orderId);
    if (!order || order.status !== from) return null;
    Object.assign(order, changes);
    return { ...order };
  }

  claim(orderId: string, idempotencyKey: string): Promise<Order | null> {
    return Promise.resolve(
      this.transition(orderId, 'pending', { status: 'charging', idempotencyKey }),
    );
  }

  markPaid(orderId: string, chargeId: string): Promise<Order | null> {
    return Promise.resolve(this.transition(orderId, 'charging', { status: 'paid', chargeId }));
  }

  release(orderId: string, failureReason: string): Promise<void> {
    this.transition(orderId, 'charging', { status: 'pending', failureReason });
    return Promise.resolve();
  }

  findById(orderId: string): Promise<Order | null> {
    const order = this.orders.get(orderId);
    return Promise.resolve(order ? { ...order } : null);
  }
}

describe('PaymentService', () => {
  let service: PaymentService;
  let orders: Map<string, Order>;
  let charge: jest.Mock;

  const seed = (status: OrderStatus = 'pending'): void => {
    orders.set(ORDER_ID, { customerId: 'cust-1', amount: 4200, status });
  };

  beforeEach(async () => {
    orders = new Map();
    // A slow gateway widens the window a check-then-act implementation loses in.
    charge = jest.fn(() => new Promise((resolve) => setTimeout(() => resolve({ id: 'ch_1' }), 20)));

    const moduleRef = await Test.createTestingModule({
      providers: [
        PaymentService,
        { provide: OrderRepository, useValue: new FakeOrderRepository(orders) },
        { provide: GatewayClient, useValue: { charge } },
      ],
    }).compile();

    service = moduleRef.get(PaymentService);
  });

  it('charges exactly once when two requests race for the same order', async () => {
    seed();

    const results = await Promise.allSettled([
      service.processPayment(ORDER_ID),
      service.processPayment(ORDER_ID),
    ]);

    expect(charge).toHaveBeenCalledTimes(1);
    expect(results.filter((result) => result.status === 'fulfilled')).toHaveLength(1);
    expect(orders.get(ORDER_ID)?.status).toBe('paid');
  });

  it('charges the order amount with an idempotency key', async () => {
    seed();

    await service.processPayment(ORDER_ID);

    expect(charge).toHaveBeenCalledWith({
      customerId: 'cust-1',
      amount: 4200,
      idempotencyKey: `order:${ORDER_ID}`,
    });
  });

  it('is a no-op on an already paid order', async () => {
    seed('paid');

    const order = await service.processPayment(ORDER_ID);

    expect(charge).not.toHaveBeenCalled();
    expect(order.status).toBe('paid');
  });

  it('throws NotFound instead of dereferencing a missing order', async () => {
    await expect(service.processPayment('missing')).rejects.toBeInstanceOf(NotFoundException);
    expect(charge).not.toHaveBeenCalled();
  });

  it('releases the claim when the gateway fails, so the order can be retried', async () => {
    seed();
    charge.mockRejectedValueOnce(new Error('gateway down'));

    await expect(service.processPayment(ORDER_ID)).rejects.toThrow('gateway down');
    expect(orders.get(ORDER_ID)?.status).toBe('pending');

    charge.mockResolvedValueOnce({ id: 'ch_retry' });
    await expect(service.processPayment(ORDER_ID)).resolves.toMatchObject({ status: 'paid' });
  });

  it('never rolls a charged order back to pending when the final write is lost', async () => {
    seed();
    charge.mockImplementationOnce(() => {
      orders.get(ORDER_ID)!.status = 'failed';
      return Promise.resolve({ id: 'ch_orphan' });
    });

    await expect(service.processPayment(ORDER_ID)).rejects.toBeInstanceOf(ConflictException);
    expect(orders.get(ORDER_ID)?.status).not.toBe('pending');
  });
});
