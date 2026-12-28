# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `date_calc.test.ts`, the acceptance suite the task owner approved before any code was written (tse2d162242e89).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 65 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| addDays > addDays 1 Mart yıl 1 ve n=-59 için 1 Ocak yıl 1 döndürür, n=-60 için RangeError fırlatır | passed |
| addDays > addDays 1 Ocak yıl 1 ve n=-1 için RangeError fırlatır (sonuç yıl 1 öncesi) | passed |
| addDays > addDays 1900 yılında 28 Şubat + 1 gün = 1 Mart döndürür (1900 artık yıl değil) | passed |
| addDays > addDays 1999-12-31 + 1 gün = 2000-01-01 döndürür | passed |
| addDays > addDays 2 Ocak yıl 1 ve n=-1 için 1 Ocak yıl 1 döndürür (sınır geçerlidir) | passed |
| addDays > addDays 2000 yılında 28 Şubat + 1 gün = 29 Şubat döndürür (400e bölünür) | passed |
| addDays > addDays 2000-01-01 + 146097 gün (400 yıl) = 2400-01-01 döndürür | passed |
| addDays > addDays 2024-01-01 + 366 gün = 2025-01-01 döndürür (2024 artık yıl) | passed |
| addDays > addDays artık olmayan yılda 28 Şubat + 1 gün = 1 Mart döndürür | passed |
| addDays > addDays artık yılda 28 Şubat + 1 gün = 29 Şubat döndürür | passed |
| addDays > addDays ay sınırını geçer: 2023-01-31 + 1 gün = 2023-02-01 | passed |
| addDays > addDays geçersiz tarihte RangeError fırlatır (yıl 0, ay 13, gün 0, 31 Nisan, 29 Şubat 2023) | passed |
| addDays > addDays geçersiz tarihte n=0 olsa bile RangeError fırlatır | passed |
| addDays > addDays n negatifse geri gider: 2024-03-01 - 1 gün = 2024-02-29 | passed |
| addDays > addDays n tam sayı değilse RangeError fırlatır (kesir, NaN, Infinity, metin) | passed |
| addDays > addDays n=-31 ile 2023-03-01 - 31 gün = 2023-01-29 döndürür | passed |
| addDays > addDays n=0 iken aynı tarihi {year, month, day} nesnesi olarak döndürür | passed |
| addDays > addDays n=1 ile bir gün sonrasını döndürür (2023-01-10 -> 2023-01-11) | passed |
| addDays > addDays negatif n yıl sınırını geçer: 2024-01-01 - 1 gün = 2023-12-31 | passed |
| addDays > addDays yıl 1, 1 Ocak ve n=0 için 1 Ocak yıl 1 döndürür (sınır geçerlidir) | passed |
| addDays > addDays yıl sınırını geçer: 2023-12-31 + 1 gün = 2024-01-01 | passed |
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
| daysBetween > daysBetween 1900-02-28 ile 1900-03-01 arasını 1 gün olarak döndürür (1900 artık yıl değil) | passed |
| daysBetween > daysBetween 2000-01-01 ile 2400-01-01 arasını 146097 gün olarak döndürür | passed |
| daysBetween > daysBetween 2023-02-28 ile 2023-03-01 arasını 1 gün olarak döndürür (artık olmayan yıl) | passed |
| daysBetween > daysBetween 2023-12-31 ile 2024-01-01 arasını 1 gün olarak döndürür (yıl sınırı) | passed |
| daysBetween > daysBetween 2024-01-01 ile 2025-01-01 arasını 366 gün olarak döndürür (2024 artık yıl) | passed |
| daysBetween > daysBetween 2024-01-15 ile 2024-01-20 arasını 5 gün olarak döndürür | passed |
| daysBetween > daysBetween 2024-02-28 ile 2024-03-01 arasını 2 gün olarak döndürür (artık yıl) | passed |
| daysBetween > daysBetween aynı iki tarih için 0 döndürür | passed |
| daysBetween > daysBetween ikinci tarih önce ise negatif döndürür: 2024-03-01 ile 2024-02-28 için -2 | passed |
| daysBetween > daysBetween sonucu addDays ile tutarlıdır: başlangıca n gün eklenince aradaki fark n olur | passed |
| daysBetween > daysBetween sonuç işaretli olur: ikinci tarih birinciden 1 gün önceyse -1 döndürür | passed |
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
