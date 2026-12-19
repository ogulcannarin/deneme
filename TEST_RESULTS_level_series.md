# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `level_series_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsb7c76671a9c4).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 30 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestAdd > Add aralıktaki her ölçüme delta ekler ve aralık dışındakileri değiştirmez | passed |
| TestAdd > Add negatif delta ile ölçümleri azaltır | passed |
| TestAdd > Aynı aralığa üst üste Add çağrıları sonuçları birikerek birleştirir | passed |
| TestExamples > örnek: [5,3,8,3] üzerinde Add(1,2,4) sonrası seri [5,7,12,3] olur | passed |
| TestExamples > örnek: [5,3,8,3] üzerinde Min(0,3) değer 3 ve indeks 1 verir | passed |
| TestExamples > örnek: [5,7,12,3] üzerinde FirstBelow(0,5) 3 verir | passed |
| TestExamples > örnek: [5,7,12,3] üzerinde Sum(0,2) 24 verir | passed |
| TestFirstBelow > FirstBelow değeri limit'e eşit olan ölçümü atlar | passed |
| TestFirstBelow > FirstBelow from = Len-1 değerini geçerli kabul eder | passed |
| TestFirstBelow > FirstBelow geçersiz from için ErrRange döner: from < 0 veya from >= Len | passed |
| TestFirstBelow > FirstBelow hiçbir uygun ölçüm yoksa -1 ve nil hata döner | passed |
| TestFirstBelow > FirstBelow, Add sonrası güncel değerleri kullanır | passed |
| TestFirstBelow > FirstBelow, from ve sonrasında limit'ten kesin küçük ilk ölçümün indeksini döner | passed |
| TestLen > Len, seride tutulan ölçüm sayısını döner | passed |
| TestLen > NewSeries dilimi kopyalar; çağıran dilimi sonradan değiştirse seri etkilenmez | passed |
| TestLen > NewSeries verilen değerleri 0'dan başlayan indekslerle tutar | passed |
| TestLen > boş dilimle oluşturulan seri Len 0 döner | passed |
| TestMin > Min en küçük değeri ve o değerin aralıktaki en küçük indeksini döner | passed |
| TestMin > Min eşit en küçük değerler arasından aralıktaki en küçük indeksi seçer | passed |
| TestMin > Min negatif değerleri doğru karşılaştırır | passed |
| TestModel > rastgele karışık işlemler basit bir modelle aynı sonuçları verir | passed |
| TestPerformance > 200.000 ölçümlük seride 200.000 karışık işlem tamamlanır ve sonuçlar doğrudur | passed |
| TestRanges > Aralık uçları dahildir: [i,i] aralığı yalnızca i indeksindeki ölçümü kapsar | passed |
| TestRanges > Boş seride Add, Min, Sum ve FirstBelow her zaman ErrRange döner | passed |
| TestRanges > Dizi dışına çıkan uç (-1 veya Len) Add, Min ve Sum için ErrRange döner ve seri değişmez | passed |
| TestRanges > ErrRange nil olmayan bir hata değişkenidir ve errors.Is ile denetlenir | passed |
| TestRanges > Sınır değerler 0 ve Len-1 kabul edilir | passed |
| TestRanges > from > to olan aralık Add, Min ve Sum için ErrRange döner ve seri değişmez | passed |
| TestSum > Sum aralığın değerlerinin toplamını döner | passed |
| TestSum > Sum negatif değerlerle doğru toplar | passed |
