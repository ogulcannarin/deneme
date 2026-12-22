# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `ledger_balance.test.ts`, the acceptance suite the task owner approved before any code was written (tsae259e13a682).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 29 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| Account > Account doğrudan id ile oluşturulabilir ve deposit çalışır | passed |
| Account > bakiye tam -overdraftLimit değerine kadar düşebilir ve sınırda kalır | passed |
| Account > balance yalnızca okunabilir: atama bakiyeyi değiştirmez | passed |
| Account > deposit 1 kuruşu kabul eder | passed |
| Account > deposit artırır: bakiye yatırılan tutar kadar artar | passed |
| Account > deposit bir değer döndürmez (undefined) | passed |
| Account > deposit geçersiz tutarlarda (0, negatif, kesirli, NaN, Infinity) RangeError fırlatır ve bakiye değişmez | passed |
| Account > overdraftLimit 0 geçerlidir ve Account kurucusu hata fırlatmaz | passed |
| Account > overdraftLimit 100 iken bakiye 0 iken 100 çekilerek -100 olabilir | passed |
| Account > overdraftLimit negatif, kesirli, NaN, Infinity veya sayı olmayan değerlerde RangeError fırlatır | passed |
| Account > overdraftLimit verilmezse 0 kabul edilir: Account(id) ile bakiyeden fazla çekim RangeError fırlatır ve bakiye  | passed |
| Account > withdraw azaltır: bakiye çekilen tutar kadar düşer | passed |
| Account > withdraw bakiyeden fazla tutarda RangeError fırlatır ve bakiye değişmez | passed |
| Account > withdraw bir değer döndürmez (undefined) | passed |
| Account > withdraw geçersiz tutarlarda (0, negatif, kesirli, NaN, Infinity) RangeError fırlatır ve bakiye değişmez | passed |
| Account > withdraw tüm bakiyeyi çekebilir ve bakiye sıfır olur | passed |
| Account > çekme sonucu bakiye -overdraftLimit değerinin altına düşecekse RangeError fırlatır ve bakiye değişmez | passed |
| Bank > Bank.open geçersiz overdraftLimit ile RangeError fırlatır | passed |
| Bank > Bank.open overdraftLimit verilmezse 0 kullanır | passed |
| Bank > Bank.open verilen overdraftLimit ile hesap oluşturur ve get aynı hesabı döndürür | passed |
| Bank > get var olmayan id için RangeError fırlatır | passed |
| Bank > open aynı id ile ikinci kez çağrılırsa RangeError fırlatır | passed |
| Bank > open ile açılan hesap get ile aynı örnek olarak bulunur | passed |
| Bank > open verilen id ile yeni bir Account döndürür | passed |
| Bank > transfer aynı hesaba yapılırsa RangeError fırlatır ve bakiye değişmez | passed |
| Bank > transfer hesabın overdraft limitini kullanmaz: kaynak bakiyeden fazla tutar RangeError fırlatır ve bakiye değişme | passed |
| Bank > transfer kaynak bakiyeden fazla tutarda RangeError fırlatır ve iki bakiye de değişmez | passed |
| Bank > transfer kaynak bakiyenin tamamını aktarabilir | passed |
| Bank > transfer tutarı kaynaktan düşer ve hedefe ekler | passed |
