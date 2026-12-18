# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `breaker_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tse161a052b8cf).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 24 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestClosed > Closed durumunda Allow zaman ne olursa olsun true döner | passed |
| TestClosed > Closed durumunda açılma anı eşiğe ulaşan hatanın now değeridir | passed |
| TestClosed > başarılı rapor art arda hata sayacını sıfırlar | passed |
| TestClosed > eşik sayısı kadar art arda hata kesiciyi Open yapar | passed |
| TestClosed > eşikten az art arda hata kesiciyi Closed bırakır | passed |
| TestClosed > failureThreshold 1 iken tek hata kesiciyi Open yapar | passed |
| TestConfig > sıfır veya negatif bir değer New için ErrConfig hatası verir | passed |
| TestConfig > üç değer de 1 olduğunda New hata vermez | passed |
| TestHalfOpen > Closed'a dönen kesicide hata sayacı sıfırlanır | passed |
| TestHalfOpen > HalfOpen'da başarısız deneme kesiciyi o anda yeniden Open yapar | passed |
| TestHalfOpen > HalfOpen'da bildirilmemiş izinler halfOpenMax'a göre sayılır ve bir rapor izni azaltır | passed |
| TestHalfOpen > HalfOpen'da halfOpenMax başarılı rapor kesiciyi Closed yapar | passed |
| TestHalfOpen > halfOpenMax 1 iken tek başarılı rapor kesiciyi Closed yapar | passed |
| TestHalfOpen > süresi dolmuş Open üzerine gelen başarılı Report önce HalfOpen'a geçirir ve raporu sayar | passed |
| TestHalfOpen > süresi dolmuş Open üzerine gelen başarısız Report kesiciyi yeniden Open yapar | passed |
| TestHalfOpen > örnek senaryo: New(3, 2, 1000) ile Allow sonuçları false, true, true, false sırasıyla | passed |
| TestOpen > Open durumunda Report çağrıları yok sayılır | passed |
| TestOpen > Open durumunda openFor milisaniye geçmeden Allow false döner | passed |
| TestOpen > Open durumunda openFor milisaniye tam geçince Allow true döner | passed |
| TestOpen > State süresi dolmuş Open kesici için HalfOpen, dolmamışken Open döner | passed |
| TestState > State.String Closed, Open ve HalfOpen için closed, open, half-open döndürür | passed |
| TestState > yeni kesici Closed durumunda başlar | passed |
| TestStats > Stats açılma sayısını (HalfOpen'dan yeniden açılmalar dahil) ve Allow'un false sayısını döndürür | passed |
| TestStats > başlangıçta Stats (0, 0) döner | passed |
