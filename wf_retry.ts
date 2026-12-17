export interface RetryPolicy {
  maxAttempts: number;
  baseMs: number;
  factor: number;
  maxMs: number;
}

export function delayMs(policy: RetryPolicy, attempt: number): number | null {
  if (!Number.isInteger(attempt) || attempt < 1) {
    throw new RangeError('attempt must be an integer of at least 1');
  }
  if (attempt >= policy.maxAttempts) return null;
  let v = Math.floor(policy.baseMs * policy.factor ** (attempt - 1));
  if (policy.maxMs > 0 && v > policy.maxMs) v = policy.maxMs;
  return v;
}
