# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `word_search.test.ts`, the acceptance suite the task owner approved before any code was written (ts4ef3b824d7a0).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 15 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| findWord > aşağıdan yukarı ters yazılmış dikey kelimeyi bulur (ilk harf en altta) | passed |
| findWord > kelime birden fazla yerde varsa en küçük satır, sonra en küçük sütundaki başlangıcı döner | passed |
| findWord > kelime tabloda yoksa null döner | passed |
| findWord > köşedeki (sağ alt) yatay kelimeyi doğru konumla bulur | passed |
| findWord > satır sayısı ile sütun sayısı farklı tabloda dikey kelimeyi bulur | passed |
| findWord > sağ alttan sol üste doğru okunan çapraz kelimeyi bulur | passed |
| findWord > sağ alttan sol üste ters okunan çapraz kelimeyi bulur | passed |
| findWord > sağ üstten sol alta çapraz bir kelimeyi bulur | passed |
| findWord > sağdan sola ters yazılmış yatay kelimeyi bulur (ilk harf en sağda) | passed |
| findWord > sol altta biten çapraz (sağ üstten sol alta) kelimeyi bulur | passed |
| findWord > sol alttan sağ üste ters okunan (sağ üstten sol alta çapraz) kelimeyi bulur | passed |
| findWord > sol üstten sağ alta çapraz bir kelimeyi bulur | passed |
| findWord > soldan sağa yatay bir kelimenin ilk ve son harfinin konumunu [satır, sütun] olarak verir | passed |
| findWord > tablodan uzun kelime için null döner | passed |
| findWord > yukarıdan aşağı dikey bir kelimenin ilk ve son harfinin konumunu verir | passed |
