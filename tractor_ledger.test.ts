import { describe, it, expect } from 'vitest';
import { Ledger } from './tractor_ledger';
import { runProgram } from "./program_runner";

describe('Ledger', () => {
  it('takeTractor ilk alışa 1 verir; traktör geri getirilip yeniden alınınca sıradaki numarayı (2) verir', () => {
    const l = new Ledger();
    expect(l.takeTractor('Ali Veli', '2026-03-01', true, 1520)).toBe(1);
    l.returnTractor(1, 1530);
    expect(l.takeTractor('Veli Can', '2026-03-03', false, 1530)).toBe(2);
  });

  it('traktör dışarıdayken yeni alış Error fırlatır ve mevcut kayıt değişmez', () => {
    const l = new Ledger();
    l.takeTractor('Ali Veli', '2026-03-01', true, 1520);
    expect(() => l.takeTractor('Veli Can', '2026-03-03', false, 1600)).toThrow(Error);
    expect(l.returnTractor(1, 1530)).toBe(10);
  });

  it('iade okuması alış okumasından küçükse RangeError fırlatır ve kayıt açık kalır', () => {
    const l = new Ledger();
    l.takeTractor('Ali Veli', '2026-03-01', true, 1520);
    expect(() => l.returnTractor(1, 1500)).toThrow(RangeError);
    expect(l.returnTractor(1, 1530)).toBe(10);
  });

  it('iade okuması alış okumasına eşitse kabul edilir ve kullanılan saat 0 olur', () => {
    const l = new Ledger();
    l.setRates(50, 80);
    l.takeTractor('Ali Veli', '2026-03-01', true, 1520);
    expect(l.returnTractor(1, 1520)).toBe(0);
    expect(l.remainingDebt(1)).toBe(0);
  });

  it('kullanılan saat iade okuması eksi alış okuması farkıdır (ondalıklı okumalarla 10)', () => {
    const l = new Ledger();
    l.takeTractor('Ali Veli', '2026-03-01', true, 1520.5);
    expect(l.returnTractor(1, 1530.5)).toBe(10);
  });

  it('üye olan kişinin borcu kullanılan saat çarpı üye ücretidir (10 saat, 50 ücret → 500)', () => {
    const l = new Ledger();
    l.setRates(50, 80);
    l.takeTractor('Ali Veli', '2026-03-01', true, 1520);
    l.returnTractor(1, 1530);
    expect(l.remainingDebt(1)).toBe(500);
    expect(l.personDebt('Ali Veli')).toBe(500);
  });

  it('üye olmayan kişinin borcu kullanılan saat çarpı üye olmayan ücretidir (10 saat, 80 ücret → 800)', () => {
    const l = new Ledger();
    l.setRates(50, 80);
    l.takeTractor('Ayşe Yılmaz', '2026-03-01', false, 1000);
    l.returnTractor(1, 1010);
    expect(l.remainingDebt(1)).toBe(800);
  });

  it('ücret sonradan değişirse iade edilmiş kullanımın borcu değişmez', () => {
    const l = new Ledger();
    l.setRates(50, 80);
    l.takeTractor('Ali Veli', '2026-03-01', true, 1520);
    l.returnTractor(1, 1530);
    l.setRates(100, 160);
    expect(l.remainingDebt(1)).toBe(500);
    expect(l.personDebt('Ali Veli')).toBe(500);
  });

  it('pay her ödemeyi biriktirir ve toplam ödenen tutarı döndürür; kalan borç borçtan ödenenin düşülmesidir', () => {
    const l = new Ledger();
    l.setRates(50, 80);
    l.takeTractor('Ali Veli', '2026-03-01', true, 1520);
    l.returnTractor(1, 1530);
    expect(l.pay(1, 100)).toBe(100);
    expect(l.pay(1, 50)).toBe(150);
    expect(l.remainingDebt(1)).toBe(350);
  });

  it('iade edilmemiş (açık) kaydın kalan borcu 0 dır ve borç listesinde yer almaz', () => {
    const l = new Ledger();
    l.setRates(50, 80);
    l.takeTractor('Ali Veli', '2026-03-01', true, 1520);
    expect(l.remainingDebt(1)).toBe(0);
    expect(l.loansWithDebt()).toEqual([]);
  });

  it('borcu kalan iade edilmiş kayıtlar loanId, name, remaining alanlarıyla kayıt sırasına göre listelenir', () => {
    const l = new Ledger();
    l.setRates(50, 80);
    l.takeTractor('Ali Veli', '2026-03-01', true, 1520);
    l.returnTractor(1, 1530);
    l.takeTractor('Ayşe Yılmaz', '2026-03-02', false, 2000);
    l.returnTractor(2, 2010);
    expect(l.loansWithDebt()).toEqual([
      { loanId: 1, name: 'Ali Veli', remaining: 500 },
      { loanId: 2, name: 'Ayşe Yılmaz', remaining: 800 },
    ]);
  });

  it('tamamen ödenen kayıt borç listesinden çıkar', () => {
    const l = new Ledger();
    l.setRates(50, 80);
    l.takeTractor('Ali Veli', '2026-03-01', true, 1520);
    l.returnTractor(1, 1530);
    l.takeTractor('Ayşe Yılmaz', '2026-03-02', false, 2000);
    l.returnTractor(2, 2010);
    l.pay(1, 500);
    expect(l.loansWithDebt()).toEqual([{ loanId: 2, name: 'Ayşe Yılmaz', remaining: 800 }]);
  });

  it('kişinin kalan borcu tüm kullanımlarının toplamıdır ve ödemeler bu toplamdan düşülür; başka kişiyi katmaz', () => {
    const l = new Ledger();
    l.setRates(50, 80);
    l.takeTractor('Ali Veli', '2026-03-01', true, 1520);
    l.returnTractor(1, 1530);
    l.takeTractor('Ali Veli', '2026-03-05', true, 2100);
    l.returnTractor(2, 2110);
    l.takeTractor('Ayşe Yılmaz', '2026-03-06', false, 2000);
    l.returnTractor(3, 2010);
    expect(l.personDebt('Ali Veli')).toBe(1000);
    expect(l.personDebt('Ayşe Yılmaz')).toBe(800);
    l.pay(1, 200);
    expect(l.personDebt('Ali Veli')).toBe(800);
  });
});

