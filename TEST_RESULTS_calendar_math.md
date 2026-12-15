# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts813abb7a3946).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 37 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| artik yil > 1900 artik yil degildir (100 ile bolunur, 400 ile bolunmez) | passed |
| artik yil > 2000 artik yildir (400 ile bolunur) | passed |
| artik yil > 2023 artik yil degildir | passed |
| artik yil > 2024 artik yildir (4 ile bolunur) | passed |
| ayin gun sayisi > 1900 subat ayi 28 gundur | passed |
| ayin gun sayisi > 2000 subat ayi 29 gundur | passed |
| ayin gun sayisi > 2023 ocak ayi 31 gun, nisan ayi 30 gundur | passed |
| ayin gun sayisi > 2023 subat ayi 28 gundur | passed |
| ayin gun sayisi > 2024 subat ayi 29 gundur | passed |
| ayin gun sayisi > ay 0 icin daysInMonth RangeError firlatir | passed |
| ayin gun sayisi > ay 12 (aralik) kabul edilir ve 31 gun doner | passed |
| ayin gun sayisi > ay 13 icin daysInMonth RangeError firlatir | passed |
| ayin gun sayisi > tam sayi olmayan ay (1.5) icin daysInMonth RangeError firlatir | passed |
| ayin gun sayisi > yil 1 kabul edilir: subat ayi 28 gundur | passed |
| girdi dogrulama > NaN ay icin dayOfYear RangeError firlatir | passed |
| girdi dogrulama > sonsuz yil icin dayOfYear RangeError firlatir | passed |
| girdi dogrulama > tam sayi olmayan yil (2023.5) icin dayOfYear RangeError firlatir | passed |
| girdi dogrulama > tam sayi olmayan yil (2023.5) icin daysInMonth RangeError firlatir | passed |
| girdi dogrulama > yil 0 icin dayOfYear RangeError firlatir | passed |
| girdi dogrulama > yil 0 icin daysInMonth RangeError firlatir | passed |
| yilin gunu > 1 mart 2023 yilin 60. gunudur | passed |
| yilin gunu > 1 mart 2024 yilin 61. gunudur | passed |
| yilin gunu > 1 ocak 2023 yilin 1. gunudur | passed |
| yilin gunu > 1 ocak yil 1 yilin 1. gunudur | passed |
| yilin gunu > 29 subat 2023 (artik olmayan yil) icin dayOfYear RangeError firlatir | passed |
| yilin gunu > 29 subat 2024 yilin 60. gunudur | passed |
| yilin gunu > 30 nisan 2023 yilin 120. gunudur | passed |
| yilin gunu > 31 aralik 2023 yilin 365. gunudur | passed |
| yilin gunu > 31 aralik 2024 yilin 366. gunudur | passed |
| yilin gunu > 31 nisan 2023 icin dayOfYear RangeError firlatir | passed |
| yilin gunu > 31 ocak 2023 yilin 31. gunudur | passed |
| yilin gunu > ay 0 icin dayOfYear RangeError firlatir | passed |
| yilin gunu > ay 13 icin dayOfYear RangeError firlatir | passed |
| yilin gunu > gun 0 icin dayOfYear RangeError firlatir | passed |
| yilin gunu > gun 32 icin dayOfYear RangeError firlatir | passed |
| yilin gunu > tam sayi olmayan ay (1.5) icin dayOfYear RangeError firlatir | passed |
| yilin gunu > tam sayi olmayan gun (1.5) icin dayOfYear RangeError firlatir | passed |
