# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts4af76434c843).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 23 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| ShapeRegistry > Alanları eşit en büyük şekiller arasında largest önce eklenen şekli döndürür | passed |
| ShapeRegistry > Aynı adla ikinci şekil eklenirse RangeError fırlatır | passed |
| ShapeRegistry > Kayıt boşken largest undefined döndürür | passed |
| ShapeRegistry > Kayıt boşken totalArea 0 döndürür | passed |
| ShapeRegistry > Kayıttaki en büyük şekil kaldırılınca largest bir sonraki en büyüğü döndürür | passed |
| ShapeRegistry > add şekli kaydeder ve undefined döndürür | passed |
| ShapeRegistry > largest en büyük alanlı şekli döndürür | passed |
| ShapeRegistry > remove var olan adı kaldırır, true döndürür ve totalArea azalır | passed |
| ShapeRegistry > remove yoksa false döndürür ve kayıt değişmez | passed |
| ShapeRegistry > totalArea kayıtlı şekillerin alanlarının toplamını döndürür | passed |
| Şekil türleri > Boş ad ile Circle veya Rect oluşturulursa RangeError fırlatır | passed |
| Şekil türleri > Circle yarıçapı 0 iken RangeError fırlatır | passed |
| Şekil türleri > Circle yarıçapı 0.001 (sıfırın hemen üstü) kabul edilir ve alanı π * 0.001² değerindedir | passed |
| Şekil türleri > Circle yarıçapı negatifken RangeError fırlatır | passed |
| Şekil türleri > Circle.area() yarıçap 2 için 4π döndürür | passed |
| Şekil türleri > Circle.perimeter() yarıçap 3 için 6π döndürür | passed |
| Şekil türleri > Oluşturulan şeklin name özelliği verilen adı taşır | passed |
| Şekil türleri > Rect genişliği 0 iken RangeError fırlatır | passed |
| Şekil türleri > Rect genişliği negatifken RangeError fırlatır | passed |
| Şekil türleri > Rect yüksekliği 0 iken RangeError fırlatır | passed |
| Şekil türleri > Rect yüksekliği negatifken RangeError fırlatır | passed |
| Şekil türleri > Rect.area() genişlik 3, yükseklik 4 için 12 döndürür | passed |
| Şekil türleri > Rect.perimeter() genişlik 3, yükseklik 4 için 14 döndürür | passed |
