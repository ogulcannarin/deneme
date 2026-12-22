# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `piggy_bank_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts60861e716dcf).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 13 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestPiggyBank > Add kabul edilen madeni parayı hata vermeden ekler ve toplamı artırır | passed |
| TestPiggyBank > Count eklenmemiş bir madeni için 0 döndürür | passed |
| TestPiggyBank > Count kabul edilmeyen bir değer için (3 ve 0) 0 döndürür | passed |
| TestPiggyBank > Empty sonrası yeni eklenen madeniler yalnız yeni toplamı oluşturur | passed |
| TestPiggyBank > Empty toplamı kuruş olarak döndürür ve sonrasında Total 0, her Count 0 olur | passed |
| TestPiggyBank > Total 1 lira ve 25 kuruşu toplayınca 125 döndürür | passed |
| TestPiggyBank > altı kabul edilen madeninin tamamı eklenince toplam 191 ve Empty 191 döndürür | passed |
| TestPiggyBank > aynı madeniyi tekrar eklemek sayıyı ve toplamı birlikte artırır (25 iki kez: sayı 2, toplam 50) | passed |
| TestPiggyBank > boş kumbarada Empty 0 döndürür | passed |
| TestPiggyBank > kabul edilmeyen değerler ErrInvalidCoin hatası döndürür (0, 2, 3, 15, 75, 101, -1) | passed |
| TestPiggyBank > kabul edilmeyen madeni para kumbarayı değiştirmez (toplam ve sayılar aynı kalır) | passed |
| TestPiggyBank > sıfır değer PiggyBank{} doğrudan kullanılabilir, toplam 0 ve her madeni için sayı 0 | passed |
| TestPiggyBank > sıfır durumdaki kumbaraya kabul edilmeyen madeni para eklemek toplamı ve sayıları 0 bırakır | passed |
