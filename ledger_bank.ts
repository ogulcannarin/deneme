import { Account, assertPositiveInteger } from "./ledger_balance";

export class Bank {
  private readonly accounts: Map<string, Account> = new Map<string, Account>();

  open(id: string, overdraftLimit: number = 0): Account {
    if (this.accounts.has(id)) {
      throw new RangeError("account already exists: " + id);
    }
    const account = new Account(id, overdraftLimit);
    this.accounts.set(id, account);
    return account;
  }

  get(id: string): Account {
    const account = this.accounts.get(id);
    if (account === undefined) {
      throw new RangeError("account not found: " + id);
    }
    return account;
  }

  transfer(from: string, to: string, amount: number): void {
    if (from === to) {
      throw new RangeError("cannot transfer to the same account");
    }
    const source = this.get(from);
    const target = this.get(to);
    assertPositiveInteger(amount);
    // Transfers never use the overdraft: the source must cover the amount in full.
    if (amount > source.balance) {
      throw new RangeError("insufficient balance");
    }
    // All checks passed; the two operations below cannot fail.
    source.withdraw(amount);
    target.deposit(amount);
  }
}
