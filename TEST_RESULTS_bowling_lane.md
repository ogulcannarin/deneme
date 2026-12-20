# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `bowling_lane_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsda0240169ce9).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 41 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestCurrent > Current devam eden turda kaçıncı atış olduğunu 1'den başlayarak verir | passed |
| TestErrors > Roll geçersiz labutta ErrPins sentineli verir ve ErrFinished ile eşleşmez | passed |
| TestFinished > bitmiş oyunda Roll ErrFinished hatası verir ve durum değişmez | passed |
| TestFinished > oyun bitene kadar Finished false döner, son atıştan sonra true olur | passed |
| TestFinished > oyun bitince Current boş ad, 0, 0 döndürür | passed |
| TestFrameRules > 1-9. turda ikinci atış ayakta kalan labut sayısını aşamaz; tam kalan sayı kabul edilir ve sonraki tur 1 | passed |
| TestFrameRules > 10. turda ilk atış strike ise üçüncü atış hakkı doğar | passed |
| TestFrameRules > 10. turda ilk iki atış toplamı 10 ise üçüncü atış hakkı doğar | passed |
| TestFrameRules > 10. turda strike sonrası ikinci atış strike ise ayakta 10 labut olur ve üçüncü atış yapılır | passed |
| TestFrameRules > 10. turda strike sonrası üçüncü atış ayakta kalan labut sayısını aşamaz | passed |
| TestFrames > Frames başlanmamış oyuncu için hata vermeden boş liste döndürür | passed |
| TestFrames > Frames bilinmeyen oyuncu için ErrPlayer hatası verir | passed |
| TestFrames > Frames her oyuncu için yalnız kendi turlarını verir | passed |
| TestFrames > Frames yalnız başlanan turları verir; devam eden tur hazır değildir ve Total 0'dır | passed |
| TestLeaders > Leaders başlangıçta tüm oyuncuları oyuncu sırasıyla verir | passed |
| TestLeaders > Leaders en yüksek son hazır Total'a sahip oyuncuları oyuncu sırasıyla verir | passed |
| TestLeaders > Leaders strike'ta henüz hazır olmayan turu saymaz | passed |
| TestLeaders > hazır turu olmayan oyuncunun puanı 0 sayılır | passed |
| TestPins > 0 devirme ve tüm ayakta labutların devrilmesi (10) kabul edilir | passed |
| TestPins > ErrPins hatası durumu değiştirmez | passed |
| TestPins > ayakta olan labut sayısından fazla atış ErrPins verir | passed |
| TestPins > negatif labut sayısı ErrPins verir | passed |
| TestScoring > 10. turun puanı yalnız kendi atışlarının toplamıdır | passed |
| TestScoring > açık turun puanı labut toplamıdır ve tur hazır olur | passed |
| TestScoring > bonus atışları aynı oyuncunun sonraki atışlarından alınır, başka oyuncunun atışlarından alınmaz | passed |
| TestScoring > on iki strike üst üste 300 puan eder | passed |
| TestScoring > spare bonusu gelmeden tur hazır değildir ve Total 0 olur | passed |
| TestScoring > spare'de sonraki bir atış o turun puanına eklenir | passed |
| TestScoring > strike bonusu tek atışla tamamlanmaz; tur hazır değildir | passed |
| TestScoring > strike sonrası iki atış o turun puanına eklenir | passed |
| TestScoring > örnek 3,4,6,4,10 atışları 7 ve 27 hazır turlarını, hazır olmayan üçüncü turu verir | passed |
| TestSetup > boş ad içeren liste ErrPlayer hatası verir | passed |
| TestSetup > boş oyuncu listesi ErrPlayer hatası verir | passed |
| TestSetup > kurulan salonda ilk sıra ilk oyuncuda, 1. tur ve 1. atıştadır | passed |
| TestSetup > tek oyunculu liste geçerli kabul edilir | passed |
| TestSetup > tekrar eden ad içeren liste ErrPlayer hatası verir | passed |
| TestTurnOrder > 1-9. turda iki atıştan sonra tur biter ve sıra sonraki oyuncuya geçer | passed |
| TestTurnOrder > 1-9. turda ilk atış 10 ise tur hemen biter ve sıra geçer | passed |
| TestTurnOrder > 10. turda ilk iki atış toplamı 10 değilse üçüncü atış hakkı doğmaz | passed |
| TestTurnOrder > oyun her oyuncunun 10 turu bitince sona erer | passed |
| TestTurnOrder > oyuncular listedeki sırayla birer tur oynar | passed |
