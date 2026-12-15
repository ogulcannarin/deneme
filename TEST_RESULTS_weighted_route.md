# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts437f170a9ef4).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 18 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestCheapest > Ayni yol once 2 sonra 5 eklenirse yine en kucuk maliyet 2 gecerlidir | passed |
| TestCheapest > Ayni yol tekrar eklenirse en kucuk maliyet gecerlidir: 5, 2, 7 eklenince Cheapest 2 verir | passed |
| TestCheapest > Bilinmeyen baslangic dugumu ErrUnknownNode verir | passed |
| TestCheapest > Bilinmeyen hedef dugumu ErrUnknownNode verir | passed |
| TestCheapest > Dusuk toplam maliyet tercih edilir: a-c 10 yerine a-b-c toplam 2 ise (2, [a b c]) | passed |
| TestCheapest > Esit maliyet ve durak sayisinda sozluk sirasinda kucuk yol secilir: [a b d], [a c d] yerine | passed |
| TestCheapest > Esit maliyette daha az duraklı yol secilir: a-c 2 dogrudan, a-b-c toplam 2 ise [a c] | passed |
| TestCheapest > Sifir maliyetli yollarda toplam 0 ve yol [a b c] doner | passed |
| TestCheapest > Toplam maliyet ve yol dugum adlarinin dilimi olarak doner: a-b 2, b-c 3 icin (5, [a b c]) | passed |
| TestCheapest > Ulasilamayan hedef ErrNoRoute verir | passed |
| TestCheapest > from esit to ve dugum agda varsa (0, [a], nil) doner | passed |
| TestCheapest > from esit to ve dugum agda yoksa ErrUnknownNode verir | passed |
| TestNetwork > AddRoad gecerli bir yol icin nil dondurur | passed |
| TestNetwork > AddRoad maliyet 0 iken kabul edilir ve nil dondurur | passed |
| TestNetwork > AddRoad negatif maliyette (-1) ErrNegativeCost dondurur | passed |
| TestNetwork > AddRoad un iki ucu bilinen dugum olur: a-b 4 eklenince Cheapest(a,b) hatasiz 4 ve [a b] dondurur | passed |
| TestNetwork > NewNetwork bos bir ag dondurur: Cheapest(a,b) dugum olmadigi icin ErrUnknownNode verir | passed |
| TestNetwork > Yol yonludur: a dan b ye yol varken b den a ya Cheapest ErrNoRoute verir | passed |
