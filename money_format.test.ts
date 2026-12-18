import { describe, it, expect } from 'vitest';
import { MoneyError, formatMoney, parseMoney, allocate } from './money_format';

describe('formatMoney', () => {
  it('en-US puts a known symbol directly before the number, with 2 decimals: 123456 USD gives $1,234.56', () => {
    expect(formatMoney(123456, 'USD', 'en-US')).toBe('$1,234.56');
  });

  it('en-US puts a currency without a symbol as its code before the number with a space: 123456 CHF gives CHF 1,234.56', () => {
    expect(formatMoney(123456, 'CHF', 'en-US')).toBe('CHF 1,234.56');
  });

  it('de-DE puts the symbol after the number with a space, using . for thousands and , for decimals: 123456 EUR gives 1.234,56 €', () => {
    expect(formatMoney(123456, 'EUR', 'de-DE')).toBe('1.234,56 €');
  });

  it('de-DE puts a currency code after the number with a space: 123456 CHF gives 1.234,56 CHF', () => {
    expect(formatMoney(123456, 'CHF', 'de-DE')).toBe('1.234,56 CHF');
  });

  it('tr-TR puts the symbol directly before the number: 123456 TRY gives ₺1.234,56', () => {
    expect(formatMoney(123456, 'TRY', 'tr-TR')).toBe('₺1.234,56');
  });

  it('tr-TR puts a currency code before the number with a space: 123456 CHF gives CHF 1.234,56', () => {
    expect(formatMoney(123456, 'CHF', 'tr-TR')).toBe('CHF 1.234,56');
  });

  it('the known symbols are $ for USD, € for EUR, £ for GBP and ₺ for TRY in en-US: 5 gives $0.05, 5 EUR gives €0.05, 5 GBP gives £0.05, 5 TRY gives ₺0.05', () => {
    expect(formatMoney(5, 'USD', 'en-US')).toBe('$0.05');
    expect(formatMoney(5, 'EUR', 'en-US')).toBe('€0.05');
    expect(formatMoney(5, 'GBP', 'en-US')).toBe('£0.05');
    expect(formatMoney(5, 'TRY', 'en-US')).toBe('₺0.05');
  });

  it('a negative en-US amount gets a leading minus before the symbol: -500 USD gives -$5.00', () => {
    expect(formatMoney(-500, 'USD', 'en-US')).toBe('-$5.00');
  });

  it('a negative de-DE amount gets a leading minus: -500 EUR gives -5,00 €', () => {
    expect(formatMoney(-500, 'EUR', 'de-DE')).toBe('-5,00 €');
  });

  it('a negative tr-TR amount with a symbol gets a leading minus: -500 TRY gives -₺5,00', () => {
    expect(formatMoney(-500, 'TRY', 'tr-TR')).toBe('-₺5,00');
  });

  it('a negative tr-TR amount with a code gets a leading minus before the code: -500 CHF gives -CHF 5,00', () => {
    expect(formatMoney(-500, 'CHF', 'tr-TR')).toBe('-CHF 5,00');
  });

  it('the fraction is always shown with exactly 2 digits, zero-padded: 5 USD gives $0.05 and 100 USD gives $1.00', () => {
    expect(formatMoney(5, 'USD', 'en-US')).toBe('$0.05');
    expect(formatMoney(100, 'USD', 'en-US')).toBe('$1.00');
  });

  it('zero is formatted as 0.00 without a minus sign, including negative zero: 0 and -0 in USD en-US give $0.00', () => {
    expect(formatMoney(0, 'USD', 'en-US')).toBe('$0.00');
    expect(formatMoney(-0, 'USD', 'en-US')).toBe('$0.00');
  });

  it('a thousands group separator appears every three digits: 123456789 USD en-US gives $1,234,567.89', () => {
    expect(formatMoney(123456789, 'USD', 'en-US')).toBe('$1,234,567.89');
  });

  it('an amount below 1000 has no thousands separator: 99900 EUR de-DE gives 999,00 €', () => {
    expect(formatMoney(99900, 'EUR', 'de-DE')).toBe('999,00 €');
  });

  it('a non-integer minor (1.5, NaN or Infinity) throws MoneyError', () => {
    expect(() => formatMoney(1.5, 'USD', 'en-US')).toThrow(MoneyError);
    expect(() => formatMoney(NaN, 'USD', 'en-US')).toThrow(MoneyError);
    expect(() => formatMoney(Infinity, 'USD', 'en-US')).toThrow(MoneyError);
  });

  it('a currency that is not 3 upper-case letters (usd, US, USDX, US1, empty) throws MoneyError', () => {
    expect(() => formatMoney(100, 'usd', 'en-US')).toThrow(MoneyError);
    expect(() => formatMoney(100, 'US', 'en-US')).toThrow(MoneyError);
    expect(() => formatMoney(100, 'USDX', 'en-US')).toThrow(MoneyError);
    expect(() => formatMoney(100, 'US1', 'en-US')).toThrow(MoneyError);
    expect(() => formatMoney(100, '', 'en-US')).toThrow(MoneyError);
  });
});

