import { describe, it, expect } from 'vitest';
import { isLeapYear, daysInMonth, dayOfYear } from './calendar_math';

describe('isLeapYear', () => {
  it('2024 yılı artık yıldır', () => {
    expect(isLeapYear(2024)).toBe(true);
  });

  it('2023 yılı artık yıl değildir', () => {
    expect(isLeapYear(2023)).toBe(false);
  });

  it('1900 yılı 100e bölündüğü ve 400e bölünmediği için artık yıl değildir', () => {
    expect(isLeapYear(1900)).toBe(false);
  });

  it('2000 yılı 400e bölündüğü için artık yıldır', () => {
    expect(isLeapYear(2000)).toBe(true);
  });

  it('yıl 1 kabul edilir ve yıl 0 RangeError fırlatır', () => {
    expect(isLeapYear(1)).toBe(false);
    expect(() => isLeapYear(0)).toThrow(RangeError);
  });

  it('negatif yıl RangeError fırlatır', () => {
    expect(() => isLeapYear(-4)).toThrow(RangeError);
  });

  it('tam sayı olmayan yıl (1.5, NaN, Infinity) RangeError fırlatır', () => {
    expect(() => isLeapYear(2024.5)).toThrow(RangeError);
    expect(() => isLeapYear(NaN)).toThrow(RangeError);
    expect(() => isLeapYear(Infinity)).toThrow(RangeError);
  });
});

describe('daysInMonth', () => {
  it('31 gün çeken aylarda 31 döner', () => {
    const months = [1, 3, 5, 7, 8, 10, 12];
    for (const m of months) {
      expect(daysInMonth(2023, m)).toBe(31);
    }
  });

  it('30 gün çeken aylarda 30 döner', () => {
    const months = [4, 6, 9, 11];
    for (const m of months) {
      expect(daysInMonth(2023, m)).toBe(30);
    }
  });

  it('Şubat 2023 için 28 döner', () => {
    expect(daysInMonth(2023, 2)).toBe(28);
  });

  it('Şubat artık yılda 29 döner (2024 ve 2000)', () => {
    expect(daysInMonth(2024, 2)).toBe(29);
    expect(daysInMonth(2000, 2)).toBe(29);
  });

  it('Şubat 1900 için 28 döner', () => {
    expect(daysInMonth(1900, 2)).toBe(28);
  });

  it('ay 0 ve 13 RangeError fırlatır', () => {
    expect(() => daysInMonth(2024, 0)).toThrow(RangeError);
    expect(() => daysInMonth(2024, 13)).toThrow(RangeError);
  });

  it('tam sayı olmayan ay (1.5, NaN) RangeError fırlatır', () => {
    expect(() => daysInMonth(2024, 1.5)).toThrow(RangeError);
    expect(() => daysInMonth(2024, NaN)).toThrow(RangeError);
  });

  it('yıl 0 ve tam sayı olmayan yıl daysInMonth için RangeError fırlatır', () => {
    expect(() => daysInMonth(0, 1)).toThrow(RangeError);
    expect(() => daysInMonth(2024.5, 1)).toThrow(RangeError);
  });
});

describe('dayOfYear', () => {
  it('1 Ocak ve 31 Aralık 2023 için sıra numarası 1 ve 365 döner', () => {
    expect(dayOfYear(2023, 1, 1)).toBe(1);
    expect(dayOfYear(2023, 12, 31)).toBe(365);
  });

  it('2024 yılında 31 Aralık 366 döner', () => {
    expect(dayOfYear(2024, 12, 31)).toBe(366);
  });

  it('artık yılda 1 Mart 61, artık olmayan yılda 1 Mart 60 döner', () => {
    expect(dayOfYear(2024, 3, 1)).toBe(61);
    expect(dayOfYear(2023, 3, 1)).toBe(60);
  });

  it('29 Şubat 2024 yılın 60. günüdür', () => {
    expect(dayOfYear(2024, 2, 29)).toBe(60);
  });

  it('artık olmayan yılda 29 Şubat RangeError fırlatır', () => {
    expect(() => dayOfYear(2023, 2, 29)).toThrow(RangeError);
  });

  it('dayOfYear için ay 0 ve 13 RangeError fırlatır', () => {
    expect(() => dayOfYear(2024, 0, 1)).toThrow(RangeError);
    expect(() => dayOfYear(2024, 13, 1)).toThrow(RangeError);
  });

  it('gün 0 ve ayda olmayan gün (Ocak 32, Nisan 31) RangeError fırlatır', () => {
    expect(() => dayOfYear(2024, 1, 0)).toThrow(RangeError);
    expect(() => dayOfYear(2024, 1, 32)).toThrow(RangeError);
    expect(() => dayOfYear(2024, 4, 31)).toThrow(RangeError);
  });

  it('2024 yılının her günü için sıra numarası bir artarak 1den 366ya gider', () => {
    let expected = 1;
    for (let m = 1; m <= 12; m++) {
      const dim = daysInMonth(2024, m);
      for (let d = 1; d <= dim; d++) {
        expect(dayOfYear(2024, m, d)).toBe(expected);
        expected++;
      }
    }
    expect(expected).toBe(367);
  });

  it('tam sayı olmayan veya yılı 0 olan giriş dayOfYear için RangeError fırlatır', () => {
    expect(() => dayOfYear(2024, 1, 1.5)).toThrow(RangeError);
    expect(() => dayOfYear(NaN, 1, 1)).toThrow(RangeError);
    expect(() => dayOfYear(0, 1, 1)).toThrow(RangeError);
    expect(() => dayOfYear(2024, 1.5, 1)).toThrow(RangeError);
  });
});
