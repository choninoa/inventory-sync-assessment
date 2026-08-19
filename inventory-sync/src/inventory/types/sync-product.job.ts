export interface SyncProductJob {
  eventId: string;
  sku: string;
  /** Provider event time -- the ordering authority (B4). */
  occurredAt: string;
  /** Ingestion time -- only used for the sync lag metric (B5). */
  receivedAt: string;
}

export type ApplyResult = 'applied' | 'stale';
