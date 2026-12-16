# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `shift_cipher_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts8fa9e403108a).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 28 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestShift > Shift Ingilizce olmayan harfleri degistirmez: cgs o icin ayni metin | passed |
| TestShift > Shift abc k=1 harflari ileri kaydirir: bcd | passed |
| TestShift > Shift bos metin icin bos metin dondurur | passed |
| TestShift > Shift buyuk harfleri ayni kurala gore kaydirir ve buyuk harf kalir: ABC | passed |
| TestShift > Shift buyuk ve kucuk harf durumunu korur: AbZz k=1 icin BcAa | passed |
| TestShift > Shift k=-26 metni degistirmez | passed |
| TestShift > Shift k=-27 buyuk harfleri -27 e denk kaydirir: ABC icin ZAB | passed |
| TestShift > Shift k=0 metni degistirmez | passed |
| TestShift > Shift k=26 metni degistirmez | passed |
| TestShift > Shift k=27 k=1 ile ayni sonucu verir: bcd | passed |
| TestShift > Shift k=52 metni degistirmez | passed |
| TestShift > Shift negatif k kabul eder: abc k=-1 icin zab | passed |
| TestShift > Shift rakam bosluk ve noktalama karakterlerini degistirmez | passed |
| TestShift > Shift standart ornek Hello World k=3 icin Khoor Zruog verir | passed |
| TestShift > Shift xyz k=3 alfabe sonundan basa sarar: abc | passed |
| TestShiftUnshiftRoundTrip > Unshift Shift sonucunu her metin ve k icin orijinal metne geri dondurur | passed |
| TestUnshift > Unshift Ingilizce olmayan harfleri degistirmez | passed |
| TestUnshift > Unshift abc k=1 alfabe basindan sona sarar: zab | passed |
| TestUnshift > Unshift bcd k=1 harflarini geri kaydirir: abc | passed |
| TestUnshift > Unshift bos metin icin bos metin dondurur | passed |
| TestUnshift > Unshift buyuk ve kucuk harf durumunu korur: BcAa k=1 icin AbZz | passed |
| TestUnshift > Unshift k=-27 buyuk harfleri -27 ile geri kaydirir: ZAB icin ABC | passed |
| TestUnshift > Unshift k=0 metni degistirmez | passed |
| TestUnshift > Unshift k=26 metni degistirmez | passed |
| TestUnshift > Unshift k=27 k=1 ile ayni sonucu verir: abc icin zab | passed |
| TestUnshift > Unshift negatif k kabul eder: zab k=-1 icin abc | passed |
| TestUnshift > Unshift rakam bosluk ve noktalama karakterlerini degistirmez | passed |
| TestUnshift > Unshift standart ornek Khoor Zruog k=3 icin Hello World verir | passed |
