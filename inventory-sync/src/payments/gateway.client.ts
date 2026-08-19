export interface Charge {
  id: string;
}

export interface ChargeRequest {
  customerId: string;
  amount: number;
  /** Makes a retry a lookup instead of a second charge. */
  idempotencyKey: string;
}

export abstract class GatewayClient {
  abstract charge(request: ChargeRequest): Promise<Charge>;
}
