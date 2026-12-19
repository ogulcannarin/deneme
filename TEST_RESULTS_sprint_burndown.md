# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `sprint_burndown_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts4522aabb01ab).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 39 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestAddStory > Bilinmeyen ID için Story sıfır değer ve false döndürür | passed |
| TestAddStory > Puan 0 ve 101 ErrPoints döndürür | passed |
| TestAddStory > Puan 1 ve 100 kabul edilir | passed |
| TestAddStory > Stories hikâyeleri eklenme sırasıyla döndürür | passed |
| TestAddStory > Tekrar eden ID ErrDuplicate döndürür ve ilk hikâye değişmez | passed |
| TestAddStory > Yeni hikâye todo durumunda ve DoneDay -1 ile eklenir | passed |
| TestBurndown > Done olan hikâye done olduğu günden sonra Burndown değerinden düşer | passed |
| TestBurndown > Gün sonu durumu o gün ve öncesindeki son harekete göre belirlenir | passed |
| TestBurndown > Hareket yokken her günün değeri toplam puandır ve uzunluk days olur | passed |
| TestBurndown > Hikâye yoksa Burndown uzunluğu days olan sıfırlardan oluşur | passed |
| TestBurndown > Yeniden açılan hikâye açıldığı günden itibaren yeniden sayılır | passed |
| TestCanMove > Aynı duruma geçiş (todo→todo, doing→doing, done→done) izinli değildir | passed |
| TestCanMove > Geçersiz durum değerleri içeren geçişler izinli değildir | passed |
| TestCanMove > todo ile done arasındaki doğrudan geçişler izinli değildir | passed |
| TestCanMove > todo→doing, doing→done, doing→todo ve done→doing geçişleri izinlidir | passed |
| TestIdeal > Hikâye yoksa Ideal tüm elemanları 0 olur | passed |
| TestIdeal > Ideal i. eleman toplam puan T ile (days-1-i) çarpımının (days-1) ile bölümüne eşittir | passed |
| TestIdeal > Ideal uzunluğu days olur ve hikâye durumları T'yi değiştirmez | passed |
| TestIdeal > days 1 için Ideal [0] döner | passed |
| TestMove > Aynı duruma hareket ErrTransition döndürür | passed |
| TestMove > Aynı gündeki hareketler kabul edilir | passed |
| TestMove > Bilinmeyen hikâye ErrUnknown döndürür | passed |
| TestMove > Geçersiz geçiş ErrTransition döndürür | passed |
| TestMove > Gün -1 ve days değeri ErrDay döndürür | passed |
| TestMove > Gün 0 ve days-1 kabul edilir | passed |
| TestMove > Gün kontrolü geçiş kontrolünden önce yapılır | passed |
| TestMove > Gün, kabul edilmiş önceki bir hareketin gününden küçükse ErrDay döner | passed |
| TestMove > Hedef geçerli üç durumdan biri değilse ErrTransition döner | passed |
| TestMove > Hikâye kontrolü gün ve geçiş kontrollerinden önce yapılır | passed |
| TestMove > Reddedilen hareket hiçbir şeyi değiştirmez | passed |
| TestMove > doing→todo hareketi durumu todo yapar ve DoneDay -1 kalır | passed |
| TestMove > done olunca DoneDay hareketin gününe eşit olur | passed |
| TestMove > done'dan doing'e dönünce DoneDay -1 olur | passed |
| TestMove > todo→doing hareketi durumu doing yapar ve DoneDay -1 kalır | passed |
| TestNewSprint > days 0 ve -1 için NewSprint ErrDay döndürür | passed |
| TestNewSprint > days 1 hatasız kabul edilir | passed |
| TestVelocity > Hiç hikâye yoksa Velocity 0 döner | passed |
| TestVelocity > Velocity done puanlarını gün sayısına böler | passed |
| TestVelocity > Yeniden açılan hikâye Velocity'ye dahil edilmez | passed |
