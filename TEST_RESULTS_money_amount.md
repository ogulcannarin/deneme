# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts46f650d27ae6).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 25 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestCentsString > Cents(0).String() '0.00' döndürür | passed |
| TestCentsString > Cents(100).String() '1.00' döndürür | passed |
| TestCentsString > Cents(1230).String() '12.30' döndürür, her zaman iki ondalık basamak yazar | passed |
| TestCentsString > Cents(1234).String() '12.34' döndürür | passed |
| TestCentsString > Cents(5).String() '0.05' döndürür | passed |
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
