# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `sensor_ingest.test.ts`, the acceptance suite the task owner approved before any code was written (ts7602f00ec70f).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 31 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, rabbitmq, started fresh for every test run on a private network. To run the tests yourself, start them and set AMQP_URL, DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| aralıklar > aralık uçları dahildir: min ve max kabul edilir, uçların dışındaki değerler reddedilir | passed |
| aralıklar > aralığı olmayan sensörde her değer kabul edilir | passed |
| aralıklar > bir sensörün aralığı başka bir sensörün ölçümlerini etkilemez | passed |
| aralıklar > ikinci setRange aynı sensörün önceki aralığını tamamen değiştirir | passed |
| aralıklar > min = max aralığı yalnızca o değeri kabul eder | passed |
| aralıklar > setRange min > max ise RangeError fırlatır | passed |
| drain > aynı anda çalışan üç örnek her ölçümü tam bir kez kaydeder | passed |
| drain > boş kuyrukta drain { stored: 0, duplicates: 0, rejected: 0 } döndürür | passed |
| drain > daha önce kaydedilmiş id yinelenme sayılır ve yeniden kaydedilmez | passed |
| drain > drain sonrası giriş kuyruğunda bekleyen mesaj kalmaz | passed |
| drain > drain stored, duplicates ve rejected sayılarını doğru verir | passed |
| drain > kaydedilmiş id nin yeni mesajı aralık dışındaysa rejected sayılır, duplicates sayılmaz | passed |
| drain > reddedilen mesajın id si kaydedilmiş sayılmaz; aynı id geçerli gelirse kaydedilir | passed |
| geçerlilik > bozuk JSON ve JSON nesnesi olmayan içerik reddedilir | passed |
| geçerlilik > day YYYY-MM-DD biçiminde değilse ölçüm reddedilir | passed |
| geçerlilik > day gerçek bir takvim günü değilse ölçüm reddedilir; 2024-02-29 kabul edilir | passed |
| geçerlilik > fazladan alanlar yok sayılır ve ölçüm kaydedilir | passed |
| geçerlilik > id boş metin ya da metin değilse ölçüm reddedilir | passed |
| geçerlilik > reddedilen mesajın içeriği aynen <kuyruk>.rejected kuyruğuna gider | passed |
| geçerlilik > sensor boş metin ya da metin değilse ölçüm reddedilir | passed |
| geçerlilik > value sayı değilse (metin, null, eksik) ölçüm reddedilir | passed |
| kurulum > farklı kuyruk adları aynı veritabanında bağımsızdır: ölçüm ve yinelenme kuyruk başına ayrıdır | passed |
| kurulum > farklı kuyruk adlarında aralıklar birbirini etkilemez | passed |
| kurulum > init giriş kuyruğunu ve <kuyruk>.rejected kuyruğunu hazırlar | passed |
| kurulum > init tekrar çağrılabilir ve kaydedilmiş ölçümleri değiştirmez | passed |
| özet ve günler > close hatasız tamamlanır | passed |
| özet ve günler > daily o günde ölçüm yoksa null döndürür | passed |
| özet ve günler > daily yalnız o sensörün o günkü ölçümlerini özetler | passed |
| özet ve günler > daily örnekteki gibi count 2, min 10, max 20, avg 15 döndürür | passed |
| özet ve günler > days ölçümü olan günleri tekrarsız ve eskiden yeniye döndürür | passed |
| özet ve günler > days ölçümü olmayan sensör için boş dizi döndürür | passed |
