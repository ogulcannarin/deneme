# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (tsd6135bf37049).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 18 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| dayOfYear > dayOfYear: 1 Ocak 2023 için 1, 31 Ocak 2023 için 31, 1 Şubat 2023 için 32 döner | passed |
| dayOfYear > dayOfYear: 29 Şubat 2024 için 60, 30 Nisan 2023 için 120 döner | passed |
| dayOfYear > dayOfYear: 30 Şubat 2024, 29 Şubat 2023 ve 31 Nisan 2023 için RangeError fırlatır | passed |
| dayOfYear > dayOfYear: 31 Aralık 2023 için 365, 31 Aralık 2024 için 366, 1 Mart 2024 için 61 döner | passed |
| dayOfYear > dayOfYear: Ocak ayında gün 0 ve 32 için RangeError fırlatır | passed |
| dayOfYear > dayOfYear: ay 0 ve 13 için RangeError fırlatır | passed |
| dayOfYear > dayOfYear: yıl 0 için RangeError fırlatır | passed |
| dayOfYear > dayOfYear: yıl 1 iken 1 Ocak için 1, 31 Aralık için 365 döner | passed |
| dayOfYear > dayOfYear: yıl, ay veya gün tam sayı değilse ya da NaN ise RangeError fırlatır | passed |
| daysInMonth > daysInMonth: Nisan, Haziran, Eylül ve Kasım 2023 için 30 döner | passed |
| daysInMonth > daysInMonth: Ocak, Mart, Mayıs, Temmuz, Ağustos, Ekim ve Aralık 2023 için 31 döner | passed |
| daysInMonth > daysInMonth: ay 0 ve 13 için RangeError fırlatır | passed |
| daysInMonth > daysInMonth: Şubat 2024 ve 2000 için 29, Şubat 2023 ve 1900 için 28 döner | passed |
| isLeapYear > isLeapYear: 1900 yılı 100 e bölünüp 400 e bölünmediği için false döner | passed |
| isLeapYear > isLeapYear: 2000 yılı 400 e bölünür ve true döner | passed |
| isLeapYear > isLeapYear: 2023 yılı artık yıl değildir ve false döner | passed |
| isLeapYear > isLeapYear: 2024 yılı artık yıldır ve true döner | passed |
| isLeapYear > isLeapYear: 4 yılı true, 1 yılı false döner | passed |
