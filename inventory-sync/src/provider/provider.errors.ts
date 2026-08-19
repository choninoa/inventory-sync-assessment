/** 429 -- carries how long the provider asked us to wait. */
export class ProviderRateLimitError extends Error {
  constructor(readonly retryAfterMs: number) {
    super(`provider rate limited, retry after ${retryAfterMs}ms`);
  }
}

/** 5xx / timeout -- transient, safe to retry. */
export class ProviderUnavailableError extends Error {}

/** 4xx other than 429 -- retrying will never help. */
export class ProviderPermanentError extends Error {}
