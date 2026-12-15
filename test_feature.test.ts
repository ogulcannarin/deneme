import { describe, it, expect } from 'vitest';
import { Account } from './acct_balance';
import { Bank } from './acct_bank';

function pair(): { bank: Bank; a: Account; b: Account } {
  const bank = new Bank();
  const a = bank.open('a');
  const b = bank.open('b');
  a.deposit(500);
  return { bank, a, b };
}

describe('Account', () => {
  it('deposit adds the amount to the balance', () => {
    const a = new Account('a');
    const before = a.balance;
    a.deposit(250);
    expect(a.balance).toBe(before + 250);
  });

  it('deposit accepts 1 kuruş as the smallest positive integer amount', () => {
    const a = new Account('a');
    const before = a.balance;
    a.deposit(1);
    expect(a.balance).toBe(before + 1);
  });

  it('deposit throws RangeError for amounts 0, -1, 1.5, NaN or Infinity and leaves the balance unchanged', () => {
    const a = new Account('a');
    a.deposit(100);
    const before = a.balance;
    for (const bad of [0, -1, 1.5, Number.NaN, Number.POSITIVE_INFINITY]) {
      expect(() => a.deposit(bad)).toThrow(RangeError);
    }
    expect(a.balance).toBe(before);
  });

  it('withdraw subtracts the amount from the balance', () => {
    const a = new Account('a');
    a.deposit(300);
    const before = a.balance;
    a.withdraw(100);
    expect(a.balance).toBe(before - 100);
  });

  it('withdraw accepts exactly the whole balance and leaves 0', () => {
    const a = new Account('a');
    a.deposit(300);
    const whole = a.balance;
    a.withdraw(whole);
    expect(a.balance).toBe(0);
  });

  it('withdraw throws RangeError when the amount exceeds the balance and leaves the balance unchanged', () => {
    const a = new Account('a');
    a.deposit(100);
    const before = a.balance;
    expect(() => a.withdraw(before + 1)).toThrow(RangeError);
    expect(a.balance).toBe(before);
  });

  it('withdraw throws RangeError for amounts 0, -1, 1.5, NaN or Infinity and leaves the balance unchanged', () => {
    const a = new Account('a');
    a.deposit(100);
    const before = a.balance;
    for (const bad of [0, -1, 1.5, Number.NaN, Number.POSITIVE_INFINITY]) {
      expect(() => a.withdraw(bad)).toThrow(RangeError);
    }
    expect(a.balance).toBe(before);
  });

  it('balance is read-only from outside: assigning it throws TypeError and the value is unchanged', () => {
    const a = new Account('a');
    a.deposit(100);
    const before = a.balance;
    expect(() => {
      // @ts-expect-error balance is read-only
      a.balance = 5;
    }).toThrow(TypeError);
    expect(a.balance).toBe(before);
  });
});

describe('Bank', () => {
  it('open returns a new Account, and get with the same id returns that same instance', () => {
    const bank = new Bank();
    const a = bank.open('a');
    expect(a).toBeInstanceOf(Account);
    expect(bank.get('a')).toBe(a);
  });

  it('open throws RangeError when an account with the same id exists, and keeps the existing account', () => {
    const bank = new Bank();
    const a = bank.open('x');
    a.deposit(100);
    const before = a.balance;
    expect(() => bank.open('x')).toThrow(RangeError);
    expect(bank.get('x')).toBe(a);
    expect(a.balance).toBe(before);
  });

  it('get throws RangeError when no account has that id', () => {
    const bank = new Bank();
    bank.open('a');
    expect(() => bank.get('missing')).toThrow(RangeError);
  });

  it('transfer moves the amount: the source decreases and the destination increases by that amount', () => {
    const { bank, a, b } = pair();
    const a0 = a.balance;
    const b0 = b.balance;
    bank.transfer('a', 'b', 200);
    expect(a.balance).toBe(a0 - 200);
    expect(b.balance).toBe(b0 + 200);
  });

  it('transfer accepts exactly the whole source balance and leaves the source at 0', () => {
    const { bank, a, b } = pair();
    const whole = a.balance;
    const b0 = b.balance;
    bank.transfer('a', 'b', whole);
    expect(a.balance).toBe(0);
    expect(b.balance).toBe(b0 + whole);
  });

  it('transfer throws RangeError for amounts 0, -1, 1.5, NaN or Infinity and leaves both balances unchanged', () => {
    const { bank, a, b } = pair();
    const a0 = a.balance;
    const b0 = b.balance;
    for (const bad of [0, -1, 1.5, Number.NaN, Number.POSITIVE_INFINITY]) {
      expect(() => bank.transfer('a', 'b', bad)).toThrow(RangeError);
    }
    expect(a.balance).toBe(a0);
    expect(b.balance).toBe(b0);
  });

  it('transfer throws RangeError when from and to are the same account and leaves the balance unchanged', () => {
    const { bank, a } = pair();
    const a0 = a.balance;
    expect(() => bank.transfer('a', 'a', 100)).toThrow(RangeError);
    expect(a.balance).toBe(a0);
  });

  it('transfer throws RangeError when the destination does not exist and leaves both balances unchanged', () => {
    const { bank, a } = pair();
    const a0 = a.balance;
    expect(() => bank.transfer('a', 'missing', 100)).toThrow(RangeError);
    expect(a.balance).toBe(a0);
  });

  it('transfer throws RangeError when the source balance is insufficient and leaves both balances unchanged', () => {
    const { bank, a, b } = pair();
    const whole = a.balance;
    const b0 = b.balance;
    expect(() => bank.transfer('a', 'b', whole + 1)).toThrow(RangeError);
    expect(a.balance).toBe(whole);
    expect(b.balance).toBe(b0);
  });
});
