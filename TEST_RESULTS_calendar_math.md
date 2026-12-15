# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts8c87b281f996).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 27 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| dayOfYear > dayOfYear: 1 Mart 2024 icin 61, 1 Mart 2023 icin 60 doner | passed |
| dayOfYear > dayOfYear: 1 Ocak icin 1 doner | passed |
| dayOfYear > dayOfYear: 29 Subat 2023 icin RangeError firlatir | passed |
| dayOfYear > dayOfYear: 29 Subat 2024 icin 60 doner | passed |
| dayOfYear > dayOfYear: 30 Subat icin RangeError firlatir | passed |
| dayOfYear > dayOfYear: 31 Aralik 2023 icin 365 doner | passed |
| dayOfYear > dayOfYear: 31 Aralik 2024 icin 366 doner | passed |
| dayOfYear > dayOfYear: 31 Nisan icin RangeError firlatir | passed |
| dayOfYear > dayOfYear: ay 0 ve ay 13 icin RangeError firlatir | passed |
| dayOfYear > dayOfYear: ay, gun veya yil tam sayi degilse RangeError firlatir | passed |
| dayOfYear > dayOfYear: gun 0 icin RangeError firlatir | passed |
| dayOfYear > dayOfYear: yil 0 icin RangeError firlatir | passed |
| daysInMonth > daysInMonth: 2023 Subat 28 gun doner | passed |
| daysInMonth > daysInMonth: 2024 Subat 29 gun doner | passed |
| daysInMonth > daysInMonth: Nisan 2024 icin 30, Ocak 2024 icin 31 doner | passed |
| daysInMonth > daysInMonth: ay 0 icin RangeError firlatir | passed |
| daysInMonth > daysInMonth: ay 1 ve 12 sinir degerleri kabul edilir ve 31 doner | passed |
| daysInMonth > daysInMonth: ay 13 icin RangeError firlatir | passed |
| daysInMonth > daysInMonth: ay tam sayi degilse RangeError firlatir | passed |
| daysInMonth > daysInMonth: yil 0 icin RangeError firlatir | passed |
| daysInMonth > daysInMonth: yil tam sayi degilse RangeError firlatir | passed |
| isLeapYear > isLeapYear: 1900 yuzyil yilidir ve 400 ile bolunmedigi icin false doner | passed |
| isLeapYear > isLeapYear: 2000 hem 100 hem 400 ile bolundugu icin true doner | passed |
| isLeapYear > isLeapYear: 2023 artik yil degildir ve false doner | passed |
| isLeapYear > isLeapYear: 2024 artik yildir ve true doner | passed |
| isLeapYear > isLeapYear: yil 0 ise RangeError firlatir | passed |
| isLeapYear > isLeapYear: yil tam sayi degilse RangeError firlatir | passed |
