# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `task_queue_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts8593cdf64112).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 20 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestJobSpec > ID boşken Validate ErrInvalidJob döndürür | passed |
| TestJobSpec > ID dolu ve Priority 1-5 ise Validate nil döndürür | passed |
| TestJobSpec > ID yalnızca boşluk içeriyorsa geçersiz sayılmaz | passed |
| TestJobSpec > Priority -1 iken Validate ErrInvalidJob döndürür | passed |
| TestJobSpec > Priority 0 iken Validate ErrInvalidJob döndürür | passed |
| TestJobSpec > Priority 1 ve 5 sınır değerleri geçerlidir | passed |
| TestJobSpec > Priority 2, 3 ve 4 geçerlidir | passed |
| TestJobSpec > Priority 6 iken Validate ErrInvalidJob döndürür | passed |
| TestQueue > Aynı ID kuyruktayken Push ErrDuplicate döndürür ve kuyruk değişmez | passed |
| TestQueue > Boş kuyrukta Pop sıfır değerli Job ve ErrEmpty döndürür | passed |
| TestQueue > En yüksek öncelikli iş Pop ile ilk döner | passed |
| TestQueue > Eşit öncelikte önce eklenen iş ilk Pop edilir | passed |
| TestQueue > Geçerli yeni iş Push ile eklenir, Push nil döndürür ve Len bir artar | passed |
| TestQueue > Geçersiz iş Push ile ErrInvalidJob döndürür ve kuyruk değişmez | passed |
| TestQueue > Hem geçersiz hem de ID'si kuyrukta olan iş için ErrInvalidJob döndürülür | passed |
| TestQueue > Len kuyruktaki iş sayısını verir | passed |
| TestQueue > NewQueue yeni boş kuyruk döndürür ve Len sıfırdır | passed |
| TestQueue > Pop döndürdüğü işi kuyruktan çıkarır ve Len bir azalır | passed |
| TestQueue > Pop sonrası aynı ID tekrar Push edilebilir | passed |
| TestQueue > Priority 1 ve 5 olan işler Push ile kuyruğa kabul edilir | passed |
