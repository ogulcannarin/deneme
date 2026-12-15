# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts6d5992ce52c0).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 45 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| dayOfYear > 1 Mart 2023 için sonuç 60 döner (artık yıl değil) | passed |
| dayOfYear > 1 Mart 2024 için sonuç 61 döner | passed |
| dayOfYear > 1 Ocak için sonuç 1 döner | passed |
| dayOfYear > 1 Ocak yıl 1 için sonuç 1 döner | passed |
| dayOfYear > 28 Şubat 2023 için sonuç 59 döner | passed |
| dayOfYear > 29 Şubat 2023 için RangeError fırlatır | passed |
| dayOfYear > 29 Şubat 2024 için sonuç 60 döner (artık yıl) | passed |
| dayOfYear > 30 Şubat 2024 için RangeError fırlatır | passed |
| dayOfYear > 31 Aralık 2023 için sonuç 365 döner | passed |
| dayOfYear > 31 Aralık 2024 için sonuç 366 döner | passed |
| dayOfYear > 31 Nisan 2023 için RangeError fırlatır | passed |
| dayOfYear > ay 0 için RangeError fırlatır (dayOfYear) | passed |
| dayOfYear > ay 13 için RangeError fırlatır (dayOfYear) | passed |
| dayOfYear > ay 2.5 için RangeError fırlatır | passed |
| dayOfYear > gün 0 için RangeError fırlatır | passed |
| dayOfYear > gün 1.5 için RangeError fırlatır | passed |
| dayOfYear > gün 32 için RangeError fırlatır | passed |
| dayOfYear > gün NaN için RangeError fırlatır | passed |
| dayOfYear > yıl 0 için RangeError fırlatır (dayOfYear) | passed |
| dayOfYear > yıl 2023.5 için RangeError fırlatır (dayOfYear) | passed |
| daysInMonth > Aralık 2023 için 31 gün döner (ay 12 kabul edilir) | passed |
| daysInMonth > Nisan 2023 için 30 gün döner | passed |
| daysInMonth > Ocak 2023 için 31 gün döner | passed |
| daysInMonth > ay 0 için RangeError fırlatır | passed |
| daysInMonth > ay 13 için RangeError fırlatır | passed |
| daysInMonth > ay NaN için RangeError fırlatır | passed |
| daysInMonth > tam sayı olmayan ay 1.5 için RangeError fırlatır | passed |
| daysInMonth > tam sayı olmayan yıl 2023.5 için RangeError fırlatır | passed |
| daysInMonth > yıl -5 için RangeError fırlatır (daysInMonth) | passed |
| daysInMonth > yıl 0 için RangeError fırlatır (daysInMonth) | passed |
| daysInMonth > Şubat 1900 için 28 gün döner | passed |
| daysInMonth > Şubat 2000 için 29 gün döner | passed |
| daysInMonth > Şubat 2023 için 28 gün döner | passed |
| daysInMonth > Şubat 2024 için 29 gün döner | passed |
| isLeapYear > 1 yılı kabul edilir ve false döner | passed |
| isLeapYear > 1900 yılı 100 ile bölünür ama 400 ile bölünmez, false döner | passed |
| isLeapYear > 2000 yılı 400 ile bölünür, true döner | passed |
| isLeapYear > 2023 yılı artık yıl değildir, false döner | passed |
| isLeapYear > 2024 yılı 4 ile bölünür, artık yıl olarak true döner | passed |
| isLeapYear > 2100 yılı 100 ile bölünür ve 400 ile bölünmez, false döner | passed |
| isLeapYear > tam sayı olmayan yıl 2024.5 için RangeError fırlatır | passed |
| isLeapYear > yıl -1 için RangeError fırlatır | passed |
| isLeapYear > yıl 0 için RangeError fırlatır | passed |
| isLeapYear > yıl Infinity için RangeError fırlatır | passed |
| isLeapYear > yıl NaN için RangeError fırlatır | passed |
