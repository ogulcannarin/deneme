import { describe, it, expect } from 'vitest';
import { isLeapYear, daysInMonth, dayOfYear } from './calendar_math';

describe('isLeapYear', () => {
  it('isLeapYear: 2024 yılı artık yıldır ve true döner', () => {
    expect(isLeapYear(2024)).toBe(true);
  });

  it('isLeapYear: 2023 yılı artık yıl değildir ve false döner', () => {
    expect(isLeapYear(2023)).toBe(false);
  });

  it('isLeapYear: 1900 yılı 100 e bölünüp 400 e bölünmediği için false döner', () => {
    expect(isLeapYear(1900)).toBe(false);
  });

  it('isLeapYear: 2000 yılı 400 e bölünür ve true döner', () => {
    expect(isLeapYear(2000)).toBe(true);
  });

  it('isLeapYear: 4 yılı true, 1 yılı false döner', () => {
    expect(isLeapYear(4)).toBe(true);
    expect(isLeapYear(1)).toBe(false);
  });
});

describe('daysInMonth', () => {
  it('daysInMonth: Şubat 2024 ve 2000 için 29, Şubat 2023 ve 1900 için 28 döner', () => {
    expect(daysInMonth(2024, 2)).toBe(29);
    expect(daysInMonth(2000, 2)).toBe(29);
    expect(daysInMonth(2023, 2)).toBe(28);
    expect(daysInMonth(1900, 2)).toBe(28);
  });

  it('daysInMonth: Ocak, Mart, Mayıs, Temmuz, Ağustos, Ekim ve Aralık 2023 için 31 döner', () => {
    const months = [1, 3, 5, 7, 8, 10, 12];
    for (const m of months) {
      expect(daysInMonth(2023, m)).toBe(31);
    }
  });

  it('daysInMonth: Nisan, Haziran, Eylül ve Kasım 2023 için 30 döner', () => {
    const months = [4, 6, 9, 11];
    for (const m of months) {
      expect(daysInMonth(2023, m)).toBe(30);
    }
  });

  it('daysInMonth: ay 0 ve 13 için RangeError fırlatır', () => {
    expect(() => daysInMonth(2023, 0)).toThrow(RangeError);
    expect(() => daysInMonth(2023, 13)).toThrow(RangeError);
  });
});

describe('dayOfYear', () => {
  it('dayOfYear: 1 Ocak 2023 için 1, 31 Ocak 2023 için 31, 1 Şubat 2023 için 32 döner', () => {
    expect(dayOfYear(2023, 1, 1)).toBe(1);
    expect(dayOfYear(2023, 1, 31)).toBe(31);
    expect(dayOfYear(2023, 2, 1)).toBe(32);
  });

  it('dayOfYear: 31 Aralık 2023 için 365, 31 Aralık 2024 için 366, 1 Mart 2024 için 61 döner', () => {
    expect(dayOfYear(2023, 12, 31)).toBe(365);
    expect(dayOfYear(2024, 12, 31)).toBe(366);
    expect(dayOfYear(2024, 3, 1)).toBe(61);
  });

  it('dayOfYear: 29 Şubat 2024 için 60, 30 Nisan 2023 için 120 döner', () => {
    expect(dayOfYear(2024, 2, 29)).toBe(60);
    expect(dayOfYear(2023, 4, 30)).toBe(120);
  });

  it('dayOfYear: yıl 1 iken 1 Ocak için 1, 31 Aralık için 365 döner', () => {
    expect(dayOfYear(1, 1, 1)).toBe(1);
    expect(dayOfYear(1, 12, 31)).toBe(365);
  });

  it('dayOfYear: ay 0 ve 13 için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 0, 1)).toThrow(RangeError);
    expect(() => dayOfYear(2023, 13, 1)).toThrow(RangeError);
  });

  it('dayOfYear: 30 Şubat 2024, 29 Şubat 2023 ve 31 Nisan 2023 için RangeError fırlatır', () => {
    expect(() => dayOfYear(2024, 2, 30)).toThrow(RangeError);
    expect(() => dayOfYear(2023, 2, 29)).toThrow(RangeError);
    expect(() => dayOfYear(2023, 4, 31)).toThrow(RangeError);
  });

  it('dayOfYear: Ocak ayında gün 0 ve 32 için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 1, 0)).toThrow(RangeError);
    expect(() => dayOfYear(2023, 1, 32)).toThrow(RangeError);
  });

  it('dayOfYear: yıl, ay veya gün tam sayı değilse ya da NaN ise RangeError fırlatır', () => {
    expect(() => dayOfYear(2023.5, 1, 1)).toThrow(RangeError);
    expect(() => dayOfYear(2023, 1.5, 1)).toThrow(RangeError);
    expect(() => dayOfYear(2023, 1, 1.5)).toThrow(RangeError);
    expect(() => dayOfYear(2023, 1, NaN)).toThrow(RangeError);
  });

  it('dayOfYear: yıl 0 için RangeError fırlatır', () => {
    expect(() => dayOfYear(0, 1, 1)).toThrow(RangeError);
  });
});
