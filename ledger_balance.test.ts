import { describe, it, expect } from 'vitest';
import { Account } from './ledger_balance';
import { Bank } from './ledger_bank';

describe('Account', () => {
  it('deposit artırır: bakiye yatırılan tutar kadar artar', () => {
    const a = new Account('a');
    const s = a.balance;
    a.deposit(250);
    expect(a.balance).toBe(s + 250);
  });

  it('deposit 1 kuruşu kabul eder', () => {
    const a = new Account('a');
    const s = a.balance;
    a.deposit(1);
    expect(a.balance).toBe(s + 1);
  });

  it('deposit geçersiz tutarlarda (0, negatif, kesirli, NaN, Infinity) RangeError fırlatır ve bakiye değişmez', () => {
    const a = new Account('a');
    a.deposit(100);
    const b = a.balance;
    const bad = [0, -5, 1.5, NaN, Infinity];
    for (const v of bad) {
      expect(() => a.deposit(v)).toThrow(RangeError);
      expect(a.balance).toBe(b);
    }
  });

  it('deposit bir değer döndürmez (undefined)', () => {
    const a = new Account('a');
    expect(a.deposit(5)).toBeUndefined();
  });

  it('withdraw azaltır: bakiye çekilen tutar kadar düşer', () => {
    const a = new Account('a');
    a.deposit(500);
    const s = a.balance;
    a.withdraw(120);
    expect(a.balance).toBe(s - 120);
  });

  it('withdraw tüm bakiyeyi çekebilir ve bakiye sıfır olur', () => {
    const a = new Account('a');
    a.deposit(300);
    const all = a.balance;
    a.withdraw(all);
    expect(a.balance).toBe(0);
  });

  it('withdraw bir değer döndürmez (undefined)', () => {
    const a = new Account('a');
    a.deposit(50);
    expect(a.withdraw(10)).toBeUndefined();
  });

  it('withdraw geçersiz tutarlarda (0, negatif, kesirli, NaN, Infinity) RangeError fırlatır ve bakiye değişmez', () => {
    const a = new Account('a');
    a.deposit(100);
    const b = a.balance;
    const bad = [0, -5, 1.5, NaN, Infinity];
    for (const v of bad) {
      expect(() => a.withdraw(v)).toThrow(RangeError);
      expect(a.balance).toBe(b);
    }
  });

  it('withdraw bakiyeden fazla tutarda RangeError fırlatır ve bakiye değişmez', () => {
    const a = new Account('a');
    a.deposit(100);
    const b = a.balance;
    expect(() => a.withdraw(b + 1)).toThrow(RangeError);
    expect(a.balance).toBe(b);
  });

  it('balance yalnızca okunabilir: atama bakiyeyi değiştirmez', () => {
    const a = new Account('a');
    a.deposit(70);
    const b = a.balance;
    try {
      (a as unknown as { balance: number }).balance = 999999;
    } catch {
      // atama reddedilebilir
    }
    expect(a.balance).toBe(b);
  });

  it('Account doğrudan id ile oluşturulabilir ve deposit çalışır', () => {
    const a = new Account('direct');
    const s = a.balance;
    a.deposit(40);
    expect(a.balance).toBe(s + 40);
  });

  it('overdraftLimit verilmezse 0 kabul edilir: Account(id) ile bakiyeden fazla çekim RangeError fırlatır ve bakiye değişmez', () => {
    const a = new Account('a');
    a.deposit(10);
    expect(() => a.withdraw(11)).toThrow(RangeError);
    expect(a.balance).toBe(10);
  });

  it('overdraftLimit 0 geçerlidir ve Account kurucusu hata fırlatmaz', () => {
    expect(() => new Account('a', 0)).not.toThrow();
    const a = new Account('a', 0);
    expect(() => a.withdraw(1)).toThrow(RangeError);
    expect(a.balance).toBe(0);
  });

  it('overdraftLimit negatif, kesirli, NaN, Infinity veya sayı olmayan değerlerde RangeError fırlatır', () => {
    const bad: unknown[] = [-1, 1.5, NaN, Infinity, '5'];
    for (const v of bad) {
      expect(() => new Account('a', v as number)).toThrow(RangeError);
    }
  });

  it('overdraftLimit 100 iken bakiye 0 iken 100 çekilerek -100 olabilir', () => {
    const a = new Account('a', 100);
    a.withdraw(100);
    expect(a.balance).toBe(-100);
  });

  it('bakiye tam -overdraftLimit değerine kadar düşebilir ve sınırda kalır', () => {
    const a = new Account('a', 50);
    a.deposit(30);
    a.withdraw(80);
    expect(a.balance).toBe(-50);
    expect(() => a.withdraw(1)).toThrow(RangeError);
    expect(a.balance).toBe(-50);
  });

  it('çekme sonucu bakiye -overdraftLimit değerinin altına düşecekse RangeError fırlatır ve bakiye değişmez', () => {
    const a = new Account('a', 50);
    a.deposit(30);
    expect(() => a.withdraw(81)).toThrow(RangeError);
    expect(a.balance).toBe(30);
  });
});

