export class Account {
  readonly id: string;
  private _balance: number;

  constructor(id: string) {
    this.id = id;
    this._balance = 0;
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
    if (amount > this._balance) {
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
