# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `api_gateway.test.ts`, the acceptance suite the task owner approved before any code was written (tsfc9695b20ec0).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 49 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| addStock sonrası getStock eklenen miktarı verir | passed |
| aynı e-posta ile ikinci kayıt Error fırlatır | passed |
| aynı idempotencyKey farklı içerikle gelirse orijinal sipariş değişmeden döner, hata fırlatılmaz | passed |
| aynı idempotencyKey ile tekrar gelen istek ikinci sipariş oluşturmaz ve stoğu tekrar düşürmez | passed |
| aynı mesaj tekrar teslim edildiğinde sipariş, stok ve ödeme bir kez işlenir | passed |
| aynı orderId ile iki kez reserve stoğu yalnız bir kez düşürür | passed |
| aynı orderId için charge tekrarlanırsa ikinci bir ödeme oluşmaz | passed |
| başarılı sipariş confirmed olur, toplam fiyatı ve paymentId değerini taşır | passed |
| başarılı siparişte sipariş, stok ve ödeme verileri birbiriyle tutarlıdır | passed |
| bildirimler userId ile filtrelenerek listelenir | passed |
| bilinmeyen orderId ile get Error fırlatır | passed |
| bilinmeyen productId ile update Error fırlatır | passed |
| bilinmeyen ürünün getStock çağrısı Error fırlatır | passed |
| cancelled sipariş tekrar iptal edilemez ve Error fırlatır | passed |
| confirmed sipariş iptal edilir, ödenmişse iade yapılır ve stok geri gelir | passed |
| doğru şifreyle login, kayıtta dönen userId değerini döndürür | passed |
| eşzamanlı ardışık iki siparişte stok negatife düşmez ve ikinci sipariş Error alır | passed |
| gateway bilinmeyen route için Error fırlatır | passed |
| gateway orders.create isteğini sipariş servisine yönlendirir | passed |
| gateway users.register isteğini kullanıcı servisine yönlendirir ve userId döner | passed |
| iptal işlemi order_cancelled bildirimi ve denetim kaydı oluşturur | passed |
| kayıt işlemi kullanıcıya bir userId döndürür | passed |
| list tüm ürünleri dizi olarak döndürür | passed |
| miktarı 0 olan kalem RangeError fırlatır, miktarı 1 kabul edilir | passed |
| negatif fiyatla ürün oluşturulunca RangeError fırlatır | passed |
| onaylanan sipariş outbox olayını yazar; olay flush ile yayınlanana kadar queue ye gitmez | passed |
| outbox yayını iki kez başarısız olsa da üçüncü denemede yayınlanır ve flush 1 döner | passed |
| outbox üç denemede de başarısız olursa Error fırlatır ve olay bekleyen kalır | passed |
| queue en az bir kez teslim eder; redeliver handler ı aynı messageId ile tekrar çağırır | passed |
| refund status refunded döner ve iade sayısını artırır | passed |
| release rezervasyonu geri verir ve iki kez release stoğu yalnız bir kez artırır | passed |
| rezervasyon tam stok kadar olduğunda kabul edilir ve stok sıfıra düşer | passed |
| setPrice fiyatı günceller ve list yeni fiyatı gösterir | passed |
| setPrice negatif fiyatla RangeError fırlatır | passed |
| stoktan fazla rezervasyon Error fırlatır ve stok değişmez | passed |
| sıfır veya negatif tutarla charge RangeError fırlatır | passed |
| update ile items değiştirilemez, Error fırlatılır ve items aynı kalır | passed |
| update note alanını günceller | passed |
| update ürün adını günceller | passed |
| yanlış şifreyle login Error fırlatır | passed |
| yetersiz stokta create Error fırlatır ve stok değişmez | passed |
| ödeme başarısızsa payment_failed ve order_cancelled bildirimleri ile denetim kayıtları oluşur | passed |
| ödeme başarısızsa sipariş cancelled olarak saklanır ve stok rezervasyonu serbest kalır | passed |
| ödeme fonksiyonu false dönerse charge failed döner | passed |
| ödeme fonksiyonu verilmezse charge success döner | passed |
| ödeme servisi 3 denemede de kullanılamazsa sipariş iptal edilir, stok geri gelir ve Error fırlatılır | passed |
| ödeme servisi iki kez kullanılamaz sonra çalışırsa sipariş onaylanır (üçüncü deneme) | passed |
| ödeme sırasında servis kapanırsa create hata fırlatır; yeniden başlatılan servis resume ile siparişi tamamlar | passed |
| ürün oluşturulunca productId, name ve price alanları döner | passed |
