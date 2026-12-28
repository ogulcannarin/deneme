import { describe, it, expect } from 'vitest';
import { isLeapYear, daysInMonth, dayOfYear, addDays, daysBetween } from './date_calc';

describe('isLeapYear', () => {
  it('isLeapYear 2024 yılı için true döndürür', () => {
    expect(isLeapYear(2024)).toBe(true);
  });
  it('isLeapYear 2000 yılı için true döndürür (400e bölünür)', () => {
    expect(isLeapYear(2000)).toBe(true);
  });
  it('isLeapYear 1900 yılı için false döndürür (100e bölünür, 400e bölünmez)', () => {
    expect(isLeapYear(1900)).toBe(false);
  });
  it('isLeapYear 2023 yılı için false döndürür', () => {
    expect(isLeapYear(2023)).toBe(false);
  });
  it('isLeapYear 1 yılı için false döndürür', () => {
    expect(isLeapYear(1)).toBe(false);
  });
  it('isLeapYear yıl 0 ise RangeError fırlatır', () => {
    expect(() => isLeapYear(0)).toThrow(RangeError);
  });
  it('isLeapYear yıl negatifse RangeError fırlatır', () => {
    expect(() => isLeapYear(-4)).toThrow(RangeError);
  });
  it('isLeapYear tam sayı olmayan yıl için RangeError fırlatır (NaN, Infinity, kesir, metin)', () => {
    expect(() => isLeapYear(2024.5)).toThrow(RangeError);
    expect(() => isLeapYear(NaN)).toThrow(RangeError);
    expect(() => isLeapYear(Infinity)).toThrow(RangeError);
    expect(() => isLeapYear('2024' as unknown as number)).toThrow(RangeError);
  });
});

describe('daysInMonth', () => {
  it('daysInMonth 31 gün çeken ayları 31 olarak döndürür', () => {
    for (const m of [1, 3, 5, 7, 8, 10, 12]) {
      expect(daysInMonth(2023, m)).toBe(31);
    }
  });
  it('daysInMonth 30 gün çeken ayları 30 olarak döndürür', () => {
    for (const m of [4, 6, 9, 11]) {
      expect(daysInMonth(2023, m)).toBe(30);
    }
  });
  it('daysInMonth artık yılda Şubatı 29 olarak döndürür', () => {
    expect(daysInMonth(2024, 2)).toBe(29);
    expect(daysInMonth(2000, 2)).toBe(29);
  });
  it('daysInMonth artık olmayan yılda Şubatı 28 olarak döndürür', () => {
    expect(daysInMonth(2023, 2)).toBe(28);
  });
  it('daysInMonth 1900 yılında Şubatı 28 olarak döndürür', () => {
    expect(daysInMonth(1900, 2)).toBe(28);
  });
  it('daysInMonth ay 0 veya 13 ise RangeError fırlatır', () => {
    expect(() => daysInMonth(2024, 0)).toThrow(RangeError);
    expect(() => daysInMonth(2024, 13)).toThrow(RangeError);
  });
  it('daysInMonth ay tam sayı değilse RangeError fırlatır', () => {
    expect(() => daysInMonth(2024, 1.5)).toThrow(RangeError);
    expect(() => daysInMonth(2024, NaN)).toThrow(RangeError);
  });
  it('daysInMonth yıl 0 ise RangeError fırlatır', () => {
    expect(() => daysInMonth(0, 1)).toThrow(RangeError);
  });
  it('daysInMonth tam sayı olmayan yıl veya ay için RangeError fırlatır', () => {
    expect(() => daysInMonth(2024.5, 1)).toThrow(RangeError);
    expect(() => daysInMonth(Infinity, 1)).toThrow(RangeError);
  });
});

