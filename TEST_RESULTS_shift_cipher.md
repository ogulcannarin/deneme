# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `shift_cipher_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsa440be633dd5).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 44 passed, 0 failed.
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
| TestShift > Shift standart ornek Hello World k=3 icin Khoor Zruog verir | passed |
| TestShift > Shift xyz k=3 alfabe sonundan basa sarar: abc | passed |
| TestShiftDigits > Shift 0 k=-1 icin 9 verir: negatif k rakamlari dongusel geri kaydirir | passed |
| TestShiftDigits > Shift 0123456789 k=3 icin 3456789012 verir | passed |
| TestShiftDigits > Shift 9 k=1 icin 0 verir: 9 dan sonra rakam 0 a sarar | passed |
| TestShiftDigits > Shift Ingilizce olmayan harfleri degistirmez: cgs o icin ayni metin ve rakam kayar: é1 k=1 icin é2 | passed |
| TestShiftDigits > Shift a9 k=2 icin c1 verir: rakamlar 0-9 arasinda dongusel kayar | passed |
| TestShiftDigits > Shift bosluk ve noktalama karakterlerini degistirir ama rakamlari kaydirir: 1 2, !? k=5 icin 6 7, !? | passed |
| TestShiftDigits > Shift k=-11 rakamlari 9 kaydirir: 0 icin 9 | passed |
| TestShiftDigits > Shift k=10 rakamlari degistirmez: 0123456789 metni k=10 ve k=-10 icin ayni kalir | passed |
| TestShiftDigits > Shift k=11 rakamlari 1 kaydirir: 0123456789 icin 1234567890 | passed |
| TestShiftDigits > Shift k=26 harfleri degistirmez ama rakamlari 6 kaydirir: a9 icin a5 | passed |
| TestShiftDigits > Shift rakam ve harfleri birlikte kaydirir, bosluk ve noktalama degismez: a9 ! Z0 k=1 icin b0 ! A1 | passed |
| TestShiftUnshiftDigitsRoundTrip > Unshift Shift sonucunu rakamlar icin de her k ve metin icin orijinal metne geri dondur | passed |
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
| TestUnshift > Unshift standart ornek Khoor Zruog k=3 icin Hello World verir | passed |
| TestUnshiftDigits > Unshift 0 k=1 icin 9 verir | passed |
| TestUnshiftDigits > Unshift 0123456789 k=-11 icin 1234567890 verir | passed |
| TestUnshiftDigits > Unshift 3456789012 k=3 icin 0123456789 verir | passed |
| TestUnshiftDigits > Unshift bosluk ve noktalama karakterlerini degistirir ama rakamlari geri kaydirir: 6 7, !? k=5 icin  | passed |
| TestUnshiftDigits > Unshift c1 k=2 icin a9 verir | passed |
| TestUnshiftDigits > Unshift k=10 rakamlari degistirmez: 0123456789 metni icin ayni kalir | passed |
