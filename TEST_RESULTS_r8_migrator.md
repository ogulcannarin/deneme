# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_migrator.test.ts`, the acceptance suite the task owner approved before any code was written (ts630dd6b6cc69).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 16 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| migrate > aynı çağrıda başarısız göçten önce başarıyla uygulanan göçler uygulanmış kalır | passed |
| migrate > başarısız göç kaydedilmez | passed |
| migrate > başarısız göçten sonraki göçler uygulanmaz | passed |
| migrate > başarısız göçün bütün etkisi geri alınır | passed |
| migrate > bir göcün sql'i birden çok ifade içerebilir ve hepsi çalıştırılır | passed |
| migrate > bir göç başarısız olursa migrate mesajında başarısız göcün id'si geçen bir Error ile reddedilir | passed |
| migrate > boş göç listesinde boş dizi döner | passed |
| migrate > daha önce kaydedilmiş bir id tekrar uygulanmaz | passed |
| migrate > daha önce uygulanmış göçler atlanır, yalnızca yeni göç uygulanır | passed |
| migrate > eşzamanlı göçler başarısız olmadığı sürece hiçbir çağrı hata vermez | passed |
| migrate > eşzamanlı migrate çağrılarında her göç tam bir kez uygulanır | passed |
| migrate > göçler dizideki sırayla uygulanır: sonraki göç öncekinin oluşturduğu tabloyu kullanabilir | passed |
| migrate > listede yeni göç yoksa boş dizi döner | passed |
| migrate > migrate, uygulanan göçlerin id'lerini uygulama sırasıyla döndürür | passed |
| migrate > schema_migrations tablosu yoksa migrate onu id sütunuyla oluşturur | passed |
| migrate > uygulanan her göçün id'si schema_migrations tablosunun id sütununa kaydedilir | passed |
