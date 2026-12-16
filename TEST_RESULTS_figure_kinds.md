# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `figure_kinds.test.ts`, the acceptance suite the task owner approved before any code was written (ts3793aef2cc74).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 27 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| Circle > Circle adını name üyesinde saklar | passed |
| Circle > Circle alanı pi*r^2 ve çevresi 2*pi*r döndürür | passed |
| Circle > Circle boş adla RangeError fırlatır | passed |
| Circle > Circle en küçük pozitif yarıçapı 0.001 kabul eder | passed |
| Circle > Circle negatif yarıçapta RangeError fırlatır | passed |
| Circle > Circle yarıçapı 0 iken RangeError fırlatır | passed |
| Rect > Rect adını name üyesinde saklar | passed |
| Rect > Rect alanı genişlik*yükseklik ve çevresi 2*(genişlik+yükseklik) döndürür | passed |
| Rect > Rect boş adla RangeError fırlatır | passed |
| Rect > Rect genişlik 0 veya negatifken RangeError fırlatır | passed |
| Rect > Rect yükseklik 0 veya negatifken RangeError fırlatır | passed |
| Rect > Yalnızca boşluktan oluşan ad geçerlidir ve hata fırlatmaz | passed |
| ShapeRegistry > Ad eşleşmesi büyük küçük harfe duyarlıdır A ve a ayrı şekillerdir | passed |
| ShapeRegistry > Aynı adlı ikinci şekil eklenirse RangeError fırlatır | passed |
| ShapeRegistry > Boş kayıt defterinde largest undefined döndürür | passed |
| ShapeRegistry > Boş kayıt defterinde totalArea 0 döndürür | passed |
| ShapeRegistry > Circle ve Rect Shape türü olarak kayıt defterine eklenebilir | passed |
| ShapeRegistry > Eklenen şeklin alanı totalArea değerine yansır | passed |
| ShapeRegistry > Hata veren add çağrısı mevcut kayıtları değiştirmez | passed |
| ShapeRegistry > Kaldırılan adla yeni şekil eklenebilir | passed |
| ShapeRegistry > largest en büyük alanlı şekli döndürür | passed |
| ShapeRegistry > largest eşit alanda önce eklenen şekli döndürür | passed |
| ShapeRegistry > remove ad eşleşmesinde büyük küçük harfe duyarlıdır | passed |
| ShapeRegistry > remove olmayan ad için false döndürür | passed |
| ShapeRegistry > remove sonrası totalArea kaldırılan şeklin alanını çıkarır | passed |
| ShapeRegistry > remove var olan adı kaldırır ve true döndürür | passed |
| ShapeRegistry > totalArea tüm kayıtlı şekillerin alanlarının toplamını döndürür | passed |
