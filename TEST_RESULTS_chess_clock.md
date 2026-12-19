# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `chess_clock_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts9d04f14bf954).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 38 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestConfig > base -1 ile NewClock ErrConfig döner | passed |
| TestConfig > base 0 ile NewClock ErrConfig döner | passed |
| TestConfig > base 1 ve bonus 0 kabul edilir | passed |
| TestConfig > bilinmeyen mod ile NewClock ErrConfig döner | passed |
| TestConfig > bonus -1 ile NewClock ErrConfig döner | passed |
| TestConfig > bonus 0 ile üç mod da kabul edilir | passed |
| TestConfig > yeni saatte iki taraf da base süreyle başlar, bayrak yok | passed |
| TestFlag > bayrak düşmeden Flagged boş metin döner | passed |
| TestFlag > bayrak düşmüşken Resume çalışan saatte ErrState yerine ErrFlag döner | passed |
| TestFlag > bayrak düştükten sonra Pause ve Resume ErrFlag döner | passed |
| TestFlag > bayrak düştükten sonra Press ErrFlag döner, hamle sayılmaz ve süre 0 kalır | passed |
| TestFlag > beyaz süresi bitince Flagged white döner, 1 ms önce boş | passed |
| TestFlag > bronstein'de base kadar düşünme Press ile ErrFlag verir | passed |
| TestFlag > delay modunda bayrak toplam düşünme base+bonus olunca düşer | passed |
| TestFlag > duraklatılan süre bayrak süresine eklenmez | passed |
| TestFlag > fischer bonusu sonrası bayrak rakibin kalan süresine göre düşer | passed |
| TestFlag > siyah süresi bitince Flagged black döner, 1 ms önce boş | passed |
| TestPauseResume > Pause süreyi durdurur, duraklatılan süre düşünme süresine sayılmaz | passed |
| TestPauseResume > delay modunda duraklatılan süre d hesabına dahil edilmez | passed |
| TestPauseResume > duraklatılmışken Press ErrState döner ve hamle sayılmaz | passed |
| TestPauseResume > duraklatılmışken ikinci Pause ErrState döner ve durum değişmez | passed |
| TestPauseResume > çalışırken Resume ErrState döner | passed |
| TestPress > Moves tamamlanan hamle sayısını döner ve taraf adını yok sayar | passed |
| TestPress > Press 59999 ms'de kabul edilir ve kalan süre 1 ms olur | passed |
| TestPress > Press sıradaki rakibin süresini başlatır | passed |
| TestPress > Press tam 0 anında ErrFlag döner ve bonus eklenmez | passed |
| TestPress > bronstein d=1000 iken min ile bonus eklenir, süre 60000 kalır | passed |
| TestPress > bronstein d=5000 ve bonus 2000 için beyaz 57000 kalır | passed |
| TestPress > delay d bonustan küçükken hiç düşmez ve bonus eklenmez: d=1500 için beyaz 60000 kalır | passed |
| TestPress > delay yalnız max(0, d-bonus) düşer: d=5000 ve bonus 2000 için beyaz 57000 kalır | passed |
| TestPress > yeni saatte Moves 0 döner | passed |
| TestPress > örnek: fischer base 60000 bonus 2000 ve 5000 ms düşünme sonrası beyaz 57000 kalır | passed |
| TestRemaining > Remaining 0 altına inmez | passed |
| TestRemaining > Remaining çalışan tarafın süresini çağrı olmadan da düşürür | passed |
| TestRemaining > sırası olmayan tarafın süresi değişmez | passed |
| TestStart > Start beyazın süresini başlatır, siyah süresi değişmez | passed |
| TestStart > başlamamış saatte Press, Pause ve Resume ErrState döner | passed |
| TestStart > ikinci Start ErrState döner ve durum değişmez | passed |
