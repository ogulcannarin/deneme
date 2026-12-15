import { describe, it, expect } from 'vitest';
import { isLeapYear, daysInMonth, dayOfYear } from './calendar_math';

describe('isLeapYear', () => {
  it('isLeapYear: 2024 artik yildir ve true doner', () => {
    expect(isLeapYear(2024)).toBe(true);
  });
  it('isLeapYear: 2023 artik yil degildir ve false doner', () => {
    expect(isLeapYear(2023)).toBe(false);
  });
  it('isLeapYear: 1900 yuzyil yilidir ve 400 ile bolunmedigi icin false doner', () => {
    expect(isLeapYear(1900)).toBe(false);
  });
  it('isLeapYear: 2000 hem 100 hem 400 ile bolundugu icin true doner', () => {
    expect(isLeapYear(2000)).toBe(true);
  });
  it('isLeapYear: yil 0 ise RangeError firlatir', () => {
    expect(() => isLeapYear(0)).toThrow(RangeError);
  });
  it('isLeapYear: yil tam sayi degilse RangeError firlatir', () => {
    expect(() => isLeapYear(2024.5)).toThrow(RangeError);
  });
});

describe('daysInMonth', () => {
  it('daysInMonth: 2024 Subat 29 gun doner', () => {
    expect(daysInMonth(2024, 2)).toBe(29);
  });
  it('daysInMonth: 2023 Subat 28 gun doner', () => {
    expect(daysInMonth(2023, 2)).toBe(28);
  });
  it('daysInMonth: Nisan 2024 icin 30, Ocak 2024 icin 31 doner', () => {
    expect(daysInMonth(2024, 4)).toBe(30);
    expect(daysInMonth(2024, 1)).toBe(31);
  });
  it('daysInMonth: ay 1 ve 12 sinir degerleri kabul edilir ve 31 doner', () => {
    expect(daysInMonth(2024, 1)).toBe(31);
    expect(daysInMonth(2024, 12)).toBe(31);
  });
  it('daysInMonth: ay 0 icin RangeError firlatir', () => {
    expect(() => daysInMonth(2024, 0)).toThrow(RangeError);
  });
  it('daysInMonth: ay 13 icin RangeError firlatir', () => {
    expect(() => daysInMonth(2024, 13)).toThrow(RangeError);
  });
  it('daysInMonth: ay tam sayi degilse RangeError firlatir', () => {
    expect(() => daysInMonth(2024, 1.5)).toThrow(RangeError);
  });
  it('daysInMonth: yil 0 icin RangeError firlatir', () => {
    expect(() => daysInMonth(0, 1)).toThrow(RangeError);
  });
  it('daysInMonth: yil tam sayi degilse RangeError firlatir', () => {
    expect(() => daysInMonth(2024.5, 1)).toThrow(RangeError);
  });
});

describe('dayOfYear', () => {
  it('dayOfYear: 1 Ocak icin 1 doner', () => {
    expect(dayOfYear(2024, 1, 1)).toBe(1);
  });
  it('dayOfYear: 31 Aralik 2023 icin 365 doner', () => {
    expect(dayOfYear(2023, 12, 31)).toBe(365);
  });
  it('dayOfYear: 31 Aralik 2024 icin 366 doner', () => {
    expect(dayOfYear(2024, 12, 31)).toBe(366);
  });
  it('dayOfYear: 1 Mart 2024 icin 61, 1 Mart 2023 icin 60 doner', () => {
    expect(dayOfYear(2024, 3, 1)).toBe(61);
    expect(dayOfYear(2023, 3, 1)).toBe(60);
  });
  it('dayOfYear: 29 Subat 2024 icin 60 doner', () => {
    expect(dayOfYear(2024, 2, 29)).toBe(60);
  });
  it('dayOfYear: 29 Subat 2023 icin RangeError firlatir', () => {
    expect(() => dayOfYear(2023, 2, 29)).toThrow(RangeError);
  });
  it('dayOfYear: 30 Subat icin RangeError firlatir', () => {
    expect(() => dayOfYear(2024, 2, 30)).toThrow(RangeError);
  });
  it('dayOfYear: 31 Nisan icin RangeError firlatir', () => {
    expect(() => dayOfYear(2024, 4, 31)).toThrow(RangeError);
  });
  it('dayOfYear: gun 0 icin RangeError firlatir', () => {
    expect(() => dayOfYear(2024, 1, 0)).toThrow(RangeError);
  });
  it('dayOfYear: ay 0 ve ay 13 icin RangeError firlatir', () => {
    expect(() => dayOfYear(2024, 0, 1)).toThrow(RangeError);
    expect(() => dayOfYear(2024, 13, 1)).toThrow(RangeError);
  });
  it('dayOfYear: ay, gun veya yil tam sayi degilse RangeError firlatir', () => {
    expect(() => dayOfYear(2024, 1.5, 1)).toThrow(RangeError);
    expect(() => dayOfYear(2024, 1, 1.5)).toThrow(RangeError);
    expect(() => dayOfYear(2024.5, 1, 1)).toThrow(RangeError);
  });
  it('dayOfYear: yil 0 icin RangeError firlatir', () => {
    expect(() => dayOfYear(0, 1, 1)).toThrow(RangeError);
  });
});
