import { IsDateString, IsNotEmpty, IsString } from 'class-validator';

export class StockChangedDto {
  /** Idempotency key (A1). */
  @IsString()
  @IsNotEmpty()
  eventId: string;

  @IsString()
  @IsNotEmpty()
  sku: string;

  /** Provider-side event time. Decides which webhook wins (B4). */
  @IsDateString()
  occurredAt: string;
}
