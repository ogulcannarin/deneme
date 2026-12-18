# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_payments.test.ts`, the acceptance suite the task owner approved before any code was written (tsa6aca338fb28).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 12 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| ödeme kaydı > IdempotencyConflictError bir Error örneğidir | passed |
| ödeme kaydı > aynı anahtar aynı hesap ve tutarla tekrarlanınca replayed true ve ilk paymentId döner | passed |
| ödeme kaydı > aynı anahtar farklı hesapla gelince IdempotencyConflictError fırlatır ve kayıt eklenmez | passed |
| ödeme kaydı > aynı anahtar farklı tutarla gelince IdempotencyConflictError fırlatır ve kayıt eklenmez | passed |
| ödeme kaydı > aynı anahtarla eşzamanlı 8 istek tek kayıt oluşturur, hepsi aynı paymentId alır, yalnız biri replayed fals | passed |
| ödeme kaydı > close bağlantıları kapatır ve Promise void olarak çözülür | passed |
| ödeme kaydı > count hesabın ödeme kayıt sayısını döner, tekrarlar kayıt eklemez | passed |
| ödeme kaydı > count hiç ödemesi olmayan hesap için 0 döner | passed |
| ödeme kaydı > init tablo yoksa oluşturur ve iki kez çağrılması hata vermez | passed |
| ödeme kaydı > tekrar eden istek başka bir Payments örneğinden gelse de ilk paymentId replayed true ile döner | passed |
| ödeme kaydı > yeni anahtarla ödeme replayed false ve pozitif paymentId döndürür, account ve amount geri verilir | passed |
| ödeme kaydı > ödeme PostgreSQL'de saklanır: yeni bir Payments örneği aynı veritabanında kaydı sayar | passed |
