# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `date_calc.test.ts`, the acceptance suite the task owner approved before any code was written (tse8a03c5d7024).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 33 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| dayOfYear > dayOfYear 1 Aralık için 335 döndürür | passed |
| dayOfYear > dayOfYear 1 Ocak için 1 döndürür | passed |
| dayOfYear > dayOfYear 30 Nisan için 120 döndürür | passed |
| dayOfYear > dayOfYear 30 Şubat için RangeError fırlatır | passed |
| dayOfYear > dayOfYear 31 Aralık artık olmayan yılda 365 döndürür | passed |
| dayOfYear > dayOfYear 31 Aralık artık yılda 366 döndürür | passed |
| dayOfYear > dayOfYear 31 Nisan için RangeError fırlatır | passed |
| dayOfYear > dayOfYear artık olmayan yılda 1 Mart için 60 döndürür | passed |
| dayOfYear > dayOfYear artık olmayan yılda 29 Şubat için RangeError fırlatır | passed |
| dayOfYear > dayOfYear artık yılda 1 Mart için 61 döndürür | passed |
| dayOfYear > dayOfYear ay 0 veya 13 ise RangeError fırlatır | passed |
| dayOfYear > dayOfYear ay tam sayı değilse RangeError fırlatır | passed |
| dayOfYear > dayOfYear gün 0 veya 32 ise RangeError fırlatır | passed |
| dayOfYear > dayOfYear tam sayı olmayan yıl, ay veya gün için RangeError fırlatır | passed |
| dayOfYear > dayOfYear yıl 0 ise RangeError fırlatır | passed |
| dayOfYear > dayOfYear yıl 1 için 1 Ocak 1 döndürür | passed |
| daysInMonth > daysInMonth 1900 yılında Şubatı 28 olarak döndürür | passed |
| daysInMonth > daysInMonth 30 gün çeken ayları 30 olarak döndürür | passed |
| daysInMonth > daysInMonth 31 gün çeken ayları 31 olarak döndürür | passed |
| daysInMonth > daysInMonth artık olmayan yılda Şubatı 28 olarak döndürür | passed |
| daysInMonth > daysInMonth artık yılda Şubatı 29 olarak döndürür | passed |
| daysInMonth > daysInMonth ay 0 veya 13 ise RangeError fırlatır | passed |
| daysInMonth > daysInMonth ay tam sayı değilse RangeError fırlatır | passed |
| daysInMonth > daysInMonth tam sayı olmayan yıl veya ay için RangeError fırlatır | passed |
| daysInMonth > daysInMonth yıl 0 ise RangeError fırlatır | passed |
| isLeapYear > isLeapYear 1 yılı için false döndürür | passed |
| isLeapYear > isLeapYear 1900 yılı için false döndürür (100e bölünür, 400e bölünmez) | passed |
| isLeapYear > isLeapYear 2000 yılı için true döndürür (400e bölünür) | passed |
| isLeapYear > isLeapYear 2023 yılı için false döndürür | passed |
| isLeapYear > isLeapYear 2024 yılı için true döndürür | passed |
| isLeapYear > isLeapYear tam sayı olmayan yıl için RangeError fırlatır (NaN, Infinity, kesir, metin) | passed |
| isLeapYear > isLeapYear yıl 0 ise RangeError fırlatır | passed |
| isLeapYear > isLeapYear yıl negatifse RangeError fırlatır | passed |
