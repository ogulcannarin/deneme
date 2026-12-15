# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tse313b47cc734).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestGraph > AddEdge var olmayan düğümleri ekler ve komşuları okunabilir | passed |
| TestGraph > AddEdge(a, a) hiçbir kenar eklemez ve a düğümünü eklemez | passed |
| TestGraph > AddEdge(a, b) kenarı iki yönde de kullanılabilir kılar: b, a'nın; a, b'nin komşusudur | passed |
| TestGraph > Birden çok en kısa yol varsa her adımda en küçük komşu seçilir: [a b d] | passed |
| TestGraph > Kenar sayısı alfabetik sıradan önce gelir: en kısa yol [a c d] | passed |
| TestGraph > Neighbors komşuları alfabetik sırada döndürür | passed |
| TestGraph > Neighbors var olmayan düğüm için boş dilim döndürür | passed |
| TestGraph > NewGraph boş bir grafik döndürür; boş grafikte ShortestPath ErrUnknownNode verir | passed |
| TestGraph > ShortestPath en az kenarlı yolu uçlarıyla birlikte döndürür | passed |
| TestGraph > ShortestPath iki bitişik düğüm için iki elemanlı yol döndürür | passed |
| TestGraph > Yol yoksa ErrNoPath döner | passed |
| TestGraph > from == to ve düğüm varsa []string{from} döner | passed |
| TestGraph > from düğümü yoksa ErrUnknownNode döner | passed |
| TestGraph > to düğümü yoksa ErrUnknownNode döner | passed |
