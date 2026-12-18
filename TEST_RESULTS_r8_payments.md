# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_payments.test.ts`, the acceptance suite the task owner approved before any code was written (tsed4ebd6d46aa).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| r1: modül ve dışa açık arayüz > IdempotencyConflictError sınıfı Error sınıfının bir alt sınıfıdır | passed |
| r1: modül ve dışa açık arayüz > r8_payments.ts Payments sınıfını dışa aktarır | passed |
| r3: init tablo oluşturma > init sonrası hesap için count 0 döner, yani ödeme tablosu hazırdır | passed |
| r4: yeni anahtarla ödeme > yeni anahtarla gelen ödeme replayed false, pozitif paymentId, hesap ve tutar ile kaydedilir | passed |
| r5: aynı anahtar aynı hesap ve tutar ile tekrar > aynı anahtar aynı hesap ve tutarla tekrar gelince ilk paymentId replay | passed |
| r5: aynı anahtar aynı hesap ve tutar ile tekrar > tekrar gelen istek başka bir Payments örneğinden gelse bile ilk paymen | passed |
| r6: aynı anahtar farklı hesap veya tutarla > aynı anahtar farklı hesapla gelirse IdempotencyConflictError fırlatılır ve  | passed |
| r6: aynı anahtar farklı hesap veya tutarla > aynı anahtar farklı tutarla gelirse IdempotencyConflictError fırlatılır ve  | passed |
| r6: aynı anahtar farklı hesap veya tutarla > farklı hesap çakışması başka bir Payments örneğinden gelse de IdempotencyCo | passed |
| r7: eşzamanlı istekler > aynı anahtarla eşzamanlı gelen 10 istekte tek ödeme kaydı oluşur, hepsi aynı paymentId alır ve  | passed |
| r8: count > count hesabın ödeme kayıt sayısını döner ve tekrar eden (replayed) çağrılar sayıya eklenmez | passed |
| r8: count > count yalnız istenen hesabın kayıtlarını sayar | passed |
| r8: count > hiç ödemesi olmayan hesap için count 0 döner | passed |
| r9: close > close sonrası veritabanı bağlantısı kapanır ve aynı örnekle yapılan sorgu hata verir | passed |
