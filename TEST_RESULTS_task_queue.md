# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `task_queue_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts28d71a59f0cb).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 33 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestJobSpec > ID boşken Validate ErrInvalidJob döndürür | passed |
| TestJobSpec > ID dolu ve Priority 1-5 ise Validate nil döndürür | passed |
| TestJobSpec > ID yalnızca boşluk içeriyorsa geçersiz sayılmaz | passed |
| TestJobSpec > Priority -1 iken Validate ErrInvalidJob döndürür | passed |
| TestJobSpec > Priority 0 iken Validate ErrInvalidJob döndürür | passed |
| TestJobSpec > Priority 1 ve 5 sınır değerleri geçerlidir | passed |
| TestJobSpec > Priority 10 sınır değeri geçerlidir | passed |
| TestJobSpec > Priority 11 iken Validate ErrInvalidJob döndürür | passed |
| TestJobSpec > Priority 2, 3 ve 4 geçerlidir | passed |
| TestJobSpec > Priority 6 ila 10 arasındaki değerler geçerlidir | passed |
| TestQueue > Aynı ID kuyruktayken Push ErrDuplicate döndürür ve kuyruk değişmez | passed |
| TestQueue > Boş kuyrukta Peek ErrEmpty döndürür | passed |
| TestQueue > Boş kuyrukta Pop sıfır değerli Job ve ErrEmpty döndürür | passed |
| TestQueue > Boş kuyrukta Remove ErrNotQueued döndürür | passed |
| TestQueue > En yüksek öncelikli iş Pop ile ilk döner | passed |
| TestQueue > Eşit öncelikte önce eklenen iş ilk Pop edilir | passed |
| TestQueue > Geçerli yeni iş Push ile eklenir, Push nil döndürür ve Len bir artar | passed |
| TestQueue > Geçersiz iş Push ile ErrInvalidJob döndürür ve kuyruk değişmez | passed |
| TestQueue > Hem geçersiz hem de ID'si kuyrukta olan iş için ErrInvalidJob döndürülür | passed |
| TestQueue > Kuyrukta olmayan ID için Remove ErrNotQueued döndürür ve kuyruk değişmez | passed |
| TestQueue > Len kuyruktaki iş sayısını verir | passed |
| TestQueue > NewQueue yeni boş kuyruk döndürür ve Len sıfırdır | passed |
| TestQueue > Peek en yüksek öncelikli işi döndürür ve kuyruğu değiştirmez | passed |
| TestQueue > Peek eşit öncelikte önce eklenen işi döndürür | passed |
| TestQueue > Pop döndürdüğü işi kuyruktan çıkarır ve Len bir azalır | passed |
| TestQueue > Pop ile çıkarılmış ID için Remove ErrNotQueued döndürür | passed |
| TestQueue > Pop sonrası aynı ID tekrar Push edilebilir | passed |
| TestQueue > Priority 1 ve 5 olan işler Push ile kuyruğa kabul edilir | passed |
| TestQueue > Priority 11 olan iş Push ile ErrInvalidJob döndürür ve kuyruk değişmez | passed |
| TestQueue > Priority 6 ila 10 arasındaki işler Push ile kuyruğa kabul edilir | passed |
| TestQueue > Remove kuyruktaki işi kaldırır ve nil döndürür | passed |
| TestQueue > Remove sonrası kalan işler öncelik ve ekleme sırasını korur | passed |
| TestQueue > Remove sonrası kaldırılan ID tekrar Push edilebilir | passed |
