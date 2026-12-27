# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `net_graph_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts942ed2782d2b).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 38 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestComponents > AddEdge(a,a) düğüm oluşturmaz: Components boş kalır | passed |
| TestComponents > Components birbirine bağlı olmayan iki parçayı ayrı listeler: [[a b] [x y]] | passed |
| TestComponents > Components boş grafikte boş döner; bir kenar eklenince tek parça döner | passed |
| TestComponents > Components her düğümü tam bir parçada listeler ve parça sayısı sonucun uzunluğudur: 4 parça | passed |
| TestComponents > Components kenarı kaldırılmış bir düğümü tek adlık kendi parçası olarak listeler | passed |
| TestComponents > Components parçaları en küçük düğüm adına göre sıralar ve her parçanın adlarını alfabetik verir | passed |
| TestComponents > Components yönsüz bağlantıyı sayar: c-a kenarı ile a ve c aynı parçadadır | passed |
| TestComponents > Components zincirle bağlı düğümleri tek parçada alfabetik sırada listeler | passed |
| TestGraph > AddEdge eksik düğümleri otomatik ekler: sonrasında ShortestPath bu düğümler için ErrUnknownNode vermez | passed |
| TestGraph > AddEdge(a,a) hiçbir şey yapmaz: kenar eklenmez ve düğüm oluşturulmaz | passed |
| TestGraph > AddEdge(a,b) yönsüzdür: b, a'nın; a, b'nin komşusudur | passed |
| TestGraph > Neighbors bilinmeyen bir düğüm için boş dilim döndürür | passed |
| TestGraph > Neighbors komşuları alfabetik sırada döndürür | passed |
| TestGraph > NewGraph boş bir *Graph döndürür; herhangi bir düğümün komşusu yoktur | passed |
| TestReachable > Reachable boş grafikte herhangi bir from için ErrUnknownNode döndürür | passed |
| TestReachable > Reachable döngülerde from'u sonuca eklemez ve düğümleri yinelemez | passed |
| TestReachable > Reachable from'dan ulaşılabilen tüm düğümleri, from hariç, alfabetik sırada döndürür | passed |
| TestReachable > Reachable kopuk bileşenin düğümlerini içermez | passed |
| TestReachable > Reachable ulaşılabilir düğüm yoksa boş dilim ve nil hata döndürür | passed |
| TestReachable > Reachable çok adımlı yolları izler | passed |
| TestReachable > Reachable, RemoveEdge sonrası ulaşılabilirliği günceller | passed |
| TestReachable > Reachable, from grafta yoksa ErrUnknownNode döndürür | passed |
| TestReachable > Reachable, yalnızca self-loop eklenmiş (düğüm oluşmamış) from için ErrUnknownNode döndürür | passed |
| TestRemoveEdge > RemoveEdge argümanların sırası önemsizdir: RemoveEdge(b,a) a-b kenarını siler | passed |
| TestRemoveEdge > RemoveEdge boş grafikte paniklemez ve düğüm oluşturmaz | passed |
| TestRemoveEdge > RemoveEdge düğümleri silmez: kenar kaldırıldıktan sonra her iki uç düğüm de grafta kalır | passed |
| TestRemoveEdge > RemoveEdge grafta olmayan bir düğüm içeren kenar için hiçbir şey yapmaz ve düğüm oluşturmaz | passed |
| TestRemoveEdge > RemoveEdge var olmayan bir kenar için hiçbir şey yapmaz: mevcut kenarlar ve düğümler kalır | passed |
| TestRemoveEdge > RemoveEdge yalnızca hedef kenarı siler: diğer komşular kalır | passed |
| TestRemoveEdge > RemoveEdge(a,b) kenarı iki yönden de siler: a artık b'nin, b artık a'nın komşusu değildir | passed |
| TestShortestPath > ShortestPath aynı uzunlukta birden çok yol varsa sözlük sırasında en küçük olanı döndürür: [a b t] | passed |
| TestShortestPath > ShortestPath bağlantısız düğümler için ErrNoPath döndürür | passed |
| TestShortestPath > ShortestPath doğrudan kenarı olan iki düğüm için [a b] döndürür | passed |
| TestShortestPath > ShortestPath en az kenarlı yolu döndürür ve yol iki ucu da içerir | passed |
| TestShortestPath > ShortestPath from veya to bilinmiyorsa ErrUnknownNode döndürür | passed |
| TestShortestPath > ShortestPath from==to ve düğüm bilinmiyorsa ErrUnknownNode döndürür | passed |
| TestShortestPath > ShortestPath her adımda yalnızca en kısa yol üzerindeki komşular arasından en küçüğünü seçer: a-b çık | passed |
| TestShortestPath > ShortestPath(a,a), bilinen a düğümü için [a] döndürür | passed |
