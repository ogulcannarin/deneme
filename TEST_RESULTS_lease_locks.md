# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `lease_locks.test.ts`, the acceptance suite the task owner approved before any code was written (ts31b08c336a37).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 35 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| acquire > alış now argümanına göre değerlendirilir: büyük now değerinde de expiresAt = now + ttl | passed |
| acquire > aynı ad için eşzamanlı alışların tam biri başarılı olur | passed |
| acquire > boş bir kilit ilk jetonla ve expiresAt = now + ttl ile verilir | passed |
| acquire > bırakılmış kilit yeni sahibe verilir ve jeton bir artar | passed |
| acquire > geçerli bir kilit aynı sahibe de null döner | passed |
| acquire > geçerli bir kilit başka sahibe null döner | passed |
| acquire > her başarılı alış bir önceki jetonun 1 fazlasını alır | passed |
| acquire > now expiresAt - 1 iken kilit alınamaz | passed |
| acquire > now tam expiresAt iken süresi dolmuş kilit yeni sahibe verilir | passed |
| acquire > ttl 0, negatif ya da tam sayı olmayan değer RangeError fırlatır | passed |
| acquire > ttl tam 1 kabul edilir ve expiresAt = now + 1 olur | passed |
| holder > bırakılmış kilit için holder null döner | passed |
| holder > geçerli kilidin sahibini, jetonunu ve expiresAt değerini döndürür | passed |
| holder > hiç alınmamış bir ad için holder null döner | passed |
| holder > now tam expiresAt iken holder null döner | passed |
| init > init birden fazla kez çağrılabilir ve sonraki alış normal çalışır | passed |
| release > aynı kilit ikinci kez bırakılırsa false döner | passed |
| release > bırakılan kilit başka sahibe hemen verilir | passed |
| release > güncel jetonla release true döner ve kilit hemen boşalır | passed |
| release > güncel olmayan jetonla release false döner ve kilit değişmez | passed |
| release > süresi dolmuş ama bırakılmamış kilit güncel jetonla release edilebilir ve true döner | passed |
| renew > bırakılmış kilit renew ile yenilenmez | passed |
| renew > geçerli jetonla ve süre dolmadan renew now + ttl döndürür ve holder bunu yansıtır | passed |
| renew > güncel olmayan jetonla renew null döner | passed |
| renew > kilit devredildikten sonra eski jetonla renew null döner | passed |
| renew > now expiresAt - 1 iken renew başarılı olur | passed |
| renew > now tam expiresAt iken renew null döner | passed |
| renew > renew ttl 0 ya da tam sayı olmayan değer için RangeError fırlatır | passed |
| write ve read > bırakılmış kilidin en son jetonuyla write true döner | passed |
| write ve read > eski jetonla write false döner ve değer değişmez | passed |
| write ve read > güncel jetonla write true döner ve read yazılan değeri verir | passed |
| write ve read > hiç verilmemiş bir jetonla write false döner ve değer değişmez | passed |
| write ve read > hiç yazılmamış ad için ve yalnız alınmış kilitte read null döner | passed |
| write ve read > kilit süresi dolduktan sonra en son jetonla write true döner | passed |
| write ve read > son yazılan değer önceki değerin yerini alır | passed |
