# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_wallet.test.ts`, the acceptance suite the task owner approved before any code was written (ts1e39932a576e).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 19 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| r8 cüzdan transferleri > alıcı bilinmiyorsa unknown_account döner ve göndericinin bakiyesi değişmez | passed |
| r8 cüzdan transferleri > ardışık transferlerin sonuçları birikir | passed |
| r8 cüzdan transferleri > balance() bilinmeyen cüzdan için undefined döndürür | passed |
| r8 cüzdan transferleri > başarılı transfer: tutar göndericiden düşer, alıcıya eklenir ve ok döner | passed |
| r8 cüzdan transferleri > eşzamanlı transferlerde hiçbir bakiye eksiye düşmez | passed |
| r8 cüzdan transferleri > eşzamanlı transferlerde toplam para korunur | passed |
| r8 cüzdan transferleri > from ve to aynı bilinmeyen cüzdansa ve tutar geçerliyse invalid_amount döner | passed |
| r8 cüzdan transferleri > from ve to aynı varolan cüzdansa invalid_amount döner ve bakiye değişmez | passed |
| r8 cüzdan transferleri > gönderen bilinmiyorsa unknown_account döner ve alıcının bakiyesi değişmez | passed |
| r8 cüzdan transferleri > gönderenin bakiyesi tam tutara eşitse transfer ok döner ve gönderen sıfıra düşer | passed |
| r8 cüzdan transferleri > gönderenin bakiyesi yetmezse insufficient döner ve hiçbir bakiye değişmez | passed |
| r8 cüzdan transferleri > init() wallets tablosunu oluşturur; sonrasında open ile açılan cüzdanın bakiyesi balance ile ok | passed |
| r8 cüzdan transferleri > open() cüzdanı verilen başlangıç bakiyesiyle oluşturur ve balance() onu döndürür | passed |
| r8 cüzdan transferleri > tutar 0 ise invalid_amount döner ve bakiyeler değişmez | passed |
| r8 cüzdan transferleri > tutar 1 kuruş ise transfer kabul edilir ve ok döner | passed |
| r8 cüzdan transferleri > tutar gönderen bakiyesinden tam bir fazlaysa insufficient döner ve bakiyeler değişmez | passed |
| r8 cüzdan transferleri > tutar negatifse (-5) invalid_amount döner ve bakiyeler değişmez | passed |
| r8 cüzdan transferleri > tutar tam sayı değilse (1.5) invalid_amount döner ve bakiyeler değişmez | passed |
| r8 cüzdan transferleri > çok sayıda eşzamanlı transfer hiçbir çağrıda hata fırlatmaz; her biri bir TransferResult döner | passed |
