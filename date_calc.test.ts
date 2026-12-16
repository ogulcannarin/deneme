import { describe, it, expect } from 'vitest';
import { isLeapYear, daysInMonth, dayOfYear } from './date_calc';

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
