export class Inventory {
  private readonly stock: Map<string, number> = new Map<string, number>();

  private static checkQty(qty: number): void {
    if (!Number.isInteger(qty) || qty <= 0) {
      throw new RangeError("qty must be a positive integer");
    }
  }

  private static checkSku(sku: string): void {
    if (sku === "") {
      throw new RangeError("sku must not be empty");
    }
  }

  add(sku: string, qty: number): void {
    Inventory.checkSku(sku);
    Inventory.checkQty(qty);
    const current = this.stock.get(sku) ?? 0;
    this.stock.set(sku, current + qty);
  }

  remove(sku: string, qty: number): void {
    Inventory.checkQty(qty);
    const current = this.stock.get(sku) ?? 0;
    if (current < qty) {
      throw new Error("insufficient stock for sku: " + sku);
    }
    this.stock.set(sku, current - qty);
  }

  count(sku: string): number {
    return this.stock.get(sku) ?? 0;
  }

  skus(): string[] {
    const result: string[] = [];
    for (const [sku, qty] of this.stock) {
      if (qty > 0) {
        result.push(sku);
      }
    }
    result.sort();
    return result;
  }
}
