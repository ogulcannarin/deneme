export class Account {
  readonly id: string;
  private _balance: number;
  private readonly _overdraftLimit: number;

  constructor(id: string, overdraftLimit: number = 0) {
    assertNonNegativeInteger(overdraftLimit);
    this.id = id;
    this._balance = 0;
    this._overdraftLimit = overdraftLimit;
  }

  get balance(): number {
    return this._balance;
  }

  deposit(amount: number): void {
    assertPositiveInteger(amount);
    this._balance += amount;
  }

  withdraw(amount: number): void {
    assertPositiveInteger(amount);
    if (amount > this._balance + this._overdraftLimit) {
      throw new RangeError("insufficient balance");
    }
    this._balance -= amount;
  }
}

export function assertPositiveInteger(amount: number): void {
  if (!Number.isInteger(amount) || amount <= 0) {
    throw new RangeError("amount must be a positive integer number of kuruş");
  }
}

function assertNonNegativeInteger(value: number): void {
  if (!Number.isInteger(value) || value < 0) {
    throw new RangeError("overdraft limit must be a non-negative integer number of kuruş");
  }
}