describe('Program', () => {
  it('alış ve iade program kapatılıp açılınca da kalır; iade 10 saat ve 500 borç gösterir; alışta tarih 2026-03-01 görünür', () => {
    runProgram("tractor_tracker.ts", {"args": ["data.json", "rates", "50", "80"], "shows": ["member 50"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "take", "Ali Veli", "2026-03-01", "member", "1520"], "shows": ["loan 1", "2026-03-01"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "return", "1", "1530"], "shows": ["hours 10", "debt 500"]});
  });

  it('iade okuması alış okumasından küçükse reddedilir (küçük yazısı, çıkış kodu 2), kayıt değişmez ve sonra doğru iade kabul edilir', () => {
    runProgram("tractor_tracker.ts", {"args": ["data.json", "rates", "50", "80"], "shows": ["member 50"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "take", "Ali Veli", "2026-03-01", "member", "1520"], "shows": ["loan 1"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "return", "1", "1500"], "exit_code": 2, "shows": ["küçük"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "return", "1", "1530"], "shows": ["hours 10", "debt 500"]});
  });

  it('traktör dışarıdayken ikinci alış reddedilir (dışarıda yazısı, çıkış kodu 2); geri getirildikten sonra yeni alış 2 numarayı alır', () => {
    runProgram("tractor_tracker.ts", {"args": ["data.json", "rates", "50", "80"], "shows": ["member 50"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "take", "Ali Veli", "2026-03-01", "member", "1200"], "shows": ["loan 1"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "take", "Veli Can", "2026-03-03", "nonmember", "1200"], "exit_code": 2, "shows": ["dışarıda"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "return", "1", "1210"], "shows": ["hours 10"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "take", "Veli Can", "2026-03-03", "nonmember", "1210"], "shows": ["loan 2"]});
  });

  it('ücret sonradan değişirse önceki iadenin kalan borcu (500) değişmez', () => {
    runProgram("tractor_tracker.ts", {"args": ["data.json", "rates", "50", "80"], "shows": ["member 50"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "take", "Ali Veli", "2026-03-01", "member", "1520"], "shows": ["loan 1"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "return", "1", "1530"], "shows": ["debt 500"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "rates", "100", "160"], "shows": ["member 100"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "debts"], "shows": ["remaining 500"]});
  });

  it('üye olmayanın saati üye ücretiyle değil üye olmayan ücretiyle hesaplanır: 10 saat ve 80 ücret 800 borç eder, üye 500 borç eder', () => {
    runProgram("tractor_tracker.ts", {"args": ["data.json", "rates", "50", "80"], "shows": ["member 50"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "take", "Ali Veli", "2026-03-01", "nonmember", "1000"], "shows": ["loan 1"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "return", "1", "1010"], "shows": ["hours 10", "debt 800"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "take", "Ayşe Yılmaz", "2026-03-02", "member", "2000"], "shows": ["loan 2"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "return", "2", "2010"], "shows": ["debt 500"]});
  });

  it('ödemeler sonraki açılışlarda da kayıtlı kalır; iki ödeme (300 ve 100) sonrası kalan borç 100 görünür', () => {
    runProgram("tractor_tracker.ts", {"args": ["data.json", "rates", "50", "80"], "shows": ["member 50"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "take", "Ali Veli", "2026-03-01", "member", "1520"], "shows": ["loan 1"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "return", "1", "1530"], "shows": ["debt 500"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "pay", "1", "300"], "shows": ["total paid 300"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "pay", "1", "100"], "shows": ["total paid 400"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "debts"], "shows": ["remaining 100"]});
  });

  it('borcu tamamen ödenen kişi debts listesinde görünmez: pay 1 500 sonrası "total paid 500" yazar, debts çıktısında "Ali Veli" geçmez', () => {
    runProgram("tractor_tracker.ts", {"args": ["data.json", "rates", "50", "80"], "shows": ["member 50"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "take", "Ali Veli", "2026-03-01", "member", "1520"], "shows": ["loan 1"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "return", "1", "1530"], "shows": ["debt 500"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "pay", "1", "500"], "shows": ["total paid 500"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "debts"], "hides": ["Ali Veli"]});
  });

  it('debts her kullanımı "loan 2 Ali Veli hours 10 debt 500" biçiminde, kişi toplamını "Ali Veli total remaining 1000" ve "Ayşe Yılmaz total remaining 800" biçiminde gösterir', () => {
    runProgram("tractor_tracker.ts", {"args": ["data.json", "rates", "50", "80"], "shows": ["member 50"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "take", "Ali Veli", "2026-03-01", "member", "1520"], "shows": ["loan 1"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "return", "1", "1530"], "shows": ["debt 500"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "take", "Ali Veli", "2026-03-05", "member", "2100"], "shows": ["loan 2"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "return", "2", "2110"], "shows": ["debt 500"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "take", "Ayşe Yılmaz", "2026-03-06", "nonmember", "2000"], "shows": ["loan 3"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "return", "3", "2010"], "shows": ["debt 800"]});
    runProgram("tractor_tracker.ts", {"args": ["data.json", "debts"], "shows": ["Ali Veli total remaining 1000", "Ayşe Yılmaz total remaining 800", "loan 2 Ali Veli hours 10 debt 500"]});
  });
});
