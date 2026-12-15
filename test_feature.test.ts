import { describe, it, expect } from 'vitest';
import { isLeapYear, daysInMonth, dayOfYear } from './calendar_math';

describe('isLeapYear', () => {
  it('2024 yılı 4 ile bölünür, artık yıl olarak true döner', () => {
    expect(isLeapYear(2024)).toBe(true);
  });

  it('2023 yılı artık yıl değildir, false döner', () => {
    expect(isLeapYear(2023)).toBe(false);
  });

  it('1900 yılı 100 ile bölünür ama 400 ile bölünmez, false döner', () => {
    expect(isLeapYear(1900)).toBe(false);
  });

  it('2000 yılı 400 ile bölünür, true döner', () => {
    expect(isLeapYear(2000)).toBe(true);
  });

  it('2100 yılı 100 ile bölünür ve 400 ile bölünmez, false döner', () => {
    expect(isLeapYear(2100)).toBe(false);
  });

  it('1 yılı kabul edilir ve false döner', () => {
    expect(isLeapYear(1)).toBe(false);
  });

  it('yıl 0 için RangeError fırlatır', () => {
    expect(() => isLeapYear(0)).toThrow(RangeError);
  });

  it('yıl -1 için RangeError fırlatır', () => {
    expect(() => isLeapYear(-1)).toThrow(RangeError);
  });

  it('tam sayı olmayan yıl 2024.5 için RangeError fırlatır', () => {
    expect(() => isLeapYear(2024.5)).toThrow(RangeError);
  });

  it('yıl NaN için RangeError fırlatır', () => {
    expect(() => isLeapYear(NaN)).toThrow(RangeError);
  });

  it('yıl Infinity için RangeError fırlatır', () => {
    expect(() => isLeapYear(Infinity)).toThrow(RangeError);
  });
});

describe('daysInMonth', () => {
  it('Ocak 2023 için 31 gün döner', () => {
    expect(daysInMonth(2023, 1)).toBe(31);
  });

  it('Nisan 2023 için 30 gün döner', () => {
    expect(daysInMonth(2023, 4)).toBe(30);
  });

  it('Aralık 2023 için 31 gün döner (ay 12 kabul edilir)', () => {
    expect(daysInMonth(2023, 12)).toBe(31);
  });

  it('Şubat 2023 için 28 gün döner', () => {
    expect(daysInMonth(2023, 2)).toBe(28);
  });

  it('Şubat 2024 için 29 gün döner', () => {
    expect(daysInMonth(2024, 2)).toBe(29);
  });

  it('Şubat 1900 için 28 gün döner', () => {
    expect(daysInMonth(1900, 2)).toBe(28);
  });

  it('Şubat 2000 için 29 gün döner', () => {
    expect(daysInMonth(2000, 2)).toBe(29);
  });

  it('ay 0 için RangeError fırlatır', () => {
    expect(() => daysInMonth(2023, 0)).toThrow(RangeError);
  });

  it('ay 13 için RangeError fırlatır', () => {
    expect(() => daysInMonth(2023, 13)).toThrow(RangeError);
  });

  it('tam sayı olmayan ay 1.5 için RangeError fırlatır', () => {
    expect(() => daysInMonth(2023, 1.5)).toThrow(RangeError);
  });

  it('ay NaN için RangeError fırlatır', () => {
    expect(() => daysInMonth(2023, NaN)).toThrow(RangeError);
  });

  it('tam sayı olmayan yıl 2023.5 için RangeError fırlatır', () => {
    expect(() => daysInMonth(2023.5, 1)).toThrow(RangeError);
  });

  it('yıl 0 için RangeError fırlatır (daysInMonth)', () => {
    expect(() => daysInMonth(0, 1)).toThrow(RangeError);
  });

  it('yıl -5 için RangeError fırlatır (daysInMonth)', () => {
    expect(() => daysInMonth(-5, 1)).toThrow(RangeError);
  });
});

describe('dayOfYear', () => {
  it('1 Ocak için sonuç 1 döner', () => {
    expect(dayOfYear(2023, 1, 1)).toBe(1);
  });

  it('1 Ocak yıl 1 için sonuç 1 döner', () => {
    expect(dayOfYear(1, 1, 1)).toBe(1);
  });

  it('28 Şubat 2023 için sonuç 59 döner', () => {
    expect(dayOfYear(2023, 2, 28)).toBe(59);
  });

  it('1 Mart 2023 için sonuç 60 döner (artık yıl değil)', () => {
    expect(dayOfYear(2023, 3, 1)).toBe(60);
  });

  it('29 Şubat 2024 için sonuç 60 döner (artık yıl)', () => {
    expect(dayOfYear(2024, 2, 29)).toBe(60);
  });

  it('1 Mart 2024 için sonuç 61 döner', () => {
    expect(dayOfYear(2024, 3, 1)).toBe(61);
  });

  it('31 Aralık 2023 için sonuç 365 döner', () => {
    expect(dayOfYear(2023, 12, 31)).toBe(365);
  });

  it('31 Aralık 2024 için sonuç 366 döner', () => {
    expect(dayOfYear(2024, 12, 31)).toBe(366);
  });

  it('29 Şubat 2023 için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 2, 29)).toThrow(RangeError);
  });

  it('30 Şubat 2024 için RangeError fırlatır', () => {
    expect(() => dayOfYear(2024, 2, 30)).toThrow(RangeError);
  });

  it('31 Nisan 2023 için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 4, 31)).toThrow(RangeError);
  });

  it('gün 0 için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 1, 0)).toThrow(RangeError);
  });

  it('gün 32 için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 1, 32)).toThrow(RangeError);
  });

  it('ay 0 için RangeError fırlatır (dayOfYear)', () => {
    expect(() => dayOfYear(2023, 0, 1)).toThrow(RangeError);
  });

  it('ay 13 için RangeError fırlatır (dayOfYear)', () => {
    expect(() => dayOfYear(2023, 13, 1)).toThrow(RangeError);
  });

  it('yıl 0 için RangeError fırlatır (dayOfYear)', () => {
    expect(() => dayOfYear(0, 1, 1)).toThrow(RangeError);
  });

  it('gün 1.5 için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 1, 1.5)).toThrow(RangeError);
  });

  it('ay 2.5 için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 2.5, 1)).toThrow(RangeError);
  });

  it('yıl 2023.5 için RangeError fırlatır (dayOfYear)', () => {
    expect(() => dayOfYear(2023.5, 1, 1)).toThrow(RangeError);
  });

  it('gün NaN için RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 1, NaN)).toThrow(RangeError);
  });
});