describe('dayOfYear', () => {
  it('dayOfYear 1 Ocak için 1 döndürür', () => {
    expect(dayOfYear(2024, 1, 1)).toBe(1);
  });
  it('dayOfYear 31 Aralık artık yılda 366 döndürür', () => {
    expect(dayOfYear(2024, 12, 31)).toBe(366);
  });
  it('dayOfYear 31 Aralık artık olmayan yılda 365 döndürür', () => {
    expect(dayOfYear(2023, 12, 31)).toBe(365);
  });
  it('dayOfYear artık yılda 1 Mart için 61 döndürür', () => {
    expect(dayOfYear(2024, 3, 1)).toBe(61);
  });
  it('dayOfYear artık olmayan yılda 1 Mart için 60 döndürür', () => {
    expect(dayOfYear(2023, 3, 1)).toBe(60);
  });
  it('dayOfYear 30 Nisan için 120 döndürür', () => {
    expect(dayOfYear(2023, 4, 30)).toBe(120);
  });
  it('dayOfYear 1 Aralık için 335 döndürür', () => {
    expect(dayOfYear(2023, 12, 1)).toBe(335);
  });
  it('dayOfYear yıl 1 için 1 Ocak 1 döndürür', () => {
    expect(dayOfYear(1, 1, 1)).toBe(1);
  });
  it('dayOfYear artık olmayan yılda 29 Şubat için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 2, 29)).toThrow(RangeError);
  });
  it('dayOfYear 30 Şubat için RangeError fırlatır', () => {
    expect(() => dayOfYear(2024, 2, 30)).toThrow(RangeError);
  });
  it('dayOfYear 31 Nisan için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 4, 31)).toThrow(RangeError);
  });
  it('dayOfYear gün 0 veya 32 ise RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 1, 0)).toThrow(RangeError);
    expect(() => dayOfYear(2023, 1, 32)).toThrow(RangeError);
  });
  it('dayOfYear ay 0 veya 13 ise RangeError fırlatır', () => {
    expect(() => dayOfYear(2024, 0, 1)).toThrow(RangeError);
    expect(() => dayOfYear(2024, 13, 1)).toThrow(RangeError);
  });
  it('dayOfYear ay tam sayı değilse RangeError fırlatır', () => {
    expect(() => dayOfYear(2024, 1.5, 1)).toThrow(RangeError);
  });
  it('dayOfYear yıl 0 ise RangeError fırlatır', () => {
    expect(() => dayOfYear(0, 1, 1)).toThrow(RangeError);
  });
  it('dayOfYear tam sayı olmayan yıl, ay veya gün için RangeError fırlatır', () => {
    expect(() => dayOfYear(NaN, 1, 1)).toThrow(RangeError);
    expect(() => dayOfYear(2024, 1, 1.5)).toThrow(RangeError);
    expect(() => dayOfYear(2024, Infinity, 1)).toThrow(RangeError);
    expect(() => dayOfYear(2024, 1, '1' as unknown as number)).toThrow(RangeError);
  });
});

describe('addDays', () => {
  it('addDays n=0 iken aynı tarihi {year, month, day} nesnesi olarak döndürür', () => {
    expect(addDays(2024, 1, 15, 0)).toEqual({ year: 2024, month: 1, day: 15 });
  });
  it('addDays n=1 ile bir gün sonrasını döndürür (2023-01-10 -> 2023-01-11)', () => {
    expect(addDays(2023, 1, 10, 1)).toEqual({ year: 2023, month: 1, day: 11 });
  });
  it('addDays ay sınırını geçer: 2023-01-31 + 1 gün = 2023-02-01', () => {
    expect(addDays(2023, 1, 31, 1)).toEqual({ year: 2023, month: 2, day: 1 });
  });
  it('addDays yıl sınırını geçer: 2023-12-31 + 1 gün = 2024-01-01', () => {
    expect(addDays(2023, 12, 31, 1)).toEqual({ year: 2024, month: 1, day: 1 });
  });
  it('addDays artık yılda 28 Şubat + 1 gün = 29 Şubat döndürür', () => {
    expect(addDays(2024, 2, 28, 1)).toEqual({ year: 2024, month: 2, day: 29 });
  });
  it('addDays artık olmayan yılda 28 Şubat + 1 gün = 1 Mart döndürür', () => {
    expect(addDays(2023, 2, 28, 1)).toEqual({ year: 2023, month: 3, day: 1 });
  });
  it('addDays 1900 yılında 28 Şubat + 1 gün = 1 Mart döndürür (1900 artık yıl değil)', () => {
    expect(addDays(1900, 2, 28, 1)).toEqual({ year: 1900, month: 3, day: 1 });
  });
  it('addDays 2000 yılında 28 Şubat + 1 gün = 29 Şubat döndürür (400e bölünür)', () => {
    expect(addDays(2000, 2, 28, 1)).toEqual({ year: 2000, month: 2, day: 29 });
  });
  it('addDays 1999-12-31 + 1 gün = 2000-01-01 döndürür', () => {
    expect(addDays(1999, 12, 31, 1)).toEqual({ year: 2000, month: 1, day: 1 });
  });
  it('addDays n negatifse geri gider: 2024-03-01 - 1 gün = 2024-02-29', () => {
    expect(addDays(2024, 3, 1, -1)).toEqual({ year: 2024, month: 2, day: 29 });
  });
  it('addDays negatif n yıl sınırını geçer: 2024-01-01 - 1 gün = 2023-12-31', () => {
    expect(addDays(2024, 1, 1, -1)).toEqual({ year: 2023, month: 12, day: 31 });
  });
  it('addDays n=-31 ile 2023-03-01 - 31 gün = 2023-01-29 döndürür', () => {
    expect(addDays(2023, 3, 1, -31)).toEqual({ year: 2023, month: 1, day: 29 });
  });
  it('addDays 2024-01-01 + 366 gün = 2025-01-01 döndürür (2024 artık yıl)', () => {
    expect(addDays(2024, 1, 1, 366)).toEqual({ year: 2025, month: 1, day: 1 });
  });
  it('addDays 2000-01-01 + 146097 gün (400 yıl) = 2400-01-01 döndürür', () => {
    expect(addDays(2000, 1, 1, 146097)).toEqual({ year: 2400, month: 1, day: 1 });
  });
  it('addDays yıl 1, 1 Ocak ve n=0 için 1 Ocak yıl 1 döndürür (sınır geçerlidir)', () => {
    expect(addDays(1, 1, 1, 0)).toEqual({ year: 1, month: 1, day: 1 });
  });
  it('addDays 2 Ocak yıl 1 ve n=-1 için 1 Ocak yıl 1 döndürür (sınır geçerlidir)', () => {
    expect(addDays(1, 1, 2, -1)).toEqual({ year: 1, month: 1, day: 1 });
  });
  it('addDays 1 Ocak yıl 1 ve n=-1 için RangeError fırlatır (sonuç yıl 1 öncesi)', () => {
    expect(() => addDays(1, 1, 1, -1)).toThrow(RangeError);
  });
  it('addDays 1 Mart yıl 1 ve n=-59 için 1 Ocak yıl 1 döndürür, n=-60 için RangeError fırlatır', () => {
    expect(addDays(1, 3, 1, -59)).toEqual({ year: 1, month: 1, day: 1 });
    expect(() => addDays(1, 3, 1, -60)).toThrow(RangeError);
  });
  it('addDays geçersiz tarihte RangeError fırlatır (yıl 0, ay 13, gün 0, 31 Nisan, 29 Şubat 2023)', () => {
    expect(() => addDays(0, 1, 1, 1)).toThrow(RangeError);
    expect(() => addDays(2024, 13, 1, 1)).toThrow(RangeError);
    expect(() => addDays(2024, 1, 0, 1)).toThrow(RangeError);
    expect(() => addDays(2023, 4, 31, 1)).toThrow(RangeError);
    expect(() => addDays(2023, 2, 29, 1)).toThrow(RangeError);
  });
  it('addDays geçersiz tarihte n=0 olsa bile RangeError fırlatır', () => {
    expect(() => addDays(2023, 2, 29, 0)).toThrow(RangeError);
  });
  it('addDays n tam sayı değilse RangeError fırlatır (kesir, NaN, Infinity, metin)', () => {
    expect(() => addDays(2024, 1, 1, 1.5)).toThrow(RangeError);
    expect(() => addDays(2024, 1, 1, NaN)).toThrow(RangeError);
    expect(() => addDays(2024, 1, 1, Infinity)).toThrow(RangeError);
    expect(() => addDays(2024, 1, 1, '1' as unknown as number)).toThrow(RangeError);
  });
});

