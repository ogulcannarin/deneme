import { describe, it, expect } from 'vitest';
import { isLeapYear, daysInMonth, dayOfYear } from './calendar_math';

describe('artik yil', () => {
  it('2024 artik yildir (4 ile bolunur)', () => {
    expect(isLeapYear(2024)).toBe(true);
  });
  it('2023 artik yil degildir', () => {
    expect(isLeapYear(2023)).toBe(false);
  });
  it('1900 artik yil degildir (100 ile bolunur, 400 ile bolunmez)', () => {
    expect(isLeapYear(1900)).toBe(false);
  });
  it('2000 artik yildir (400 ile bolunur)', () => {
    expect(isLeapYear(2000)).toBe(true);
  });
});

describe('ayin gun sayisi', () => {
  it('2024 subat ayi 29 gundur', () => {
    expect(daysInMonth(2024, 2)).toBe(29);
  });
  it('2023 subat ayi 28 gundur', () => {
    expect(daysInMonth(2023, 2)).toBe(28);
  });
  it('1900 subat ayi 28 gundur', () => {
    expect(daysInMonth(1900, 2)).toBe(28);
  });
  it('2000 subat ayi 29 gundur', () => {
    expect(daysInMonth(2000, 2)).toBe(29);
  });
  it('2023 ocak ayi 31 gun, nisan ayi 30 gundur', () => {
    expect(daysInMonth(2023, 1)).toBe(31);
    expect(daysInMonth(2023, 4)).toBe(30);
  });
  it('ay 12 (aralik) kabul edilir ve 31 gun doner', () => {
    expect(daysInMonth(2023, 12)).toBe(31);
  });
  it('yil 1 kabul edilir: subat ayi 28 gundur', () => {
    expect(daysInMonth(1, 2)).toBe(28);
  });
  it('ay 0 icin daysInMonth RangeError firlatir', () => {
    expect(() => daysInMonth(2023, 0)).toThrow(RangeError);
  });
  it('ay 13 icin daysInMonth RangeError firlatir', () => {
    expect(() => daysInMonth(2023, 13)).toThrow(RangeError);
  });
  it('tam sayi olmayan ay (1.5) icin daysInMonth RangeError firlatir', () => {
    expect(() => daysInMonth(2023, 1.5)).toThrow(RangeError);
  });
});

describe('yilin gunu', () => {
  it('1 ocak 2023 yilin 1. gunudur', () => {
    expect(dayOfYear(2023, 1, 1)).toBe(1);
  });
  it('31 ocak 2023 yilin 31. gunudur', () => {
    expect(dayOfYear(2023, 1, 31)).toBe(31);
  });
  it('1 mart 2023 yilin 60. gunudur', () => {
    expect(dayOfYear(2023, 3, 1)).toBe(60);
  });
  it('1 mart 2024 yilin 61. gunudur', () => {
    expect(dayOfYear(2024, 3, 1)).toBe(61);
  });
  it('29 subat 2024 yilin 60. gunudur', () => {
    expect(dayOfYear(2024, 2, 29)).toBe(60);
  });
  it('30 nisan 2023 yilin 120. gunudur', () => {
    expect(dayOfYear(2023, 4, 30)).toBe(120);
  });
  it('31 aralik 2023 yilin 365. gunudur', () => {
    expect(dayOfYear(2023, 12, 31)).toBe(365);
  });
  it('31 aralik 2024 yilin 366. gunudur', () => {
    expect(dayOfYear(2024, 12, 31)).toBe(366);
  });
  it('1 ocak yil 1 yilin 1. gunudur', () => {
    expect(dayOfYear(1, 1, 1)).toBe(1);
  });
  it('ay 0 icin dayOfYear RangeError firlatir', () => {
    expect(() => dayOfYear(2023, 0, 1)).toThrow(RangeError);
  });
  it('ay 13 icin dayOfYear RangeError firlatir', () => {
    expect(() => dayOfYear(2023, 13, 1)).toThrow(RangeError);
  });
  it('tam sayi olmayan ay (1.5) icin dayOfYear RangeError firlatir', () => {
    expect(() => dayOfYear(2023, 1.5, 1)).toThrow(RangeError);
  });
  it('29 subat 2023 (artik olmayan yil) icin dayOfYear RangeError firlatir', () => {
    expect(() => dayOfYear(2023, 2, 29)).toThrow(RangeError);
  });
  it('31 nisan 2023 icin dayOfYear RangeError firlatir', () => {
    expect(() => dayOfYear(2023, 4, 31)).toThrow(RangeError);
  });
  it('gun 0 icin dayOfYear RangeError firlatir', () => {
    expect(() => dayOfYear(2023, 1, 0)).toThrow(RangeError);
  });
  it('gun 32 icin dayOfYear RangeError firlatir', () => {
    expect(() => dayOfYear(2023, 1, 32)).toThrow(RangeError);
  });
  it('tam sayi olmayan gun (1.5) icin dayOfYear RangeError firlatir', () => {
    expect(() => dayOfYear(2023, 1, 1.5)).toThrow(RangeError);
  });
});

describe('girdi dogrulama', () => {
  it('tam sayi olmayan yil (2023.5) icin daysInMonth RangeError firlatir', () => {
    expect(() => daysInMonth(2023.5, 1)).toThrow(RangeError);
  });
  it('tam sayi olmayan yil (2023.5) icin dayOfYear RangeError firlatir', () => {
    expect(() => dayOfYear(2023.5, 1, 1)).toThrow(RangeError);
  });
  it('sonsuz yil icin dayOfYear RangeError firlatir', () => {
    expect(() => dayOfYear(Infinity, 1, 1)).toThrow(RangeError);
  });
  it('NaN ay icin dayOfYear RangeError firlatir', () => {
    expect(() => dayOfYear(2023, NaN, 1)).toThrow(RangeError);
  });
  it('yil 0 icin daysInMonth RangeError firlatir', () => {
    expect(() => daysInMonth(0, 1)).toThrow(RangeError);
  });
  it('yil 0 icin dayOfYear RangeError firlatir', () => {
    expect(() => dayOfYear(0, 1, 1)).toThrow(RangeError);
  });
});
