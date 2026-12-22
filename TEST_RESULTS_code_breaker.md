# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `code_breaker_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts0872de554a59).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 26 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestCodeBreaker > Exact 4 olan tahmin oyunu kazandırır: Won ve Over true olur | passed |
| TestCodeBreaker > History dönen dilimi değiştirmek oyunu etkilemez | passed |
| TestCodeBreaker > History geçerli tahminlerin sonuçlarını sırayla verir | passed |
| TestCodeBreaker > NewGame geçerli gizli kod ve maxTries 1 ile hatasız oyun oluşturur | passed |
| TestCodeBreaker > NewGame geçersiz gizli kodda ErrCode döndürür | passed |
| TestCodeBreaker > NewGame maxTries -1 için ErrCode döndürür | passed |
| TestCodeBreaker > NewGame maxTries 0 için ErrCode döndürür | passed |
| TestCodeBreaker > RGBY gizli koddan sonra RRRR tahmini Remaining 500 döndürür | passed |
| TestCodeBreaker > Remaining iki geçerli tahmin için tutarlı kodların sayısını verir | passed |
| TestCodeBreaker > Score aynı iki kod için Exact 4, Misplaced 0 döndürür | passed |
| TestCodeBreaker > Score geçersiz gizli kodda ya da tahminde ErrCode döndürür | passed |
| TestCodeBreaker > Score hiçbir renk eşleşmediğinde {0, 0} döndürür | passed |
| TestCodeBreaker > Score tekrarlı renklerde her renk için küçük adedi alır: Score(RGGB, GRRR) = {0, 2} | passed |
| TestCodeBreaker > Score yer değiştirmiş renkleri Misplaced olarak sayar: Score(RGBY, YBGR) = {0, 4} | passed |
| TestCodeBreaker > Score(RRGB, RGRR) Exact 1 ve Misplaced 2 döndürür | passed |
| TestCodeBreaker > geçerli tahmin Result döndürür ve bir hak kullanır | passed |
| TestCodeBreaker > geçersiz tahmin ErrCode döndürür ve hak harcamaz | passed |
| TestCodeBreaker > geçersiz tahmin Remaining değerini değiştirmez | passed |
| TestCodeBreaker > gizli koda eşit tahminden sonra Remaining 1 döndürür | passed |
| TestCodeBreaker > haklar bittikten sonra Guess ErrOver döndürür | passed |
| TestCodeBreaker > kazanıldıktan sonra Guess ErrOver döndürür | passed |
| TestCodeBreaker > kazanılmamış ve hakları bitmemiş oyunda Won false ve Over false döner | passed |
| TestCodeBreaker > maxTries 2 ile birinci geçerli tahminden sonra oyun sürer, ikincisinden sonra biter | passed |
| TestCodeBreaker > tahmin yokken History boş döner | passed |
| TestCodeBreaker > tahmin yokken Remaining 1296 döndürür | passed |
| TestCodeBreaker > tek hakla kazanılmayan tahminden sonra Over true ve Won false olur | passed |
