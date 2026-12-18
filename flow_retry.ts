export interface RetryPolicy {
  maxAttempts: number;
  baseMs: number;
  factor: number;
  maxMs: number;
}

export function delayMs(policy: RetryPolicy, attempt: number): number | null {
  if (!Number.isInteger(attempt) || attempt < 1) {
    throw new RangeError('attempt must be an integer >= 1');
  }
  if (attempt >= policy.maxAttempts) return null;
  let d = Math.floor(policy.baseMs * Math.pow(policy.factor, attempt - 1));
  if (policy.maxMs > 0 && d > policy.maxMs) d = policy.maxMs;
  return d;
}
