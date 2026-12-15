# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts22bb795e59b4).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 26 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| dayOfYear > dayOfYear 1 Aralık 2023 için 335 döndürür | passed |
| dayOfYear > dayOfYear 1 Mart için artık yılda 61, ortak yılda 60 döndürür | passed |
| dayOfYear > dayOfYear 1 Ocak için 1 döndürür | passed |
| dayOfYear > dayOfYear 31 Aralık için ortak yılda 365, artık yılda 366 döndürür | passed |
| dayOfYear > dayOfYear NaN gün için RangeError fırlatır | passed |
| dayOfYear > dayOfYear ayda olmayan 29 Şubat 2023 ve 31 Nisan 2023 için RangeError fırlatır | passed |
| dayOfYear > dayOfYear geçersiz ay 0 ve 13 için RangeError fırlatır | passed |
| dayOfYear > dayOfYear gün 0 için RangeError fırlatır | passed |
| dayOfYear > dayOfYear tam sayı olmayan year, month veya day için RangeError fırlatır | passed |
| dayOfYear > dayOfYear year 0 için RangeError fırlatır | passed |
| daysInMonth > daysInMonth 30 günlük Nisan ayını 30 olarak döndürür | passed |
| daysInMonth > daysInMonth artık olmayan yılda şubatı 28 gün olarak döndürür | passed |
| daysInMonth > daysInMonth artık yılda şubatı 29 gün olarak döndürür | passed |
| daysInMonth > daysInMonth ay 1 ve ay 12 sınır değerlerini kabul eder ve 31 döndürür | passed |
| daysInMonth > daysInMonth month 0 ve month 13 için RangeError fırlatır | passed |
| daysInMonth > daysInMonth tam sayı olmayan month 1.5 için RangeError fırlatır | passed |
| daysInMonth > daysInMonth year 0 için RangeError fırlatır | passed |
| daysInMonth > daysInMonth year 1 kabul edilir ve 1 Şubat ayı için 28 döndürür | passed |
| isLeapYear > isLeapYear 100 ile bölünüp 400 ile bölünmeyen 1900 yılı için false döndürür | passed |
| isLeapYear > isLeapYear 4 ile bölünen 2024 yılı için true döndürür | passed |
| isLeapYear > isLeapYear 4 ile bölünmeyen 2023 yılı için false döndürür | passed |
| isLeapYear > isLeapYear 400 ile bölünen 2000 yılı için true döndürür | passed |
| isLeapYear > isLeapYear NaN ve Infinity için RangeError fırlatır | passed |
| isLeapYear > isLeapYear en küçük geçerli yıl 1 için false döndürür | passed |
| isLeapYear > isLeapYear tam sayı olmayan 1.5 için RangeError fırlatır | passed |
| isLeapYear > isLeapYear year 0 için RangeError fırlatır | passed |
