# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsb5f96a23e9e7).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestGraphCore > AddEdge eksik düğümleri otomatik ekler: yeni kenarın uçları arasında yol bulunur | passed |
| TestGraphCore > AddEdge(a, a) hiçbir düğüm veya kenar eklemez: a düğümü sonradan bilinmeyen sayılır | passed |
| TestGraphCore > AddEdge(a, b) yönsüz kenar ekler: her iki düğüm de diğerinin komşusudur | passed |
| TestGraphCore > Neighbors grafikte olmayan düğüm için boş dilim döndürür | passed |
| TestGraphCore > Neighbors komşuları alfabetik sırada döndürür | passed |
| TestGraphCore > NewGraph yeni boş bir yönsüz grafik döndürür; bilinmeyen düğümün komşuları boş dilimdir | passed |
| TestGraphPaths > Bağlı olmayan düğümler arasında ErrNoPath döner | passed |
| TestGraphPaths > Doğrudan kenarla bağlı iki düğüm için yol [a b] olur | passed |
| TestGraphPaths > Eşit uzunluklu yollar arasında sözlük sırasında en küçük olan seçilir: [a b d] | passed |
| TestGraphPaths > Her adımda alfabetik en küçük komşu seçilir: ShortestPath(a, e) [a b e] olur | passed |
| TestGraphPaths > Kenar sayısı az olan yol, daha uzun yola tercih edilir: ShortestPath(a, d) [a d] olur | passed |
| TestGraphPaths > Yön tersine çevrildiğinde de yol bulunur: ShortestPath(d, a) [d c b a] olur | passed |
| TestGraphPaths > Zincirde yol uçlar dahil tüm düğümleri sırayla içerir | passed |
| TestGraphPaths > from == to ve düğüm yoksa ErrUnknownNode döner | passed |
| TestGraphPaths > from grafikte yoksa ErrUnknownNode döner | passed |
| TestGraphPaths > from ve to aynı mevcut düğüm ise ShortestPath []string{from} döndürür | passed |
| TestGraphPaths > to grafikte yoksa ErrUnknownNode döner | passed |