describe('Bank', () => {
  it('open verilen id ile yeni bir Account döndürür', () => {
    const bank = new Bank();
    const acc = bank.open('x');
    expect(acc).toBeInstanceOf(Account);
  });

  it('open ile açılan hesap get ile aynı örnek olarak bulunur', () => {
    const bank = new Bank();
    const acc = bank.open('x');
    expect(bank.get('x')).toBe(acc);
  });

  it('open aynı id ile ikinci kez çağrılırsa RangeError fırlatır', () => {
    const bank = new Bank();
    bank.open('x');
    expect(() => bank.open('x')).toThrow(RangeError);
  });

  it('get var olmayan id için RangeError fırlatır', () => {
    const bank = new Bank();
    bank.open('x');
    expect(() => bank.get('yok')).toThrow(RangeError);
  });

  it('transfer tutarı kaynaktan düşer ve hedefe ekler', () => {
    const bank = new Bank();
    const a = bank.open('a');
    const b = bank.open('b');
    a.deposit(1000);
    const sa = a.balance;
    const sb = b.balance;
    bank.transfer('a', 'b', 300);
    expect(a.balance).toBe(sa - 300);
    expect(b.balance).toBe(sb + 300);
  });

  it('transfer kaynak bakiyenin tamamını aktarabilir', () => {
    const bank = new Bank();
    const a = bank.open('a');
    bank.open('b');
    a.deposit(500);
    const all = a.balance;
    bank.transfer('a', 'b', all);
    expect(a.balance).toBe(0);
  });

  it('transfer kaynak bakiyeden fazla tutarda RangeError fırlatır ve iki bakiye de değişmez', () => {
    const bank = new Bank();
    const a = bank.open('a');
    const b = bank.open('b');
    a.deposit(100);
    const sa = a.balance;
    const sb = b.balance;
    expect(() => bank.transfer('a', 'b', sa + 1)).toThrow(RangeError);
    expect(a.balance).toBe(sa);
    expect(b.balance).toBe(sb);
  });

  it('transfer aynı hesaba yapılırsa RangeError fırlatır ve bakiye değişmez', () => {
    const bank = new Bank();
    const a = bank.open('a');
    a.deposit(100);
    const sa = a.balance;
    expect(() => bank.transfer('a', 'a', 10)).toThrow(RangeError);
    expect(a.balance).toBe(sa);
  });

  it('Bank.open overdraftLimit verilmezse 0 kullanır', () => {
    const bank = new Bank();
    const a = bank.open('a');
    expect(() => a.withdraw(1)).toThrow(RangeError);
    expect(a.balance).toBe(0);
  });

  it('Bank.open verilen overdraftLimit ile hesap oluşturur ve get aynı hesabı döndürür', () => {
    const bank = new Bank();
    const a = bank.open('a', 40);
    a.withdraw(40);
    expect(a.balance).toBe(-40);
    expect(bank.get('a')).toBe(a);
  });

  it('Bank.open geçersiz overdraftLimit ile RangeError fırlatır', () => {
    const bank = new Bank();
    expect(() => bank.open('a', -5)).toThrow(RangeError);
  });

  it('transfer hesabın overdraft limitini kullanmaz: kaynak bakiyeden fazla tutar RangeError fırlatır ve bakiye değişmez', () => {
    const bank = new Bank();
    const a = bank.open('a', 100);
    const b = bank.open('b');
    expect(() => bank.transfer('a', 'b', 1)).toThrow(RangeError);
    expect(a.balance).toBe(0);
    expect(b.balance).toBe(0);
  });
});
