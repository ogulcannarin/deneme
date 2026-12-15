# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts90ccade7e29e).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestEval > Bilinmeyen karakter ErrSyntax döndürür: 1+a ve 2%3 ifadeleri için | passed |
| TestEval > Boş ifade ve yalnız boşluktan oluşan ifade ErrSyntax döndürür | passed |
| TestEval > Boşluklar yok sayılır: ' 2 + 3 ' ifadesi 5 verir | passed |
| TestEval > Bölme işlemleri soldan sağaya uygulanır: 8 bölü 4 bölü 2 ifadesi 1 eder | passed |
| TestEval > Dengesiz parantez ErrSyntax döndürür: (1+2 ve 1+2) ifadeleri için | passed |
| TestEval > Eksik işlenen ErrSyntax döndürür: 1+ , *2 ve () ifadeleri için | passed |
| TestEval > Eşit öncelikli çıkarmalar soldan sağaya uygulanır: 8-3-2 için 3 | passed |
| TestEval > Negatif bölende de bölme sıfıra doğru kesilir: 7 bölü -2 için -3 | passed |
| TestEval > Parantez öncelik değiştirir: (1+2)*3 için 9 | passed |
| TestEval > Parantezli tek sayı ve tekli eksi ile tek sayı doğru değeri verir: (7) için 7, -5 için -5 | passed |
| TestEval > Sıfıra bölme ErrDivByZero döndürür: 1 bölü 0 ve 5 bölü (2-2) ifadeleri için | passed |
| TestEval > Tam sayı bölmesi sıfıra doğru kesilir: -7 bölü 2 için -3 | passed |
| TestEval > Tek tam sayı literali kendi değerine eşittir: 42 için 42 döner | passed |
| TestEval > Tekli eksi çarpımla birlikte çalışır: 2*-3 için -6 | passed |
| TestEval > Toplama ve çıkarma doğru hesaplanır: 2+3 için 5, 10-4 için 6 | passed |
| TestEval > Çarpma ve bölme toplama ve çıkarmadan önce uygulanır: 10-6*2 için -2 | passed |
| TestEval > Çarpma önce uygulanır: 2+3*4 için 14 | passed |
