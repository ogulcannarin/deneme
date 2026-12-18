# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `connect_four_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts5f6965381011).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 38 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestBestMove > kural 1 hemen kazandiran en kucuk sutunu secer | passed |
| TestBestMove > kural 2 rakibin kazanma sutununu kapatir | passed |
| TestBestMove > kural 3 esitlikte kucuk indeksi secer | passed |
| TestBestMove > kural 3 merkeze en yakin sutunu secer | passed |
| TestBestMove > oyun bittiginde -1 | passed |
| TestBestMove > tahtayi degistirmez | passed |
| TestBoard > satirlar ustten alta, bos nokta, X ve O | passed |
| TestDrop > dolu sutuna ErrColumnFull | passed |
| TestDrop > hatali hamle tahtayi, sirayi ve gecmisi degistirmez | passed |
| TestDrop > oyun bitmisse sutun gecersiz olsa bile ErrGameOver | passed |
| TestDrop > sira her gecerli hamlede degisir | passed |
| TestDrop > sutun aralik disiysa ErrBadColumn | passed |
| TestDrop > tas sutunun en alttaki bos hucresine duser ve satiri doner | passed |
| TestIsDraw > tahta dolmadan false | passed |
| TestIsDraw > tahta dolup kazanan yoksa true | passed |
| TestNewGame > cols < 1 ise ErrConfig | passed |
| TestNewGame > connect 2 ile 2x2 kabul edilir | passed |
| TestNewGame > connect < 2 ise ErrConfig ve nil oyun | passed |
| TestNewGame > connect = max(rows, cols) sinir degeri kabul edilir | passed |
| TestNewGame > connect > max(rows, cols) ise ErrConfig | passed |
| TestNewGame > ilk sira oyuncu 1 ve tahta bos | passed |
| TestNewGame > rows < 1 ise ErrConfig | passed |
| TestUndo > art arda Undo her seferinde bir onceki hamleyi geri alir | passed |
| TestUndo > beraberlik hamlesini geri almak IsDraw i false yapar | passed |
| TestUndo > hamle yoksa ErrNothingToUndo | passed |
| TestUndo > kazanan hamleyi geri alinca oyun yeniden acilir | passed |
| TestUndo > reddedilen hamle geri alma gecmisine girmez | passed |
| TestUndo > son hamleyi geri alir, tahta ve sira eski haline doner | passed |
| TestValidMoves > bos tahtada tum sutunlar artan sirada | passed |
| TestValidMoves > dolu sutun listede yok | passed |
| TestValidMoves > oyun bitince bos | passed |
| TestWinner > asagidan yukariya capraz kazanir | passed |
| TestWinner > dikey connect tas kazanir | passed |
| TestWinner > ikinci oyuncu kazaninca 2 doner | passed |
| TestWinner > kazanan yokken 0 doner | passed |
| TestWinner > oyun bittikten sonra Drop ErrGameOver | passed |
| TestWinner > yatay connect tas kazanir | passed |
| TestWinner > yukaridan asagiya capraz kazanir | passed |
