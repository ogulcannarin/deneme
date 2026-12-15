import { describe, it, expect } from 'vitest';
import { isLeapYear, daysInMonth, dayOfYear } from './calendar_math';

describe('isLeapYear', () => {
  it('2024 yılı artık yıldır ve isLeapYear true döndürür', () => {
    expect(isLeapYear(2024)).toBe(true);
  });

  it('2023 yılı artık yıl değildir ve isLeapYear false döndürür', () => {
    expect(isLeapYear(2023)).toBe(false);
  });

  it('1900 yılı 100 ile bölünür ama 400 ile bölünmediği için isLeapYear false döndürür', () => {
    expect(isLeapYear(1900)).toBe(false);
  });

  it('2000 yılı 400 ile bölündüğü için isLeapYear true döndürür', () => {
    expect(isLeapYear(2000)).toBe(true);
  });

  it('2100 yılı için isLeapYear false döndürür', () => {
    expect(isLeapYear(2100)).toBe(false);
  });
});

describe('daysInMonth', () => {
  it('2023 yılında 1 ile 12 arasındaki her ayın gün sayısı daysInMonth ile 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31 olarak döner', () => {
    expect([
      daysInMonth(2023, 1), daysInMonth(2023, 2), daysInMonth(2023, 3), daysInMonth(2023, 4),
      daysInMonth(2023, 5), daysInMonth(2023, 6), daysInMonth(2023, 7), daysInMonth(2023, 8),
      daysInMonth(2023, 9), daysInMonth(2023, 10), daysInMonth(2023, 11), daysInMonth(2023, 12),
    ]).toEqual([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]);
  });

  it('2024 yılında daysInMonth Şubat için 29 döndürür', () => {
    expect(daysInMonth(2024, 2)).toBe(29);
  });

  it('1900 yılında daysInMonth Şubat için 28 döndürür', () => {
    expect(daysInMonth(1900, 2)).toBe(28);
  });

  it('daysInMonth ay 0 olduğunda RangeError fırlatır', () => {
    expect(() => daysInMonth(2023, 0)).toThrow(RangeError);
  });

  it('daysInMonth ay 13 olduğunda RangeError fırlatır', () => {
    expect(() => daysInMonth(2023, 13)).toThrow(RangeError);
  });

  it('daysInMonth ay 1 ve 12 sınır değerlerini kabul eder', () => {
    expect(daysInMonth(2023, 1)).toBe(31);
    expect(daysInMonth(2023, 12)).toBe(31);
  });
});

describe('dayOfYear', () => {
  it('dayOfYear 1 Ocak için 1 döndürür', () => {
    expect(dayOfYear(2023, 1, 1)).toBe(1);
  });

  it('dayOfYear 2023 yılında 31 Aralık için 365, 2024 yılında 31 Aralık için 366 döndürür', () => {
    expect(dayOfYear(2023, 12, 31)).toBe(365);
    expect(dayOfYear(2024, 12, 31)).toBe(366);
  });

  it('dayOfYear 2024 yılında 1 Mart için 61, 2023 yılında 1 Mart için 60 döndürür', () => {
    expect(dayOfYear(2024, 3, 1)).toBe(61);
    expect(dayOfYear(2023, 3, 1)).toBe(60);
  });

  it('dayOfYear 2023 yılında 28 Şubat için 59 döndürür', () => {
    expect(dayOfYear(2023, 2, 28)).toBe(59);
  });

  it('dayOfYear 2024 yılında 29 Şubat için 60 döndürür', () => {
    expect(dayOfYear(2024, 2, 29)).toBe(60);
  });

  it('dayOfYear ay 0 olduğunda RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 0, 1)).toThrow(RangeError);
  });

  it('dayOfYear ay 13 olduğunda RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 13, 1)).toThrow(RangeError);
  });

  it('dayOfYear 2024 yılında 30 Şubat için RangeError fırlatır', () => {
    expect(() => dayOfYear(2024, 2, 30)).toThrow(RangeError);
  });

  it('dayOfYear 2023 yılında 29 Şubat için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 2, 29)).toThrow(RangeError);
  });

  it('dayOfYear 2023 yılında 31 Nisan için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 4, 31)).toThrow(RangeError);
  });

  it('dayOfYear gün 0 olduğunda RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 5, 0)).toThrow(RangeError);
  });

  it('dayOfYear tam sayı olmayan yıl 2023.5 için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023.5, 1, 1)).toThrow(RangeError);
  });

  it('dayOfYear tam sayı olmayan ay 1.5 için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 1.5, 1)).toThrow(RangeError);
  });

  it('dayOfYear tam sayı olmayan gün 1.5 için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 1, 1.5)).toThrow(RangeError);
  });

  it('dayOfYear yıl NaN olduğunda RangeError fırlatır', () => {
    expect(() => dayOfYear(NaN, 1, 1)).toThrow(RangeError);
  });

  it('dayOfYear yıl 0 olduğunda RangeError fırlatır', () => {
    expect(() => dayOfYear(0, 1, 1)).toThrow(RangeError);
  });

  it('dayOfYear yıl 1 ve 1 Ocak için 1 döndürür', () => {
    expect(dayOfYear(1, 1, 1)).toBe(1);
  });
});
