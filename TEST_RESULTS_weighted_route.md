# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsf0195eea6ffe).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 12 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestWeightedRoute > AddRoad maliyet 0 kabul eder ve yol 0 maliyetle kullanilir | passed |
| TestWeightedRoute > AddRoad negatif maliyette ErrNegativeCost dondurur | passed |
| TestWeightedRoute > Ayni yol tekrar eklenirse en kucuk maliyet gecerli olur | passed |
| TestWeightedRoute > Cheapest en dusuk toplam maliyeti ve o yolun dugum dizisini dondurur | passed |
| TestWeightedRoute > Esit maliyet ve duraklamada sozluk sirasinda en kucuk yol secilir | passed |
| TestWeightedRoute > Esit maliyette daha az duraklı (ara dugumu az) yol secilir | passed |
| TestWeightedRoute > NewNetwork yeni bir ag dondurur; dugumu olmadigi icin Cheapest ErrUnknownNode verir | passed |
| TestWeightedRoute > Yol yonludur: a->b yolu icin Cheapest(b, a) ErrNoRoute verir | passed |
| TestWeightedRoute > from dugumu yoksa Cheapest ErrUnknownNode dondurur | passed |
| TestWeightedRoute > from esit to ise maliyet 0 ve yol []string{from} dondurur | passed |
| TestWeightedRoute > to dugumu yoksa Cheapest ErrUnknownNode dondurur | passed |
| TestWeightedRoute > to dugumune ulasilamiyorsa Cheapest ErrNoRoute dondurur | passed |
