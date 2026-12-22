# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts78a79c8630ef).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 38 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestCentsString > Cents(0).String() '0.00' döndürür | passed |
| TestCentsString > Cents(100).String() '1.00' döndürür | passed |
| TestCentsString > Cents(1230).String() '12.30' döndürür, her zaman iki ondalık basamak yazar | passed |
| TestCentsString > Cents(1234).String() '12.34' döndürür | passed |
| TestCentsString > Cents(5).String() '0.05' döndürür | passed |
| TestHistory > Add 1.5 geçmişe +1.50 olarak kaydedilir, tutar iki ondalık basamakla yazılır | passed |
| TestHistory > Aynı tutarın iki kez Add edilmesi geçmişe iki ayrı +5.00 kaydı ekler | passed |
| TestHistory > Bakiyenin tamamını harcamak (10 için 10) geçmişe -10.00 olarak kaydedilir | passed |
| TestHistory > Bakiyeyi aşan Spend (10 varken 10.01) ErrInsufficient verir ve geçmişe kayıt eklemez | passed |
| TestHistory > Başarılı Add, tutarı Cents.String ile '+' önekiyle geçmişe kaydeder: Add 12.34 geçmişi +12.34 yapar | passed |
| TestHistory > Başarılı Spend, tutarı '-' önekiyle geçmişe kaydeder: 12.34 eklenip 5 harcanınca geçmiş +12.34 ve -5.00 ol | passed |
| TestHistory > Biçimi bozuk Add ('abc') hata verir ve geçmişe kayıt eklemez | passed |
| TestHistory > Döndürülen History dilimindeki bir elemanı değiştirmek cüzdanın geçmişini değiştirmez | passed |
| TestHistory > Döndürülen History dilimine eleman eklemek cüzdanın geçmişini değiştirmez | passed |
| TestHistory > Geçmiş işlemlerin gerçekleşme sırasını korur: Add 1, Add 2, Spend 0.5 sonrası geçmiş +1.00, +2.00, -0.50 o | passed |
| TestHistory > Negatif Spend ('-1') hata verir ve geçmişe kayıt eklemez | passed |
| TestHistory > Sıfır tutarlı Add ('0') hata verir ve geçmişe kayıt eklemez | passed |
| TestHistory > Yeni cüzdanın History sonucu boştur (uzunluk 0) | passed |
| TestParseAmount > ParseAmount '0' girdisini 0 kuruş olarak ve nil hata ile döndürür | passed |
| TestParseAmount > ParseAmount '0.05' girdisini 5 kuruş olarak döndürür | passed |
| TestParseAmount > ParseAmount '0.5' girdisini 50 kuruş olarak döndürür | passed |
| TestParseAmount > ParseAmount '12' girdisini 1200 kuruş olarak ve nil hata ile döndürür | passed |
| TestParseAmount > ParseAmount '12.3' girdisini 1230 kuruş olarak döndürür | passed |
| TestParseAmount > ParseAmount '12.34' girdisini 1234 kuruş olarak döndürür | passed |
| TestParseAmount > ParseAmount, ondalık kısmı ikiden fazla basamaklı veya biçimi bozuk girdilerde ErrBadAmount döndürür | passed |
| TestWallet > Add '12.3' ardından Spend '0.05' bakiyeyi 1225 kuruş yapar | passed |
| TestWallet > Add '12.34' girdisiyle bakiyeyi 1234 kuruş artırır | passed |
| TestWallet > Add '5' ve sonra '0.05' çağrılırsa bakiye 505 kuruş olur | passed |
| TestWallet > Add biçimi bozuk girdilerle ('abc' ve '12.345') ErrBadAmount döndürür | passed |
| TestWallet > Add sıfır tutarla ('0' ve '0.00') ErrBadAmount döndürür | passed |
| TestWallet > Balance sonucu product.Cents türündedir ve '12.34' eklenmiş cüzdanda 1234 değerini verir | passed |
| TestWallet > Boş cüzdandan '0.01' harcamak ErrInsufficient döndürür | passed |
| TestWallet > NewWallet nil olmayan bir cüzdan döndürür ve yeni cüzdanın bakiyesi 0'dır | passed |
| TestWallet > Spend bakiyeden az bir tutar '2.50' ile bakiyeyi 750 kuruşa düşürür | passed |
| TestWallet > Spend bakiyeyi aşan tutarda ErrInsufficient döndürür ve bakiye 1000 kuruş olarak kalır | passed |
| TestWallet > Spend negatif girdiyle ('-1') ErrBadAmount döndürür | passed |
| TestWallet > Spend sıfır tutarla ('0') ErrBadAmount döndürür | passed |
| TestWallet > Spend tam bakiye kadar ('10') hata vermeden bakiyeyi 0 yapar | passed |
