# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `dispatch_service.test.ts`, the acceptance suite the task owner approved before any code was written (ts89ae46d7b79d).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 24 passed, 0 failed.
- Reviewer verdict: changes_requested (OPEN OBJECTION: it was not resolved; the task owner decided to deliver).
  - `dispatch_service.ts` line 127: When an expired offer is passed on, the next driver's offer is timed from the moment someone happens to query (nowMs). It should start when the previous offer expired (offeredAt + timeoutMs). The next driver's acceptance window, and the choice of 'nearest free at the moment it is passed on', therefo Case: addDriver A(0,0), B(0,0.1); requestCall('c',0,0,1000,0) -> 'A'; the call should pass to B at 1000 and expire for B at 2000. getOffer('c',5000) returns 'B' with offered_at=5000, and acceptCall('c','B',5500) returns true. B's window ended at 2000, so getOffer should be null and the accept should be fa
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| en yakın sürücü eşleştirme > Boş sürücü yoksa requestCall hata vermeden null döner | passed |
| en yakın sürücü eşleştirme > Mesafe büyük daire (haversine) ile ölçülür: (60,0) çağrısında (60,0.6) sürücüsü (60.4,0) sü | passed |
| en yakın sürücü eşleştirme > Sürücüler farklı sırayla eklense de en yakın boş sürücü seçilir | passed |
| en yakın sürücü eşleştirme > Çağrı, koordinatlara göre en yakın boş sürücüye (A) teklif edilir; daha uzaktaki B seçilmez | passed |
| eşzamanlı çağrılar > Aynı anda gelen iki çağrı iki farklı sürücüye verilir | passed |
| eşzamanlı çağrılar > Aynı anda gelen iki çağrıya tek boş sürücü verilmez: sonuçlardan biri sürücü, diğeri null olur | passed |
| eşzamanlı çağrılar > Bir sürücüye teklif edilmiş çağrı açıkken aynı sürücü başka bir çağrıya teklif edilmez | passed |
| geç kabul > Süre dolduktan sonra gelen kabul reddedilir (false), sürücü boşta kalır ve çağrı sıradaki sürücüde (B) kalır | passed |
| geç kabul > Süre dolmadan (29999 ms) gelen kabul kabul edilir (true) | passed |
| geç kabul > Süre tam acceptTimeoutMs olduğunda gelen kabul reddedilir (false) ve çağrı sıradaki sürücüye (B) geçer | passed |
| geç kabul > Teklif edilmemiş bir sürücünün kabulü reddedilir (false) ve çağrının teklifi değişmez | passed |
| meşgul sürücü > Kabul eden sürücü meşgul olur: başka bir çağrıda tek uygun sürücü ise null döner | passed |
| meşgul sürücü > Meşgul sürücü zaman geçse de kendiliğinden boşalmaz | passed |
| meşgul sürücü > setDriverFree sonrası sürücü tekrar boş olur ve yeni çağrıya teklif edilebilir | passed |
| red > Red sonrası sıradaki sürücü, ilk sıralamadaki değil, o an boş olan en yakın sürücüdür | passed |
| red > Reddeden sürücü aynı çağrı için bir daha teklif edilmez; sıradaki sürücü de reddedince null döner | passed |
| red > Reddeden sürücü boşta kalır ve başka bir çağrıya teklif edilebilir | passed |
| red > Teklif reddedilince sıradaki boş sürücü yoksa declineCall null döner | passed |
| red > Teklif reddedilince çağrı sıradaki en yakın boş sürücüye (B) geçer | passed |
| zaman sınırı > Her çağrı kendi acceptTimeoutMs değeriyle çalışır: 1000 ms lik çağrı 2000 ms de geçer, 50000 ms lik çağrı | passed |
| zaman sınırı > Süre tam acceptTimeoutMs olduğunda (30000 ms) kabul edilmeyen teklif sıradaki sürücüye (B) geçer | passed |
| zaman sınırı > Süresi dolan sürücü aynı çağrı için atlanır; sıradaki de süresi dolunca getOffer null döner | passed |
| zaman sınırı > Süresi dolan sürücü boşta kalır ve başka bir çağrıya teklif edilebilir | passed |
| zaman sınırı > acceptTimeoutMs dolmadan (29999 ms) teklif ilk sürücüde kalır | passed |
