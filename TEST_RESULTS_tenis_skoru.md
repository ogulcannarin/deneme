# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `tenis_skoru_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts4197350ab355).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 25 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestTenisSkoru > 40 puanındaki oyuncu rakibi 30 iken bir puan alırsa oyunu kazanır | passed |
| TestTenisSkoru > 40-40 olunca her iki oyuncunun puanı Beraberlik olur | passed |
| TestTenisSkoru > Avantajlı oyuncu bir puan daha kazanırsa oyunu kazanır | passed |
| TestTenisSkoru > Avantajlı oyuncu rakibin puanını alırsa skor yeniden Beraberlik olur ve oyun bitmez | passed |
| TestTenisSkoru > Beraberlikten iki puan üst üste kazanan 2 numaralı oyuncu oyunu kazanır | passed |
| TestTenisSkoru > Beraberlikten sonra puan kazanan oyuncunun puanı Avantaj, rakibinin puanı 40 olur | passed |
| TestTenisSkoru > Bir oyuncu 6 oyunu 0 kazanınca seti kazanır ve set sayısı 1 olur | passed |
| TestTenisSkoru > Bir set kazanılmış ama maç bitmemişken Winner 0 ve Finished false olur | passed |
| TestTenisSkoru > Dört puan kazanan oyuncu oyunu kazanır, oyun sayısı 1 olur ve puanlar 0 a döner | passed |
| TestTenisSkoru > Geçersiz oyuncu 0 ile WinPoint ErrInvalidPlayer hatası döndürür | passed |
| TestTenisSkoru > Geçersiz oyuncu 3 ile WinPoint ErrInvalidPlayer hatası döndürür | passed |
| TestTenisSkoru > Oyun sayıları 6-4 olunca öndeki oyuncu seti kazanır | passed |
| TestTenisSkoru > Oyun sayıları 6-5 den sonra öndeki oyuncu bir oyun daha kazanırsa seti kazanır | passed |
| TestTenisSkoru > Oyun sayıları 6-5 iken set bitmez | passed |
| TestTenisSkoru > Oyun sayıları 6-6 olunca set bitmez ve uzatma oyunu başlar | passed |
| TestTenisSkoru > Oyuncu 1 veya 2 ile WinPoint hata döndürmez | passed |
| TestTenisSkoru > Score her çağrıda o ana kadarki set, oyun ve puan durumunu verir | passed |
| TestTenisSkoru > Son sette de 6-6 olunca uzatma oyunu seti belirler | passed |
| TestTenisSkoru > Uzatma oyununda 6 puanla set bitmez, 7. puanla kazanılır | passed |
| TestTenisSkoru > Uzatma oyununda 7 puanı önce alan oyuncu seti kazanır | passed |
| TestTenisSkoru > Uzatma oyununda 7-6 iken set bitmez, 2 puan farkla kazanılana kadar devam eder | passed |
| TestTenisSkoru > Uzatma oyununu 2 numaralı oyuncu kazanınca set sayısı 0,1 olur | passed |
| TestTenisSkoru > Yeni maçta iki oyuncunun da seti 0, oyunu 0, puanı 0 ve maç bitmemiş olur | passed |
| TestTenisSkoru > İki puan kazanan oyuncunun puanı 30, rakibinin puanı 0 olur | passed |
| TestTenisSkoru > İlk iki seti kazanan oyuncu maçı kazanır; Winner 1 ve Finished true olur | passed |
