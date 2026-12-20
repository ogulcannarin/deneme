# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `flashcards.test.ts`, the acceptance suite the task owner approved before any code was written (tsf953707ff849).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 8 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| kart destesi > Bilinmediği işaretlenen kart, diğer kartlardan daha sık sorulur | passed |
| kart destesi > Bilinmediği işaretlenen kart, işaretlenmeden sonraki ilk iki soruda tekrar sorulur | passed |
| kart destesi > Bilinmediği işaretlenen kart, işaretlenmeden önceki sıklığından daha sık sorulur | passed |
| kart destesi > Kartlar birer birer sorulur: 1000 soruda eklenen her kart en az bir kez çıkar | passed |
| kart destesi > Rastgele kaynak verilmeden oluşturulan destede tek kart varken nextCard o kartı döndürür | passed |
| kart destesi > addCard her kart için sayısal bir id döndürür ve iki kartın id leri farklıdır | passed |
| kart destesi > nextCard her seferinde eklenmiş kartlardan birini döndürür | passed |
| kart destesi > nextCard, eklenen kartın id, front ve back alanlarını içeren bir nesne döndürür | passed |
