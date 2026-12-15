# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (tsf66d7f32cacd).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 28 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| dayOfYear > dayOfYear 1 Ocak için 1 döndürür | passed |
| dayOfYear > dayOfYear 2023 yılında 28 Şubat için 59 döndürür | passed |
| dayOfYear > dayOfYear 2023 yılında 29 Şubat için RangeError fırlatır | passed |
| dayOfYear > dayOfYear 2023 yılında 31 Aralık için 365, 2024 yılında 31 Aralık için 366 döndürür | passed |
| dayOfYear > dayOfYear 2023 yılında 31 Nisan için RangeError fırlatır | passed |
| dayOfYear > dayOfYear 2024 yılında 1 Mart için 61, 2023 yılında 1 Mart için 60 döndürür | passed |
| dayOfYear > dayOfYear 2024 yılında 29 Şubat için 60 döndürür | passed |
| dayOfYear > dayOfYear 2024 yılında 30 Şubat için RangeError fırlatır | passed |
| dayOfYear > dayOfYear ay 0 olduğunda RangeError fırlatır | passed |
| dayOfYear > dayOfYear ay 13 olduğunda RangeError fırlatır | passed |
| dayOfYear > dayOfYear gün 0 olduğunda RangeError fırlatır | passed |
| dayOfYear > dayOfYear tam sayı olmayan ay 1.5 için RangeError fırlatır | passed |
| dayOfYear > dayOfYear tam sayı olmayan gün 1.5 için RangeError fırlatır | passed |
| dayOfYear > dayOfYear tam sayı olmayan yıl 2023.5 için RangeError fırlatır | passed |
| dayOfYear > dayOfYear yıl 0 olduğunda RangeError fırlatır | passed |
| dayOfYear > dayOfYear yıl 1 ve 1 Ocak için 1 döndürür | passed |
| dayOfYear > dayOfYear yıl NaN olduğunda RangeError fırlatır | passed |
| daysInMonth > 1900 yılında daysInMonth Şubat için 28 döndürür | passed |
| daysInMonth > 2023 yılında 1 ile 12 arasındaki her ayın gün sayısı daysInMonth ile 31, 28, 31, 30, 31, 30, 31, 31, 30, 3 | passed |
| daysInMonth > 2024 yılında daysInMonth Şubat için 29 döndürür | passed |
| daysInMonth > daysInMonth ay 0 olduğunda RangeError fırlatır | passed |
| daysInMonth > daysInMonth ay 1 ve 12 sınır değerlerini kabul eder | passed |
| daysInMonth > daysInMonth ay 13 olduğunda RangeError fırlatır | passed |
| isLeapYear > 1900 yılı 100 ile bölünür ama 400 ile bölünmediği için isLeapYear false döndürür | passed |
| isLeapYear > 2000 yılı 400 ile bölündüğü için isLeapYear true döndürür | passed |
| isLeapYear > 2023 yılı artık yıl değildir ve isLeapYear false döndürür | passed |
| isLeapYear > 2024 yılı artık yıldır ve isLeapYear true döndürür | passed |
| isLeapYear > 2100 yılı için isLeapYear false döndürür | passed |
