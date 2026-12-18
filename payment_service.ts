export interface ChargeResult {
  paymentId: string;
  status: 'success' | 'failed';
}

export interface RefundResult {
  paymentId: string;
  status: 'refunded';
}

export type Outcome = (orderId: string, amount: number) => boolean;

export class ServiceUnavailableError extends Error {
  constructor(message = 'service unavailable') {
    super(message);
    this.name = 'ServiceUnavailableError';
  }
}

function assertAmount(amount: number): void {
  if (!Number.isFinite(amount) || amount <= 0) {
    throw new RangeError(`invalid amount: ${String(amount)}`);
  }
}

export class PaymentService {
  private readonly charges = new Map<string, ChargeResult>();
  private readonly refundCounts = new Map<string, number>();
  private seq = 0;

  constructor(private readonly outcome?: Outcome) {}

  charge(orderId: string, amount: number): ChargeResult {
    assertAmount(amount);
    const existing = this.charges.get(orderId);
    if (existing !== undefined) {
      return { ...existing };
    }
    const ok = this.outcome === undefined ? true : this.outcome(orderId, amount);
    this.seq += 1;
    const result: ChargeResult = {
      paymentId: `pay-${this.seq}`,
      status: ok ? 'success' : 'failed',
    };
    this.charges.set(orderId, result);
    return { ...result };
  }

  refund(orderId: string, amount: number): RefundResult {
    assertAmount(amount);
    const existing = this.charges.get(orderId);
    let paymentId: string;
    if (existing !== undefined) {
      paymentId = existing.paymentId;
    } else {
      this.seq += 1;
      paymentId = `ref-${this.seq}`;
    }
    this.refundCounts.set(orderId, (this.refundCounts.get(orderId) ?? 0) + 1);
    return { paymentId, status: 'refunded' };
  }

  refundsFor(orderId: string): number {
    return this.refundCounts.get(orderId) ?? 0;
  }
}
