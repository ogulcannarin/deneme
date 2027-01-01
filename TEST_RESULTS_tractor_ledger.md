# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `tractor_ledger.test.ts`, the acceptance suite the task owner approved before any code was written (tsc126768538a3).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 21 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `node tractor_tracker.ts` (Node.js 24 or newer runs TypeScript directly); the tests started it the same way.

| Test | Result |
|---|---|
| Ledger > borcu kalan iade edilmiş kayıtlar loanId, name, remaining alanlarıyla kayıt sırasına göre listelenir | passed |
| Ledger > iade edilmemiş (açık) kaydın kalan borcu 0 dır ve borç listesinde yer almaz | passed |
| Ledger > iade okuması alış okumasına eşitse kabul edilir ve kullanılan saat 0 olur | passed |
| Ledger > iade okuması alış okumasından küçükse RangeError fırlatır ve kayıt açık kalır | passed |
| Ledger > kişinin kalan borcu tüm kullanımlarının toplamıdır ve ödemeler bu toplamdan düşülür; başka kişiyi katmaz | passed |
| Ledger > kullanılan saat iade okuması eksi alış okuması farkıdır (ondalıklı okumalarla 10) | passed |
| Ledger > pay her ödemeyi biriktirir ve toplam ödenen tutarı döndürür; kalan borç borçtan ödenenin düşülmesidir | passed |
| Ledger > takeTractor ilk alışa 1 verir; traktör geri getirilip yeniden alınınca sıradaki numarayı (2) verir | passed |
| Ledger > tamamen ödenen kayıt borç listesinden çıkar | passed |
| Ledger > traktör dışarıdayken yeni alış Error fırlatır ve mevcut kayıt değişmez | passed |
| Ledger > ücret sonradan değişirse iade edilmiş kullanımın borcu değişmez | passed |
| Ledger > üye olan kişinin borcu kullanılan saat çarpı üye ücretidir (10 saat, 50 ücret → 500) | passed |
| Ledger > üye olmayan kişinin borcu kullanılan saat çarpı üye olmayan ücretidir (10 saat, 80 ücret → 800) | passed |
| Program > alış ve iade program kapatılıp açılınca da kalır; iade 10 saat ve 500 borç gösterir; alışta tarih 2026-03-01 g | passed |
| Program > borcu tamamen ödenen kişi debts listesinde görünmez: pay 1 500 sonrası "total paid 500" yazar, debts çıktısınd | passed |
| Program > debts her kullanımı "loan 2 Ali Veli hours 10 debt 500" biçiminde, kişi toplamını "Ali Veli total remaining 10 | passed |
| Program > iade okuması alış okumasından küçükse reddedilir (küçük yazısı, çıkış kodu 2), kayıt değişmez ve sonra doğru i | passed |
| Program > traktör dışarıdayken ikinci alış reddedilir (dışarıda yazısı, çıkış kodu 2); geri getirildikten sonra yeni alı | passed |
| Program > ödemeler sonraki açılışlarda da kayıtlı kalır; iki ödeme (300 ve 100) sonrası kalan borç 100 görünür | passed |
| Program > ücret sonradan değişirse önceki iadenin kalan borcu (500) değişmez | passed |
| Program > üye olmayanın saati üye ücretiyle değil üye olmayan ücretiyle hesaplanır: 10 saat ve 80 ücret 800 borç eder, ü | passed |
