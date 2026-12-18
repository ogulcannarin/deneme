export class UnknownCodeError extends Error {
  constructor(code: string) {
    super(`Bilinmeyen indirim kodu: ${code}`);
    this.name = 'UnknownCodeError';
  }
}

export function cartTotal(items: { price: number; qty: number }[], code?: string): number {
  let total = 0;
  for (const item of items) {
    if (!Number.isInteger(item.qty) || item.qty < 1) {
      throw new RangeError(`qty pozitif tam sayı olmalı: ${item.qty}`);
    }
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

  throw new UnknownCodeError(code);
}
