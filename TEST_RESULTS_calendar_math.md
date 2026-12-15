# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts11ae5e5f58ab).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 11 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| dayOfYear > 1 Mart 2023 için 60, 1 Mart 2024 için 61 döndürür | passed |
| dayOfYear > 1 Ocak yılın 1. günüdür; 31 Aralık 2023 için 365, 2024 için 366 döndürür | passed |
| dayOfYear > artık olmayan yılda 29 Şubat ve ayda olmayan 31 Nisan için RangeError fırlatılır; 2024 de 29 Şubat 60 döndür | passed |
| dayOfYear > ay 0 ve 13 için RangeError fırlatılır | passed |
| dayOfYear > gün 0 ve ayın gün sayısını aşan değerler için RangeError fırlatılır | passed |
| daysInMonth > 31 günlük aylar için 31, 30 günlük aylar için 30 döndürür | passed |
| daysInMonth > ay 1 ve 12 kabul edilir; ay 0 ve 13 için RangeError fırlatılır | passed |
| daysInMonth > şubat 28 gündür, artık yılda 29 gündür; 1900 artık yıl değildir, 2000 artık yıldır | passed |
| isLeapYear > 4 ile bölünen yıllar artık yıldır, ancak 100 ile bölünüp 400 ile bölünmeyen yıllar artık yıl değildir | passed |
| tam sayı ve yıl kuralları > year 0 için her fonksiyon RangeError fırlatır; year 1 kabul edilir | passed |
| tam sayı ve yıl kuralları > year, month veya day tam sayı değilse (1.5, NaN, Infinity) her fonksiyon RangeError fırlatır | passed |
