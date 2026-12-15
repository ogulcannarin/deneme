import { describe, it, expect } from 'vitest';
import { isLeapYear, daysInMonth, dayOfYear } from './calendar_math';

describe('isLeapYear', () => {
  it('isLeapYear 4 ile bölünen 2024 yılı için true döndürür', () => {
    expect(isLeapYear(2024)).toBe(true);
  });
  it('isLeapYear 100 ile bölünüp 400 ile bölünmeyen 1900 yılı için false döndürür', () => {
    expect(isLeapYear(1900)).toBe(false);
  });
  it('isLeapYear 400 ile bölünen 2000 yılı için true döndürür', () => {
    expect(isLeapYear(2000)).toBe(true);
  });
  it('isLeapYear 4 ile bölünmeyen 2023 yılı için false döndürür', () => {
    expect(isLeapYear(2023)).toBe(false);
  });
  it('isLeapYear en küçük geçerli yıl 1 için false döndürür', () => {
    expect(isLeapYear(1)).toBe(false);
  });
  it('isLeapYear year 0 için RangeError fırlatır', () => {
    expect(() => isLeapYear(0)).toThrow(RangeError);
  });
  it('isLeapYear tam sayı olmayan 1.5 için RangeError fırlatır', () => {
    expect(() => isLeapYear(1.5)).toThrow(RangeError);
  });
  it('isLeapYear NaN ve Infinity için RangeError fırlatır', () => {
    expect(() => isLeapYear(NaN)).toThrow(RangeError);
    expect(() => isLeapYear(Infinity)).toThrow(RangeError);
  });
});

describe('daysInMonth', () => {
  it('daysInMonth artık yılda şubatı 29 gün olarak döndürür', () => {
    expect(daysInMonth(2024, 2)).toBe(29);
  });
  it('daysInMonth artık olmayan yılda şubatı 28 gün olarak döndürür', () => {
    expect(daysInMonth(2023, 2)).toBe(28);
    expect(daysInMonth(1900, 2)).toBe(28);
  });
  it('daysInMonth 30 günlük Nisan ayını 30 olarak döndürür', () => {
    expect(daysInMonth(2023, 4)).toBe(30);
  });
  it('daysInMonth ay 1 ve ay 12 sınır değerlerini kabul eder ve 31 döndürür', () => {
    expect(daysInMonth(2023, 1)).toBe(31);
    expect(daysInMonth(2023, 12)).toBe(31);
  });
  it('daysInMonth month 0 ve month 13 için RangeError fırlatır', () => {
    expect(() => daysInMonth(2023, 0)).toThrow(RangeError);
    expect(() => daysInMonth(2023, 13)).toThrow(RangeError);
  });
  it('daysInMonth tam sayı olmayan month 1.5 için RangeError fırlatır', () => {
    expect(() => daysInMonth(2023, 1.5)).toThrow(RangeError);
  });
  it('daysInMonth year 0 için RangeError fırlatır', () => {
    expect(() => daysInMonth(0, 1)).toThrow(RangeError);
  });
  it('daysInMonth year 1 kabul edilir ve 1 Şubat ayı için 28 döndürür', () => {
    expect(daysInMonth(1, 2)).toBe(28);
  });
});

describe('dayOfYear', () => {
  it('dayOfYear 1 Ocak için 1 döndürür', () => {
    expect(dayOfYear(2023, 1, 1)).toBe(1);
  });
  it('dayOfYear 31 Aralık için ortak yılda 365, artık yılda 366 döndürür', () => {
    expect(dayOfYear(2023, 12, 31)).toBe(365);
    expect(dayOfYear(2024, 12, 31)).toBe(366);
  });
  it('dayOfYear 1 Aralık 2023 için 335 döndürür', () => {
    expect(dayOfYear(2023, 12, 1)).toBe(335);
  });
  it('dayOfYear 1 Mart için artık yılda 61, ortak yılda 60 döndürür', () => {
    expect(dayOfYear(2024, 3, 1)).toBe(61);
    expect(dayOfYear(2023, 3, 1)).toBe(60);
  });
  it('dayOfYear ayda olmayan 29 Şubat 2023 ve 31 Nisan 2023 için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 2, 29)).toThrow(RangeError);
    expect(() => dayOfYear(2023, 4, 31)).toThrow(RangeError);
  });
  it('dayOfYear gün 0 için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 1, 0)).toThrow(RangeError);
  });
  it('dayOfYear geçersiz ay 0 ve 13 için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 0, 1)).toThrow(RangeError);
    expect(() => dayOfYear(2023, 13, 1)).toThrow(RangeError);
  });
  it('dayOfYear tam sayı olmayan year, month veya day için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023.5, 1, 1)).toThrow(RangeError);
    expect(() => dayOfYear(2023, 1.5, 1)).toThrow(RangeError);
    expect(() => dayOfYear(2023, 1, 1.5)).toThrow(RangeError);
  });
  it('dayOfYear year 0 için RangeError fırlatır', () => {
    expect(() => dayOfYear(0, 1, 1)).toThrow(RangeError);
  });
  it('dayOfYear NaN gün için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 1, NaN)).toThrow(RangeError);
  });
});
