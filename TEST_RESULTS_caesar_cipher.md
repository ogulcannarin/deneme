# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts6e4ebd22174b).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 21 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestShift > Shift -27 icin abc metnini zab yapar | passed |
| TestShift > Shift 26 dan buyuk k icin k mod 26 kadar kaydirir: abc, 27 icin bcd | passed |
| TestShift > Shift Ingilizce olmayan karakterleri degistirmeden birakir: aé, 1 icin bé | passed |
| TestShift > Shift a harfini k=25 ile z harfine kaydirir | passed |
| TestShift > Shift alfabe sonunu sarar: xyz, 3 icin abc | passed |
| TestShift > Shift bos metin icin bos metin dondurur | passed |
| TestShift > Shift buyuk harf kasasini korur: ABC, 1 icin BCD | passed |
| TestShift > Shift buyuk harfleri sarar ve kucuk harfleri korur: Hello, World! icin 3 ile Khoor, Zruog! | passed |
| TestShift > Shift her kucuk Ingilizce harfi k kadar ileri kaydirir: abc, 1 icin bcd | passed |
| TestShift > Shift k=0 metni degistirmez | passed |
| TestShift > Shift k=26 ve k=-26 metni degistirmez | passed |
| TestShift > Shift negatif k ile geri kaydirir: abc, -1 icin zab | passed |
| TestShift > Shift rakam, nokta, bosluk ve sembolleri degistirmeden birakir | passed |
| TestShift > Shift z harfini k=1 ile a harfine kaydirir | passed |
| TestShiftUnshiftRoundTrip > Her metin ve her k icin Unshift(Shift(t, k), k) metin t ye esittir (k -60 ile 60 arasi) | passed |
| TestShiftUnshiftRoundTrip > Shift sonrasi Unshift Hello, World! metnini ozgun haline dondurur | passed |
| TestUnshift > Unshift Ingilizce olmayan karakterleri degistirmeden birakir: 1 é! icin k=4 | passed |
| TestUnshift > Unshift a harfini z harfine sararak geri kaydirir: abc, 1 icin zab | passed |
| TestUnshift > Unshift buyuk ve kucuk harf kasasini korur: Khoor, Zruog! icin 3 ile Hello, World! | passed |
| TestUnshift > Unshift her harfi k kadar geri kaydirir: bcd, 1 icin abc | passed |
| TestUnshift > Unshift negatif ve 26 dan buyuk k icin de calisir: Unshift(abc, -1) = bcd | passed |
