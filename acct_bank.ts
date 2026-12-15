import { Account } from "./acct_balance";

export class Bank {
  readonly #accounts: Map<string, Account> = new Map();

  open(id: string): Account {
    if (this.#accounts.has(id)) {
      throw new RangeError("account already exists: " + id);
    }
    const account = new Account(id);
    this.#accounts.set(id, account);
    return account;
  }

  get(id: string): Account {
    const account = this.#accounts.get(id);
    if (account === undefined) {
      throw new RangeError("no such account: " + id);
    }
    return account;
  }

  transfer(from: string, to: string, amount: number): void {
    if (from === to) {
      throw new RangeError("cannot transfer to the same account");
    }
    if (!Number.isInteger(amount) || amount <= 0) {
      throw new RangeError("amount must be a positive integer number of kuruş");
    }
    const source = this.get(from);
    const destination = this.get(to);
    if (amount > source.balance) {
      throw new RangeError("insufficient balance");
    }
    // All checks passed; the two mutations below cannot fail.
    source.withdraw(amount);
    destination.deposit(amount);
  }
}
