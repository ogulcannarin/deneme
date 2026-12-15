export class Account {
  readonly #id: string;
  #balance: number;

  constructor(id: string) {
    this.#id = id;
    this.#balance = 0;
  }

  get id(): string {
    return this.#id;
  }

  get balance(): number {
    return this.#balance;
  }

  deposit(amount: number): void {
    checkAmount(amount);
    this.#balance += amount;
  }

  withdraw(amount: number): void {
    checkAmount(amount);
    if (amount > this.#balance) {
      throw new RangeError("insufficient balance");
    }
    this.#balance -= amount;
  }
}

function checkAmount(amount: number): void {
  if (!Number.isInteger(amount) || amount <= 0) {
    throw new RangeError("amount must be a positive integer number of kuruş");
  }
}
