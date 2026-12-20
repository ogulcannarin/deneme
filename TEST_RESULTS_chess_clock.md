# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `chess_clock_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts87e4aa86b941).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 45 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestConfig > base 0 ve negatif base ErrConfig döndürür | passed |
| TestConfig > base 1 ve bonus 0 geçerlidir (sınır değer) | passed |
| TestConfig > bilinmeyen mod ErrConfig döndürür | passed |
| TestConfig > bonus -1 ErrConfig döndürür, bonus 0 kabul edilir | passed |
| TestConfig > fischer, delay ve bronstein modları kabul edilir | passed |
| TestFlag > bayrak düştükten sonra Pause ErrFlag döner | passed |
| TestFlag > bayrak düştükten sonra Press ErrFlag döner | passed |
| TestFlag > bayrak düştükten sonra Resume ErrFlag döner | passed |
| TestFlag > bayrak düştükten sonra saat durur: Press ve Pause hiçbir süre eklemez | passed |
| TestFlag > bayrak düşünce Remaining 0 döner ve rakibin süresi etkilenmez | passed |
| TestFlag > bayrak yalnız düşen tarafın adını döndürür (siyah) | passed |
| TestFlag > delay modunda bayrak yalnız d - bonus kalanı bitirince düşer | passed |
| TestFlag > kalan süre tam 0 olduğu anda bayrak düşer (sınır) | passed |
| TestFlag > tam bayrak anında Press ErrFlag döner, ekleme yapılmaz | passed |
| TestIncrement > Press hamle sayısını basan tarafta artırır | passed |
| TestIncrement > bronstein: bonus düşünülen süre kadar eklenir (d > bonus ise yalnız bonus) | passed |
| TestIncrement > bronstein: d tam bonusa eşitken tam bonus eklenir (sınır) | passed |
| TestIncrement > bronstein: düşünülen süre bonustan kısaysa tam süre geri eklenir | passed |
| TestIncrement > bronstein: hamle sırasında süre d kadar düşer | passed |
| TestIncrement > delay: bonus süresi içindeki düşünme süresi hiç düşmez | passed |
| TestIncrement > delay: bonusu aşan kısım düşer ve Press bir şey eklemez | passed |
| TestIncrement > delay: d bonustan bir ms fazlaysa 1 ms düşer | passed |
| TestIncrement > delay: d tam bonusa eşitken hiçbir şey düşmez (sınır) | passed |
| TestIncrement > delay: hamle sırasında Remaining max(0, d-bonus) kadar düşer | passed |
| TestIncrement > delay: rakibin süresi kendi hamlesi sürerken bonus kuralıyla düşer | passed |
| TestIncrement > fischer bonus 0 iken Press süreyi yalnız düşürür | passed |
| TestIncrement > fischer bonus hamleyi bitiren tarafa eklenir, rakibe eklenmez | passed |
| TestIncrement > hamle sırasında düşünülen süre sıradaki tarafın kalanından düşer, bonus henüz eklenmez | passed |
| TestIncrement > rakibin saati, kendi hamlesi başladığında çalışmaya başlar | passed |
| TestIncrement > örnek: 60000 ms, bonus 2000 fischer, 5000 ms düşünüp basılınca beyazda 57000 kalır | passed |
| TestPause > Pause süreyi durdurur: duraklamada süre düşmez | passed |
| TestPause > Resume aynı hamleyi sürdürür, duraklama süresi düşmez | passed |
| TestPause > duraklatılmışken Press ErrState döner ve durum değişmez | passed |
| TestPause > duraklatılmışken ikinci Pause ErrState döner ve durum değişmez | passed |
| TestPause > siyah hamlesi duraklatılıp sürdürülebilir | passed |
| TestPause > çalışırken Resume ErrState döner ve durum değişmez | passed |
| TestRemaining > Remaining sıfırın altına inmez | passed |
| TestRemaining > sırası olmayan tarafın süresi hamle sırasında değişmez | passed |
| TestStart > Start beyaz süresini başlatır, siyah süresi değişmez | passed |
| TestStart > Start'tan önce Moves her iki taraf için 0 döner | passed |
| TestStart > Start'tan önce Pause ErrState döner | passed |
| TestStart > Start'tan önce Press ErrState döner | passed |
| TestStart > Start'tan önce Resume ErrState döner | passed |
| TestStart > başlamamış saatte Remaining iki taraf için de base döndürür | passed |
| TestStart > ikinci Start ErrState döner ve durum değişmez | passed |
