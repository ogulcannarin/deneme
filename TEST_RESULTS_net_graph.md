# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `net_graph_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsa777dd3e41b2).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestGraph > AddEdge eksik düğümleri otomatik ekler: sonrasında ShortestPath bu düğümler için ErrUnknownNode vermez | passed |
| TestGraph > AddEdge(a,a) hiçbir şey yapmaz: kenar eklenmez ve düğüm oluşturulmaz | passed |
| TestGraph > AddEdge(a,b) yönsüzdür: b, a'nın; a, b'nin komşusudur | passed |
| TestGraph > Neighbors bilinmeyen bir düğüm için boş dilim döndürür | passed |
| TestGraph > Neighbors komşuları alfabetik sırada döndürür | passed |
| TestGraph > NewGraph boş bir *Graph döndürür; herhangi bir düğümün komşusu yoktur | passed |
| TestShortestPath > ShortestPath aynı uzunlukta birden çok yol varsa sözlük sırasında en küçük olanı döndürür: [a b t] | passed |
| TestShortestPath > ShortestPath bağlantısız düğümler için ErrNoPath döndürür | passed |
| TestShortestPath > ShortestPath doğrudan kenarı olan iki düğüm için [a b] döndürür | passed |
| TestShortestPath > ShortestPath en az kenarlı yolu döndürür ve yol iki ucu da içerir | passed |
| TestShortestPath > ShortestPath from veya to bilinmiyorsa ErrUnknownNode döndürür | passed |
| TestShortestPath > ShortestPath from==to ve düğüm bilinmiyorsa ErrUnknownNode döndürür | passed |
| TestShortestPath > ShortestPath her adımda yalnızca en kısa yol üzerindeki komşular arasından en küçüğünü seçer: a-b çık | passed |
| TestShortestPath > ShortestPath(a,a), bilinen a düğümü için [a] döndürür | passed |
