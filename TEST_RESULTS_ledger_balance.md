# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `ledger_balance.test.ts`, the acceptance suite the task owner approved before any code was written (ts32bcb719f6b4).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 19 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| Account > Account doğrudan id ile oluşturulabilir ve deposit çalışır | passed |
| Account > balance yalnızca okunabilir: atama bakiyeyi değiştirmez | passed |
| Account > deposit 1 kuruşu kabul eder | passed |
| Account > deposit artırır: bakiye yatırılan tutar kadar artar | passed |
| Account > deposit bir değer döndürmez (undefined) | passed |
| Account > deposit geçersiz tutarlarda (0, negatif, kesirli, NaN, Infinity) RangeError fırlatır ve bakiye değişmez | passed |
| Account > withdraw azaltır: bakiye çekilen tutar kadar düşer | passed |
| Account > withdraw bakiyeden fazla tutarda RangeError fırlatır ve bakiye değişmez | passed |
| Account > withdraw bir değer döndürmez (undefined) | passed |
| Account > withdraw geçersiz tutarlarda (0, negatif, kesirli, NaN, Infinity) RangeError fırlatır ve bakiye değişmez | passed |
| Account > withdraw tüm bakiyeyi çekebilir ve bakiye sıfır olur | passed |
| Bank > get var olmayan id için RangeError fırlatır | passed |
| Bank > open aynı id ile ikinci kez çağrılırsa RangeError fırlatır | passed |
| Bank > open ile açılan hesap get ile aynı örnek olarak bulunur | passed |
| Bank > open verilen id ile yeni bir Account döndürür | passed |
| Bank > transfer aynı hesaba yapılırsa RangeError fırlatır ve bakiye değişmez | passed |
| Bank > transfer kaynak bakiyeden fazla tutarda RangeError fırlatır ve iki bakiye de değişmez | passed |
| Bank > transfer kaynak bakiyenin tamamını aktarabilir | passed |
| Bank > transfer tutarı kaynaktan düşer ve hedefe ekler | passed |
