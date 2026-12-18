# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_wallet.test.ts`, the acceptance suite the task owner approved before any code was written (ts5879c96f1f46).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 20 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| Wallets > 1 kuruşluk transfer kabul edilir ve ok döner | passed |
| Wallets > alıcı yoksa unknown_account döner ve gönderenin bakiyesi değişmez | passed |
| Wallets > bakiyeden bir fazla transfer insufficient döner ve hiçbir bakiye değişmez | passed |
| Wallets > bakiyeden fazla eşzamanlı transferde yalnızca bakiye kadar ok döner ve gönderen 0 olur | passed |
| Wallets > bakiyeler aynı veritabanını kullanan farklı Wallets örneklerinde görünür | passed |
| Wallets > başarılı transfer gönderenden düşer, alıcıya ekler ve ok döner | passed |
| Wallets > bilinmeyen cüzdanın balance değeri undefined döner | passed |
| Wallets > close çağrısı promise olarak çözülür | passed |
| Wallets > eşzamanlı transferlerde toplam bakiye korunur ve hiçbir bakiye eksiye düşmez | passed |
| Wallets > farklı örneklerden eşzamanlı transferlerde toplam bakiye korunur ve hata fırlatılmaz | passed |
| Wallets > gönderen ile alıcı aynı ve cüzdan yoksa invalid_amount döner | passed |
| Wallets > gönderen ile alıcı aynıysa invalid_amount döner ve bakiye değişmez | passed |
| Wallets > gönderen yoksa unknown_account döner ve alıcının bakiyesi değişmez | passed |
| Wallets > init tablo yoksa oluşturur ve iki kez çağrılması hata vermez | passed |
| Wallets > kuruş cinsinden tam sayı olmayan tutar (1.5) invalid_amount döner | passed |
| Wallets > negatif tutar invalid_amount döner ve bakiyeler değişmez | passed |
| Wallets > open ile açılan cüzdanın bakiyesi balance ile sayı olarak okunur | passed |
| Wallets > tutar 0 ise invalid_amount döner ve bakiyeler değişmez | passed |
| Wallets > tutarın tamamı kadar transfer yapılabilir ve gönderenin bakiyesi 0 olur | passed |
| Wallets > çift yönlü eşzamanlı transferlerde hiçbir çağrı hata fırlatmaz, her biri TransferResult döner | passed |
