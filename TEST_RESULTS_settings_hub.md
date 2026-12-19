# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `settings_hub.test.ts`, the acceptance suite the task owner approved before any code was written (ts83ac15c2cd49).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 29 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL, DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| close > close, kapanan kopyanın dinleme kuyruğunu bırakmaz: kapandıktan sonra gelen duyuru hiçbir kuyruğa ulaşmaz | passed |
| convergence > iki kopya aynı anahtarı aynı anda değiştirince iki farklı sürüm oluşur | passed |
| convergence > sync sonrası bütün kopyalar veritabanındaki son değerde birleşir | passed |
| get and all > all, tüm güncel ayarları anahtar-değer kaydı olarak döner | passed |
| get and all > get, sync çağrılmadan başka kopyanın değişikliğini görmez | passed |
| get and all > get, tanımsız anahtar için undefined döner | passed |
| init > Farklı uygulamaların ayarları, sürümleri ve duyuruları birbirinden bağımsızdır | passed |
| init > init bittikten hemen sonra yapılan değişiklik sync ile alınır | passed |
| init > init, ayarı kaldırılmış (unset) anahtarları belleğe almaz | passed |
| init > init, tablolar zaten varken de çalışır | passed |
| init > init, tabloları kurar ve başka kopyanın kaydettiği bütün ayarları belleğe alır | passed |
| set > set çağrıldığı anda, promise beklenmeden, kendi bellek değerini günceller; get hemen yeni değeri döner | passed |
| set > set, boş anahtar için RangeError ile reddedilir | passed |
| set > set, her değişiklikte sürümü 1 artırır, aynı değer yazılsa bile | passed |
| set > set, her çağrıda {key, version} JSON duyurusu gönderir, değer aynı olsa bile | passed |
| set > set, yeni anahtarın ilk sürümünü 1 döner | passed |
| set > unset sonrası aynı anahtarın set sürümü önceki sürüm + 2 olur | passed |
| sync > bozuk duyurular yok sayılır, sonraki geçerli duyuru işlenir | passed |
| sync > dış programın gönderdiği biçimde duyuru işlenir | passed |
| sync > sync, aynı değişikliği ikinci kez listelemez | passed |
| sync > sync, başka kopyanın unset ettiği anahtarı listeler ve bellekten kaldırır | passed |
| sync > sync, değeri değişmeyen anahtarı listelemez | passed |
| sync > sync, değişen anahtarları alfabetik sırada döner | passed |
| sync > sync, duyuru yokken boş dizi döner | passed |
| sync > sync, kendi yaptığı değişiklikleri listelemez | passed |
| sync > sync, veritabanındaki güncel değeri belleğe alır | passed |
| unset > unset, ayar yoksa false döner ve duyuru göndermez | passed |
| unset > unset, ayarı kaldırır ve true döner; get ve all artık görmez | passed |
| unset > unset, mevcut ayar için sürümü artırır ve duyuru gönderir | passed |
