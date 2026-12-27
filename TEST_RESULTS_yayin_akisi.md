# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `yayin_akisi_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsb72207f6a23c).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 13 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestSchedule > Aynı başlangıç dakikasındaki program eklenince ErrOverlap döner | passed |
| TestSchedule > Başka programın içinde kalan program eklenince ErrOverlap döner | passed |
| TestSchedule > Bitişik programlar (biri diğerinin başladığı dakikada biter) çakışmaz sayılır ve ikisi de eklenir | passed |
| TestSchedule > Canlı program uzarsa sonrasındaki sabit olmayan programlar uzama kadar ileri kayar ve süreleri korunur | passed |
| TestSchedule > Canlı program önce uzarsa sonraki sabit saatli program başlangıcını korur | passed |
| TestSchedule > Canlı programın uzaması doğrudan sabit saatli programla çakışırsa Overrun ErrOverlap döner ve liste değiş | passed |
| TestSchedule > Fixed true olan program Fixed olarak saklanır, false olan Fixed false kalır | passed |
| TestSchedule > Kayan program sabit programa tam bitişecek şekilde kayarsa kabul edilir | passed |
| TestSchedule > Kayma sabit saatli programa çarparsa Overrun ErrOverlap döner ve program listesi değişmez | passed |
| TestSchedule > Programs tüm programları başlangıç zamanına göre artan sırada döndürür | passed |
| TestSchedule > Sonrasında program olmayan canlı program uzayınca yalnızca kendi süresi artar | passed |
| TestSchedule > Zaman aralığı kesişen program eklenince ErrOverlap döner ve program listesi değişmez | passed |
| TestSchedule > Zero value Schedule boş ve kullanılabilir; ilk Add çalışır ve programı saklar | passed |