describe('parseMoney', () => {
  it('en-US parses formatMoney output with a symbol: $1,234.56 gives minor 123456 and currency USD', () => {
    expect(parseMoney('$1,234.56', 'en-US')).toEqual({ minor: 123456, currency: 'USD' });
  });

  it('de-DE parses formatMoney output with a symbol after the number: 1.234,56 € gives minor 123456 and currency EUR', () => {
    expect(parseMoney('1.234,56 €', 'de-DE')).toEqual({ minor: 123456, currency: 'EUR' });
  });

  it('tr-TR parses formatMoney output with a symbol before the number: ₺1.234,56 gives minor 123456 and currency TRY', () => {
    expect(parseMoney('₺1.234,56', 'tr-TR')).toEqual({ minor: 123456, currency: 'TRY' });
  });

  it('en-US parses a currency code before the number with a space: CHF 1,234.56 gives currency CHF', () => {
    expect(parseMoney('CHF 1,234.56', 'en-US')).toEqual({ minor: 123456, currency: 'CHF' });
  });

  it('de-DE parses a currency code after the number with a space: 5,00 EUR gives minor 500 and currency EUR', () => {
    expect(parseMoney('5,00 EUR', 'de-DE')).toEqual({ minor: 500, currency: 'EUR' });
  });

  it('de-DE rejects a currency code written before the number: EUR 5,00 throws MoneyError', () => {
    expect(() => parseMoney('EUR 5,00', 'de-DE')).toThrow(MoneyError);
  });

  it('tr-TR parses a currency code before the number with a space: CHF 1.234,56 gives currency CHF', () => {
    expect(parseMoney('CHF 1.234,56', 'tr-TR')).toEqual({ minor: 123456, currency: 'CHF' });
  });

  it('en-US accepts USD written as a code and returns the code: USD 5.00 gives minor 500 and currency USD', () => {
    expect(parseMoney('USD 5.00', 'en-US')).toEqual({ minor: 500, currency: 'USD' });
  });

  it('a currency code is accepted when it is any 3 upper-case letters: XYZ 5.00 in en-US gives currency XYZ', () => {
    expect(parseMoney('XYZ 5.00', 'en-US')).toEqual({ minor: 500, currency: 'XYZ' });
  });

  it('surrounding whitespace is accepted: two spaces and a tab around $5.00 give minor 500', () => {
    expect(parseMoney('  $5.00\t', 'en-US').minor).toBe(500);
  });

  it('an amount without thousands separators is accepted: $1234.56 gives minor 123456 and 1234,56 € gives 123456', () => {
    expect(parseMoney('$1234.56', 'en-US').minor).toBe(123456);
    expect(parseMoney('1234,56 €', 'de-DE').minor).toBe(123456);
  });

  it('an amount without a decimal part means whole units: $12 gives minor 1200 and 12 € in de-DE gives 1200', () => {
    expect(parseMoney('$12', 'en-US').minor).toBe(1200);
    expect(parseMoney('12 €', 'de-DE').minor).toBe(1200);
  });

  it('a negative en-US amount with a symbol parses to a negative minor: -$5.00 gives minor -500', () => {
    expect(parseMoney('-$5.00', 'en-US')).toEqual({ minor: -500, currency: 'USD' });
  });

  it('negative amounts parse in de-DE and tr-TR, with a symbol or a code: -5,00 € gives -500, -₺5,00 gives -500, -CHF 5,00 gives -500', () => {
    expect(parseMoney('-5,00 €', 'de-DE')).toEqual({ minor: -500, currency: 'EUR' });
    expect(parseMoney('-₺5,00', 'tr-TR')).toEqual({ minor: -500, currency: 'TRY' });
    expect(parseMoney('-CHF 5,00', 'tr-TR')).toEqual({ minor: -500, currency: 'CHF' });
  });

  it('negative zero parses to minor 0 without a minus sign: -0,00 € in de-DE gives minor 0', () => {
    expect(parseMoney('-0,00 €', 'de-DE').minor).toBe(0);
  });

  it('one decimal digit throws MoneyError: $5.0 in en-US and 5,0 € in de-DE', () => {
    expect(() => parseMoney('$5.0', 'en-US')).toThrow(MoneyError);
    expect(() => parseMoney('5,0 €', 'de-DE')).toThrow(MoneyError);
  });

  it('three decimal digits throw MoneyError: $5.000 in en-US and 5,000 € in de-DE', () => {
    expect(() => parseMoney('$5.000', 'en-US')).toThrow(MoneyError);
    expect(() => parseMoney('5,000 €', 'de-DE')).toThrow(MoneyError);
  });

  it('wrong separators for the locale throw MoneyError: $5,00 in en-US, 5.00 € in de-DE, 1,234.56 € in de-DE', () => {
    expect(() => parseMoney('$5,00', 'en-US')).toThrow(MoneyError);
    expect(() => parseMoney('5.00 €', 'de-DE')).toThrow(MoneyError);
    expect(() => parseMoney('1,234.56 €', 'de-DE')).toThrow(MoneyError);
  });

  it('thousands groups that are not groups of three throw MoneyError: $1,23.45, $12,34 and $1,2345 in en-US', () => {
    expect(() => parseMoney('$1,23.45', 'en-US')).toThrow(MoneyError);
    expect(() => parseMoney('$12,34', 'en-US')).toThrow(MoneyError);
    expect(() => parseMoney('$1,2345', 'en-US')).toThrow(MoneyError);
  });

  it('correct thousands groups are accepted: $123,456.78 gives minor 12345678 and $1,234,567 gives minor 123456700', () => {
    expect(parseMoney('$123,456.78', 'en-US').minor).toBe(12345678);
    expect(parseMoney('$1,234,567', 'en-US').minor).toBe(123456700);
  });

  it('an amount with no currency throws MoneyError: 1,234.56 in en-US, 1.234,56 in de-DE, 5 in tr-TR', () => {
    expect(() => parseMoney('1,234.56', 'en-US')).toThrow(MoneyError);
    expect(() => parseMoney('1.234,56', 'de-DE')).toThrow(MoneyError);
    expect(() => parseMoney('5', 'tr-TR')).toThrow(MoneyError);
  });

  it('an unknown currency symbol throws MoneyError: ¥5.00 in en-US, ¥5,00 in tr-TR, 5,00 ¥ in de-DE', () => {
    expect(() => parseMoney('¥5.00', 'en-US')).toThrow(MoneyError);
    expect(() => parseMoney('¥5,00', 'tr-TR')).toThrow(MoneyError);
    expect(() => parseMoney('5,00 ¥', 'de-DE')).toThrow(MoneyError);
  });

  it('a currency code that is not 3 upper-case letters throws MoneyError: usd 5.00 and US 5.00 in en-US', () => {
    expect(() => parseMoney('usd 5.00', 'en-US')).toThrow(MoneyError);
    expect(() => parseMoney('US 5.00', 'en-US')).toThrow(MoneyError);
  });

  it('an empty or whitespace-only text throws MoneyError', () => {
    expect(() => parseMoney('', 'en-US')).toThrow(MoneyError);
    expect(() => parseMoney('   ', 'de-DE')).toThrow(MoneyError);
  });

  it('parseMoney reverses formatMoney for every locale, with symbols and codes, for 0, 5, 99, 100, 123456789 and -500', () => {
    const locales = ['en-US', 'de-DE', 'tr-TR'] as const;
    const currencies = ['USD', 'EUR', 'TRY', 'CHF'];
    const amounts = [0, 5, 99, 100, 123456789, -500];
    for (const locale of locales) {
      for (const currency of currencies) {
        for (const amount of amounts) {
          const text = formatMoney(amount, currency, locale);
          expect(parseMoney(text, locale)).toEqual({ minor: amount, currency });
        }
      }
    }
  });
});