describe('daysBetween', () => {
  it('daysBetween aynı iki tarih için 0 döndürür', () => {
    expect(daysBetween(2024, 2, 28, 2024, 2, 28)).toBe(0);
  });
  it('daysBetween 2024-02-28 ile 2024-03-01 arasını 2 gün olarak döndürür (artık yıl)', () => {
    expect(daysBetween(2024, 2, 28, 2024, 3, 1)).toBe(2);
  });
  it('daysBetween 2023-02-28 ile 2023-03-01 arasını 1 gün olarak döndürür (artık olmayan yıl)', () => {
    expect(daysBetween(2023, 2, 28, 2023, 3, 1)).toBe(1);
  });
  it('daysBetween 2023-12-31 ile 2024-01-01 arasını 1 gün olarak döndürür (yıl sınırı)', () => {
    expect(daysBetween(2023, 12, 31, 2024, 1, 1)).toBe(1);
  });
  it('daysBetween 2024-01-15 ile 2024-01-20 arasını 5 gün olarak döndürür', () => {
    expect(daysBetween(2024, 1, 15, 2024, 1, 20)).toBe(5);
  });
  it('daysBetween 2024-01-01 ile 2025-01-01 arasını 366 gün olarak döndürür (2024 artık yıl)', () => {
    expect(daysBetween(2024, 1, 1, 2025, 1, 1)).toBe(366);
  });
  it('daysBetween 2000-01-01 ile 2400-01-01 arasını 146097 gün olarak döndürür', () => {
    expect(daysBetween(2000, 1, 1, 2400, 1, 1)).toBe(146097);
  });
  it('daysBetween 1900-02-28 ile 1900-03-01 arasını 1 gün olarak döndürür (1900 artık yıl değil)', () => {
    expect(daysBetween(1900, 2, 28, 1900, 3, 1)).toBe(1);
  });
  it('daysBetween ikinci tarih önce ise negatif döndürür: 2024-03-01 ile 2024-02-28 için -2', () => {
    expect(daysBetween(2024, 3, 1, 2024, 2, 28)).toBe(-2);
  });
  it('daysBetween sonuç işaretli olur: ikinci tarih birinciden 1 gün önceyse -1 döndürür', () => {
    expect(daysBetween(2024, 1, 2, 2024, 1, 1)).toBe(-1);
  });
  it('daysBetween sonucu addDays ile tutarlıdır: başlangıca n gün eklenince aradaki fark n olur', () => {
    const end = addDays(2023, 11, 20, 45);
    expect(daysBetween(2023, 11, 20, end.year, end.month, end.day)).toBe(45);
  });
});
