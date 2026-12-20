# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `triage_line.test.ts`, the acceptance suite the task owner approved before any code was written (ts461d613a48d1).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 27 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| alma ve bitirme > close, bitirilmemiş alınmış hastaları sıraya geri döndürür; geri dönen hasta returned true olur | passed |
| alma ve bitirme > close, bitirilmiş (done) hastaları sıraya geri döndürmez | passed |
| alma ve bitirme > done hastayı sıradan kalıcı olarak düşürür | passed |
| alma ve bitirme > done çağrıldıktan sonra aynı Taken üzerinde putBack Error fırlatır | passed |
| alma ve bitirme > next ile alınan hasta bitirilene ya da geri konana kadar başka alıcıya verilmez | passed |
| alma ve bitirme > next ile ilk kez alınan hastanın returned değeri false | passed |
| alma ve bitirme > next, aynı aciliyetteki hastaları geliş sırasıyla verir | passed |
| alma ve bitirme > next, en acil bekleyen hastayı önce verir | passed |
| alma ve bitirme > putBack hastayı eski yerine koyar; aynı aciliyetteki hastalardan önce tekrar verilir ve returned true  | passed |
| alma ve bitirme > putBack çağrıldıktan sonra aynı Taken üzerinde yeniden putBack Error fırlatır | passed |
| alma ve bitirme > putBack, aradaki başkaları alınmış olsa bile hastayı aynı aciliyetteki sonradan gelenlerden önce geri  | passed |
| alma ve bitirme > sıra boşken next null döndürür | passed |
| bekleyenler ve bozuk mesajlar > JSON olmayan mesaj içeriği değişmeden triage.<clinic>.broken kuyruğuna taşınır ve next g | passed |
| bekleyenler ve bozuk mesajlar > aynı kliniği kullanan iki TriageLine aynı sırayı görür | passed |
| bekleyenler ve bozuk mesajlar > id ya da urgency kurallarını bozan mesajlar içerikleri değişmeden broken kuyruğuna taşın | passed |
| bekleyenler ve bozuk mesajlar > waiting, alınmamış bekleyen geçerli hasta sayısını döndürür | passed |
| bekleyenler ve bozuk mesajlar > waiting, geçersiz (kuyrukta duran yabancı) mesajları saymaz | passed |
| bekleyenler ve bozuk mesajlar > yalnızca geçersiz mesaj kalan sırada next null döndürür ve mesaj broken kuyruğuna taşını | passed |
| kayıt > boş id ile kayıt RangeError fırlatır ve sıraya eklenmez | passed |
| kayıt > register kalıcı mesaj yayınlar; içerik {"id","urgency","note"} JSON nesnesi ve mesaj önceliği urgency değeridir | passed |
| kayıt > register, mesaj broker tarafından onaylandıktan sonra tamamlanır: dönüşten hemen sonra kuyruk derinliği artmış o | passed |
| kayıt > urgency 0 ya da 6 olan kayıt RangeError fırlatır ve sıraya eklenmez | passed |
| kayıt > urgency 1 ve 5 sınır değerleri kabul edilir | passed |
| kayıt > urgency tam sayı olmayan (2.5 ya da NaN) kayıt RangeError fırlatır ve sıraya eklenmez | passed |
| kuyruk kurulumu > farklı kliniklerin sıraları birbirinden bağımsızdır | passed |
| kuyruk kurulumu > init, triage.<clinic> kuyruğunu kalıcı ve tek argümanı x-max-priority: 5 ile kurar; farklı bir tanım r | passed |
| kuyruk kurulumu > init, triage.<clinic>.broken kuyruğunu argümansız kalıcı olarak kurar | passed |
