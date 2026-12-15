import { describe, it, expect } from 'vitest';
import { isLeapYear, daysInMonth, dayOfYear } from './calendar_math';

describe('isLeapYear', () => {
  it('4 ile bölünen yıllar artık yıldır, ancak 100 ile bölünüp 400 ile bölünmeyen yıllar artık yıl değildir', () => {
    expect(isLeapYear(2024)).toBe(true);
    expect(isLeapYear(2023)).toBe(false);
    expect(isLeapYear(1900)).toBe(false);
    expect(isLeapYear(2000)).toBe(true);
    expect(isLeapYear(2100)).toBe(false);
  });
});

describe('daysInMonth', () => {
  it('şubat 28 gündür, artık yılda 29 gündür; 1900 artık yıl değildir, 2000 artık yıldır', () => {
    expect(daysInMonth(2023, 2)).toBe(28);
    expect(daysInMonth(2024, 2)).toBe(29);
    expect(daysInMonth(1900, 2)).toBe(28);
    expect(daysInMonth(2000, 2)).toBe(29);
  });

  it('31 günlük aylar için 31, 30 günlük aylar için 30 döndürür', () => {
    expect(daysInMonth(2023, 1)).toBe(31);
    expect(daysInMonth(2023, 4)).toBe(30);
    expect(daysInMonth(2023, 12)).toBe(31);
  });

  it('ay 1 ve 12 kabul edilir; ay 0 ve 13 için RangeError fırlatılır', () => {
    expect(daysInMonth(2023, 1)).toBe(31);
    expect(daysInMonth(2023, 12)).toBe(31);
    expect(() => daysInMonth(2023, 0)).toThrow(RangeError);
    expect(() => daysInMonth(2023, 13)).toThrow(RangeError);
  });
});

describe('dayOfYear', () => {
  it('1 Ocak yılın 1. günüdür; 31 Aralık 2023 için 365, 2024 için 366 döndürür', () => {
    expect(dayOfYear(2023, 1, 1)).toBe(1);
    expect(dayOfYear(2023, 12, 31)).toBe(365);
    expect(dayOfYear(2024, 12, 31)).toBe(366);
  });

  it('1 Mart 2023 için 60, 1 Mart 2024 için 61 döndürür', () => {
    expect(dayOfYear(2023, 3, 1)).toBe(60);
    expect(dayOfYear(2024, 3, 1)).toBe(61);
  });

  it('ay 0 ve 13 için RangeError fırlatılır', () => {
    expect(() => dayOfYear(2023, 0, 1)).toThrow(RangeError);
    expect(() => dayOfYear(2023, 13, 1)).toThrow(RangeError);
  });

  it('artık olmayan yılda 29 Şubat ve ayda olmayan 31 Nisan için RangeError fırlatılır; 2024 de 29 Şubat 60 döndürür', () => {
    expect(() => dayOfYear(2023, 2, 29)).toThrow(RangeError);
    expect(() => dayOfYear(2023, 4, 31)).toThrow(RangeError);
    expect(dayOfYear(2024, 2, 29)).toBe(60);
    expect(dayOfYear(2023, 4, 30)).toBe(120);
  });

  it('gün 0 ve ayın gün sayısını aşan değerler için RangeError fırlatılır', () => {
    expect(() => dayOfYear(2023, 1, 0)).toThrow(RangeError);
    expect(() => dayOfYear(2023, 1, 32)).toThrow(RangeError);
  });
});

describe('tam sayı ve yıl kuralları', () => {
  it('year, month veya day tam sayı değilse (1.5, NaN, Infinity) her fonksiyon RangeError fırlatır', () => {
    expect(() => isLeapYear(2023.5)).toThrow(RangeError);
    expect(() => isLeapYear(NaN)).toThrow(RangeError);
    expect(() => daysInMonth(2023, 1.5)).toThrow(RangeError);
    expect(() => daysInMonth(Infinity, 1)).toThrow(RangeError);
    expect(() => dayOfYear(2023, 1, 1.5)).toThrow(RangeError);
    expect(() => dayOfYear(2023, NaN, 1)).toThrow(RangeError);
    expect(() => dayOfYear(Infinity, 1, 1)).toThrow(RangeError);
  });

  it('year 0 için her fonksiyon RangeError fırlatır; year 1 kabul edilir', () => {
    expect(() => isLeapYear(0)).toThrow(RangeError);
    expect(() => daysInMonth(0, 1)).toThrow(RangeError);
    expect(() => dayOfYear(0, 1, 1)).toThrow(RangeError);
    expect(isLeapYear(1)).toBe(false);
    expect(daysInMonth(1, 2)).toBe(28);
    expect(dayOfYear(1, 1, 1)).toBe(1);
  });
});
