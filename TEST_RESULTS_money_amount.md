# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts8bd9eec4447b).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 20 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestCentsString > 0 kuruş '0.00' olarak yazılır | passed |
| TestCentsString > 1200 kuruş '12.00' olarak yazılır (tam tutar da iki ondalık gösterir) | passed |
| TestCentsString > 1234 kuruş '12.34' olarak yazılır | passed |
| TestCentsString > 5 kuruş her zaman iki ondalıkla '0.05' olarak yazılır | passed |
| TestParseAmount > '0' metni 0 kuruş değerini verir ve hata dönmez (sıfır kontrolü Wallet tarafındadır) | passed |
| TestParseAmount > '12' metni 1200 kuruş (Cents) değerini verir ve hata dönmez | passed |
| TestParseAmount > '12.3' metni 1230 kuruş değerini verir (tek ondalık iki basamağa tamamlanır) | passed |
| TestParseAmount > '12.34' metni 1234 kuruş değerini verir ve hata dönmez | passed |
| TestParseAmount > boş metin, işaretli metin, üç ondalık, virgül ayraçlı ve harf içeren metinler ErrBadAmount döndürür | passed |
| TestWallet > Add biçimi bozuk bir metinle ErrBadAmount döndürür ve bakiye değişmez | passed |
| TestWallet > Add('0') ve Add('0.00') sıfır tutar olduğu için ErrBadAmount döndürür ve bakiye değişmez | passed |
| TestWallet > Add('12.3') bakiyeyi 1230 kuruş artırır ve hata dönmez | passed |
| TestWallet > NewWallet yeni cüzdanı sıfır bakiyeyle döndürür | passed |
| TestWallet > Spend bakiyeden bir kuruş fazlaysa ErrInsufficient döndürür ve bakiye değişmez | passed |
| TestWallet > Spend bakiyeden küçük bir tutarı düşer ve hata dönmez (12 - 2.5 = 9.50) | passed |
| TestWallet > Spend biçimi bozuk bir metinle ErrBadAmount döndürür ve bakiye değişmez | passed |
| TestWallet > Spend sıfır tutar için ErrBadAmount döndürür ve bakiye değişmez | passed |
| TestWallet > Spend tam bakiye kadar ise başarılı olur ve bakiye sıfır kalır | passed |
| TestWallet > boş cüzdanda Spend('0.01') ErrInsufficient döndürür ve bakiye sıfır kalır | passed |
| TestWallet > iki Add çağrısı tutarları toplar (12 ve 12.34 ile bakiye 2434 olur) | passed |