describe('allocate', () => {
  it('splits 100 into three equal ratios as [34, 33, 33]', () => {
    expect(allocate(100, [1, 1, 1])).toEqual([34, 33, 33]);
  });

  it('gives each share the floor of its exact part and the shares sum to the amount: allocate(10, [1, 2, 3]) gives [2, 3, 5]', () => {
    const shares = allocate(10, [1, 2, 3]);
    expect(shares).toEqual([2, 3, 5]);
    expect(shares.reduce((a, b) => a + b, 0)).toBe(10);
  });

  it('gives the leftover unit to the largest fractional remainder: allocate(100, [1, 2, 3]) gives [17, 33, 50]', () => {
    expect(allocate(100, [1, 2, 3])).toEqual([17, 33, 50]);
  });

  it('gives the leftover to the lower index when remainders tie: allocate(1, [1, 1]) gives [1, 0] and allocate(2, [1, 1, 1]) gives [1, 1, 0]', () => {
    expect(allocate(1, [1, 1])).toEqual([1, 0]);
    expect(allocate(2, [1, 1, 1])).toEqual([1, 1, 0]);
  });

  it('gives a later index the leftover when its remainder is larger: allocate(1, [1, 2]) gives [0, 1]', () => {
    expect(allocate(1, [1, 2])).toEqual([0, 1]);
  });

  it('a zero ratio gets a zero share: allocate(7, [0, 1]) gives [0, 7]', () => {
    expect(allocate(7, [0, 1])).toEqual([0, 7]);
  });

  it('an amount of 0 gives all zero shares: allocate(0, [1, 2]) gives [0, 0]', () => {
    expect(allocate(0, [1, 2])).toEqual([0, 0]);
  });

  it('the result has one share per ratio: allocate(5, [1]) gives [5]', () => {
    expect(allocate(5, [1])).toEqual([5]);
  });

  it('exact halves split evenly: allocate(100, [0.5, 0.5]) gives [50, 50]', () => {
    expect(allocate(100, [0.5, 0.5])).toEqual([50, 50]);
  });

  it('a negative or non-integer minor throws MoneyError: -1 and 1.5', () => {
    expect(() => allocate(-1, [1, 1])).toThrow(MoneyError);
    expect(() => allocate(1.5, [1, 1])).toThrow(MoneyError);
  });

  it('a negative ratio throws MoneyError: [-1, 2] and [1, -0.5]', () => {
    expect(() => allocate(10, [-1, 2])).toThrow(MoneyError);
    expect(() => allocate(10, [1, -0.5])).toThrow(MoneyError);
  });

  it('a ratio sum that is not positive throws MoneyError: [0, 0] and an empty list', () => {
    expect(() => allocate(10, [0, 0])).toThrow(MoneyError);
    expect(() => allocate(10, [])).toThrow(MoneyError);
  });

  it('a NaN or Infinity ratio throws MoneyError: [NaN, 1] and [Infinity, 1]', () => {
    expect(() => allocate(10, [NaN, 1])).toThrow(MoneyError);
    expect(() => allocate(10, [Infinity, 1])).toThrow(MoneyError);
  });
});
