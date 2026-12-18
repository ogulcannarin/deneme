export class UnknownCodeError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'UnknownCodeError';
  }
}

export function cartTotal(items: { price: number; qty: number }[], code?: string): number {
  // Validate every quantity first, so an invalid qty wins over an unknown code.
  for (const item of items) {
    if (!Number.isInteger(item.qty) || item.qty <= 0) {
      throw new RangeError('qty must be a positive integer');
    }
  }

  let total = 0;
  for (const item of items) {
    total += item.price * item.qty;
  }

  if (code === undefined) {
    return total;
  }

  if (code === 'YUZDE10') {
    return total - Math.floor(total / 10);
  }

  if (code === 'SABIT50') {
    return Math.max(0, total - 50);
  }

  throw new UnknownCodeError(`unknown discount code: ${code}`);
}
