# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts3ccd1217cbc3).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 24 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| dayOfYear > 1 Ocak ve 31 Aralık 2023 için sıra numarası 1 ve 365 döner | passed |
| dayOfYear > 2024 yılında 31 Aralık 366 döner | passed |
| dayOfYear > 2024 yılının her günü için sıra numarası bir artarak 1den 366ya gider | passed |
| dayOfYear > 29 Şubat 2024 yılın 60. günüdür | passed |
| dayOfYear > artık olmayan yılda 29 Şubat RangeError fırlatır | passed |
| dayOfYear > artık yılda 1 Mart 61, artık olmayan yılda 1 Mart 60 döner | passed |
| dayOfYear > dayOfYear için ay 0 ve 13 RangeError fırlatır | passed |
| dayOfYear > gün 0 ve ayda olmayan gün (Ocak 32, Nisan 31) RangeError fırlatır | passed |
| dayOfYear > tam sayı olmayan veya yılı 0 olan giriş dayOfYear için RangeError fırlatır | passed |
| daysInMonth > 30 gün çeken aylarda 30 döner | passed |
| daysInMonth > 31 gün çeken aylarda 31 döner | passed |
| daysInMonth > ay 0 ve 13 RangeError fırlatır | passed |
| daysInMonth > tam sayı olmayan ay (1.5, NaN) RangeError fırlatır | passed |
| daysInMonth > yıl 0 ve tam sayı olmayan yıl daysInMonth için RangeError fırlatır | passed |
| daysInMonth > Şubat 1900 için 28 döner | passed |
| daysInMonth > Şubat 2023 için 28 döner | passed |
| daysInMonth > Şubat artık yılda 29 döner (2024 ve 2000) | passed |
| isLeapYear > 1900 yılı 100e bölündüğü ve 400e bölünmediği için artık yıl değildir | passed |
| isLeapYear > 2000 yılı 400e bölündüğü için artık yıldır | passed |
| isLeapYear > 2023 yılı artık yıl değildir | passed |
| isLeapYear > 2024 yılı artık yıldır | passed |
| isLeapYear > negatif yıl RangeError fırlatır | passed |
| isLeapYear > tam sayı olmayan yıl (1.5, NaN, Infinity) RangeError fırlatır | passed |
| isLeapYear > yıl 1 kabul edilir ve yıl 0 RangeError fırlatır | passed |
