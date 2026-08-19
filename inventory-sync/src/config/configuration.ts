export const INVENTORY_QUEUE = 'inventory-sync';
export const INVENTORY_DLQ = 'inventory-sync-dlq';

export interface ProviderConfig {
  baseUrl: string;
  apiKey: string;
  rateLimitMax: number;
  rateLimitDurationMs: number;
  timeoutMs: number;
}

export interface RedisConfig {
  host: string;
  port: number;
}

export interface AppConfig {
  port: number;
  mongoUri: string;
  redis: RedisConfig;
  webhookSecret: string;
  provider: ProviderConfig;
}

export const configuration = (): AppConfig => ({
  port: Number(process.env.PORT ?? 3000),
  mongoUri: process.env.MONGO_URI ?? 'mongodb://localhost:27017/inventory',
  redis: {
    host: process.env.REDIS_HOST ?? 'localhost',
    port: Number(process.env.REDIS_PORT ?? 6379),
  },
  webhookSecret: process.env.WEBHOOK_SECRET ?? 'dev-secret',
  provider: {
    baseUrl: process.env.PROVIDER_BASE_URL ?? 'http://localhost:4000',
    apiKey: process.env.PROVIDER_API_KEY ?? 'dev-key',
    rateLimitMax: Number(process.env.PROVIDER_RATE_LIMIT_MAX ?? 10),
    rateLimitDurationMs: Number(process.env.PROVIDER_RATE_LIMIT_DURATION_MS ?? 1000),
    timeoutMs: Number(process.env.PROVIDER_TIMEOUT_MS ?? 10000),
  },
});

/**
 * Little's law: 10 req/s x 8 s worst-case latency = 80 calls in flight are
 * needed to keep the provider quota busy. Read at decorator time, so it cannot
 * come from ConfigService.
 */
export const workerOptions = {
  concurrency: Number(process.env.WORKER_CONCURRENCY ?? 80),
  limiter: {
    max: Number(process.env.PROVIDER_RATE_LIMIT_MAX ?? 10),
    duration: Number(process.env.PROVIDER_RATE_LIMIT_DURATION_MS ?? 1000),
  },
};
