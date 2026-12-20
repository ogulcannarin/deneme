# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `board_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts9c49fb81cf6d).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 22 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestBoardZeroValue > Sıfır değerli Board boş 4x4 tahtadır: hiçbir hamle onu değiştirmez ve Spawn ilk hücreye bir karo ek | passed |
| TestGameOver > Boş hücresi olan tahtada Over false | passed |
| TestGameOver > Dama tahtası (2 ve 4 satranç deseni) dolu ve birleşme yoksa Over true | passed |
| TestGameOver > Dolu tahtada yalnızca dikey eşit komşu varsa Over false | passed |
| TestGameOver > Dolu tahtada yatay eşit komşu varsa Over false | passed |
| TestMove > Aşağı kaydırma: sütun [2,2,0,0] → alt hücrede 4, diğerleri 0 | passed |
| TestMove > Bir hamlede birleşen karo aynı hamlede yeniden birleşmez: [2,2,4,0] sola → [4,4,0,0], kazanç 4 | passed |
| TestMove > Birden çok satırda kazanç, satırlardaki birleşmelerin değerlerinin toplamıdır: 4 + 8 = 12 | passed |
| TestMove > Değişiklik yapmayan hamle moved=false, kazanç 0 ve tahtayı aynı bırakır | passed |
| TestMove > Geçersiz yön Direction(9) ErrInvalidDirection hatası verir, tahta değişmez | passed |
| TestMove > Sağa kaydırma: [0,2,0,4] → [0,0,2,4] | passed |
| TestMove > Sağa kaydırma: [2,2,2,2] → [0,0,4,4], kazanç 8 | passed |
| TestMove > Sola kaydırma: eşit iki karo birleşir, değer iki katına çıkar; [2,2,2,2] → [4,4,0,0] | passed |
| TestMove > Sola kaydırma: sayılar sola kayar, boşluklar kapanır ve sıra korunur | passed |
| TestMove > Yukarı kaydırma: sütun [2,0,2,0] → [4,0,0,0] | passed |
| TestMove > [2,0,2,0] sola → [4,0,0,0], kazanç 4 | passed |
| TestMove > [4,4,8,8] sola → [8,16,0,0], kazanç 24 | passed |
| TestSpawn > Boş hücre seçimi: Intn(boş hücre sayısı) değeri satır sırasıyla boş hücreler listesinin indeksidir | passed |
| TestSpawn > Dolu tahtada Spawn false döndürür, tahtayı değiştirmez ve rastgele kaynağı kullanmaz | passed |
| TestSpawn > Spawn boş hücreye 2 yerleştirir ve true döndürür (Intn(10) sonucu 1-9 ise değer 2) | passed |
| TestSpawn > Spawn değer 4 yerleştirir, Intn(10) sonucu 0 ise | passed |
| TestSpawn > Tahtada tek boş hücre varsa Spawn onu doldurur | passed |
