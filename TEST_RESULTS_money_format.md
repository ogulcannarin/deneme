# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `money_format.test.ts`, the acceptance suite the task owner approved before any code was written (tsaf26076bcd84).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 55 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| allocate > a NaN or Infinity ratio throws MoneyError: [NaN, 1] and [Infinity, 1] | passed |
| allocate > a negative or non-integer minor throws MoneyError: -1 and 1.5 | passed |
| allocate > a negative ratio throws MoneyError: [-1, 2] and [1, -0.5] | passed |
| allocate > a ratio sum that is not positive throws MoneyError: [0, 0] and an empty list | passed |
| allocate > a zero ratio gets a zero share: allocate(7, [0, 1]) gives [0, 7] | passed |
| allocate > an amount of 0 gives all zero shares: allocate(0, [1, 2]) gives [0, 0] | passed |
| allocate > exact halves split evenly: allocate(100, [0.5, 0.5]) gives [50, 50] | passed |
| allocate > gives a later index the leftover when its remainder is larger: allocate(1, [1, 2]) gives [0, 1] | passed |
| allocate > gives each share the floor of its exact part and the shares sum to the amount: allocate(10, [1, 2, 3]) gives  | passed |
| allocate > gives the leftover to the lower index when remainders tie: allocate(1, [1, 1]) gives [1, 0] and allocate(2, [ | passed |
| allocate > gives the leftover unit to the largest fractional remainder: allocate(100, [1, 2, 3]) gives [17, 33, 50] | passed |
| allocate > splits 100 into three equal ratios as [34, 33, 33] | passed |
| allocate > the result has one share per ratio: allocate(5, [1]) gives [5] | passed |
| formatMoney > a currency that is not 3 upper-case letters (usd, US, USDX, US1, empty) throws MoneyError | passed |
| formatMoney > a negative de-DE amount gets a leading minus: -500 EUR gives -5,00 € | passed |
| formatMoney > a negative en-US amount gets a leading minus before the symbol: -500 USD gives -$5.00 | passed |
| formatMoney > a negative tr-TR amount with a code gets a leading minus before the code: -500 CHF gives -CHF 5,00 | passed |
| formatMoney > a negative tr-TR amount with a symbol gets a leading minus: -500 TRY gives -₺5,00 | passed |
| formatMoney > a non-integer minor (1.5, NaN or Infinity) throws MoneyError | passed |
| formatMoney > a thousands group separator appears every three digits: 123456789 USD en-US gives $1,234,567.89 | passed |
| formatMoney > an amount below 1000 has no thousands separator: 99900 EUR de-DE gives 999,00 € | passed |
| formatMoney > de-DE puts a currency code after the number with a space: 123456 CHF gives 1.234,56 CHF | passed |
| formatMoney > de-DE puts the symbol after the number with a space, using . for thousands and , for decimals: 123456 EUR  | passed |
| formatMoney > en-US puts a currency without a symbol as its code before the number with a space: 123456 CHF gives CHF 1, | passed |
| formatMoney > en-US puts a known symbol directly before the number, with 2 decimals: 123456 USD gives $1,234.56 | passed |
| formatMoney > the fraction is always shown with exactly 2 digits, zero-padded: 5 USD gives $0.05 and 100 USD gives $1.00 | passed |
| formatMoney > the known symbols are $ for USD, € for EUR, £ for GBP and ₺ for TRY in en-US: 5 gives $0.05, 5 EUR gives € | passed |
| formatMoney > tr-TR puts a currency code before the number with a space: 123456 CHF gives CHF 1.234,56 | passed |
| formatMoney > tr-TR puts the symbol directly before the number: 123456 TRY gives ₺1.234,56 | passed |
| formatMoney > zero is formatted as 0.00 without a minus sign, including negative zero: 0 and -0 in USD en-US give $0.00 | passed |
| parseMoney > a currency code is accepted when it is any 3 upper-case letters: XYZ 5.00 in en-US gives currency XYZ | passed |
| parseMoney > a currency code that is not 3 upper-case letters throws MoneyError: usd 5.00 and US 5.00 in en-US | passed |
| parseMoney > a negative en-US amount with a symbol parses to a negative minor: -$5.00 gives minor -500 | passed |
| parseMoney > an amount with no currency throws MoneyError: 1,234.56 in en-US, 1.234,56 in de-DE, 5 in tr-TR | passed |
| parseMoney > an amount without a decimal part means whole units: $12 gives minor 1200 and 12 € in de-DE gives 1200 | passed |
| parseMoney > an amount without thousands separators is accepted: $1234.56 gives minor 123456 and 1234,56 € gives 123456 | passed |
| parseMoney > an empty or whitespace-only text throws MoneyError | passed |
| parseMoney > an unknown currency symbol throws MoneyError: ¥5.00 in en-US, ¥5,00 in tr-TR, 5,00 ¥ in de-DE | passed |
| parseMoney > correct thousands groups are accepted: $123,456.78 gives minor 12345678 and $1,234,567 gives minor 12345670 | passed |
| parseMoney > de-DE parses a currency code after the number with a space: 5,00 EUR gives minor 500 and currency EUR | passed |
| parseMoney > de-DE parses formatMoney output with a symbol after the number: 1.234,56 € gives minor 123456 and currency  | passed |
| parseMoney > de-DE rejects a currency code written before the number: EUR 5,00 throws MoneyError | passed |
| parseMoney > en-US accepts USD written as a code and returns the code: USD 5.00 gives minor 500 and currency USD | passed |
| parseMoney > en-US parses a currency code before the number with a space: CHF 1,234.56 gives currency CHF | passed |
| parseMoney > en-US parses formatMoney output with a symbol: $1,234.56 gives minor 123456 and currency USD | passed |
| parseMoney > negative amounts parse in de-DE and tr-TR, with a symbol or a code: -5,00 € gives -500, -₺5,00 gives -500,  | passed |
| parseMoney > negative zero parses to minor 0 without a minus sign: -0,00 € in de-DE gives minor 0 | passed |
| parseMoney > one decimal digit throws MoneyError: $5.0 in en-US and 5,0 € in de-DE | passed |
| parseMoney > parseMoney reverses formatMoney for every locale, with symbols and codes, for 0, 5, 99, 100, 123456789 and  | passed |
| parseMoney > surrounding whitespace is accepted: two spaces and a tab around $5.00 give minor 500 | passed |
| parseMoney > thousands groups that are not groups of three throw MoneyError: $1,23.45, $12,34 and $1,2345 in en-US | passed |
| parseMoney > three decimal digits throw MoneyError: $5.000 in en-US and 5,000 € in de-DE | passed |
| parseMoney > tr-TR parses a currency code before the number with a space: CHF 1.234,56 gives currency CHF | passed |
| parseMoney > tr-TR parses formatMoney output with a symbol before the number: ₺1.234,56 gives minor 123456 and currency  | passed |
| parseMoney > wrong separators for the locale throw MoneyError: $5,00 in en-US, 5.00 € in de-DE, 1,234.56 € in de-DE | passed |
