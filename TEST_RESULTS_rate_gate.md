# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `rate_gate_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts3548a632c573).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 28 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestRateGate > Block bitiş anında (now == until) Take kabul eder | passed |
| TestRateGate > Block görülmemiş anahtarda saklanır ve ilk Take'te uygulanır | passed |
| TestRateGate > Block süresince Take reddeder, RetryAfter engelin bitişine göre hesaplanır ve Left jetonu verir | passed |
| TestRateGate > Block süresinde jetonlar dolmaya devam eder | passed |
| TestRateGate > ErrCost kontrolü anahtarın SetCapacity ile değişen kapasitesine göre yapılır | passed |
| TestRateGate > Left anahtarı görülmüş yapmaz | passed |
| TestRateGate > Left blok sırasında kovadaki jetonu değiştirmeden döner | passed |
| TestRateGate > Left görülmemiş anahtar için varsayılan kapasiteyi döner | passed |
| TestRateGate > RetryAfter tam kabul anını verir: t=1999 reddedilir, t=2000 kabul edilir | passed |
| TestRateGate > SetCapacity capacity 1'den küçükse ErrConfig döner, 1 kabul edilir | passed |
| TestRateGate > SetCapacity ile görülen yeni anahtar yeni kapasiteyle dolu başlar | passed |
| TestRateGate > SetCapacity jetonu yeni kapasiteye eşitse kırpmaz | passed |
| TestRateGate > SetCapacity kapasiteyi büyütür ama jeton eklemez, sonra yenileme normal devam eder | passed |
| TestRateGate > SetCapacity mevcut jetonu yeni kapasiteye kırpar | passed |
| TestRateGate > SetCapacity yalnız o anahtarın kapasitesini değiştirir | passed |
| TestRateGate > capacity, refill ve every değerleri 1 olduğunda NewGate hata vermez | passed |
| TestRateGate > capacity, refill veya every 1'den küçükse NewGate ErrConfig döner | passed |
| TestRateGate > cost 0 ya da negatifse ErrCost döner, hiçbir şey değişmez ve görülmemiş anahtar görülmüş olmaz | passed |
| TestRateGate > cost anahtarın kapasitesinden büyükse ErrCost döner, cost kapasiteye eşitse kabul edilir | passed |
| TestRateGate > geçersiz cost engelli anahtarda da önce ErrCost döner | passed |
| TestRateGate > her anahtarın kendi kovası ve kendi yenileme zamanı vardır | passed |
| TestRateGate > ilk görülen anahtar kapasitesi kadar dolu başlar | passed |
| TestRateGate > izin verilen istek cost kadar jeton düşürür, Allowed true ve RetryAfter 0 döner | passed |
| TestRateGate > jeton harcamak yenileme anlarını kaydırmaz, Left yenilemeyi t0+every anında uygular | passed |
| TestRateGate > kova kapasiteyi aşmaz ve yenileme yalnız tam jeton ekler | passed |
| TestRateGate > yeni Block önceki Block'un yerine geçer | passed |
| TestRateGate > yetersiz jetonda hiçbir jeton düşmez, Allowed false ve Left kovadaki jetonu gösterir | passed |
| TestRateGate > örnek senaryoda Take(a, 3, 300) reddedilir, RetryAfter 1700 ve Left 0 döner | passed |
