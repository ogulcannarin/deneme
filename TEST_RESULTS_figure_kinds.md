# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `figure_kinds.test.ts`, the acceptance suite the task owner approved before any code was written (ts4b3527a03cc7).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 37 passed, 0 failed.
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
| ShapeRegistry.byPerimeter > byPerimeter eşit çevrede şekilleri ekleniş sırasıyla döndürür | passed |
| ShapeRegistry.byPerimeter > byPerimeter kaldırılan şekli listeye koymaz | passed |
| ShapeRegistry.byPerimeter > byPerimeter kayıtlı şekilleri çevreye göre artan sırada adlarıyla döndürür | passed |
| Square > Square Shape türü olarak ShapeRegistry e eklenebilir | passed |
| Square > Square adını name üyesinde saklar | passed |
| Square > Square alanı kenar*kenar ve çevresi 4*kenar döndürür | passed |
| Square > Square boş adla RangeError fırlatır | passed |
| Square > Square en küçük pozitif kenar 0.001 kabul eder | passed |
| Square > Square kenarı 0 iken RangeError fırlatır | passed |
| Square > Square negatif kenarda RangeError fırlatır | passed |
