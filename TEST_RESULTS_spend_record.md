# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `spend_record.test.ts`, the acceptance suite the task owner approved before any code was written (tse4045fc54b04).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 65 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| Spend > NotFoundError, Error sınıfından türetilmiş dışa aktarılmış bir sınıftır | passed |
| Spend > category boşsa veya a-z dışında karakter içeriyorsa RangeError fırlatır | passed |
| Spend > category yalnız küçük a-z harflerinden oluşan boş olmayan metinleri kabul eder | passed |
| Spend > cents 1 kabul edilir; 0, -5 ve 2.5 RangeError fırlatır | passed |
| Spend > day YYYY-AA-GG biçimindeki geçerli tarihleri kabul eder (ay 01-12, gün 01-31, takvim denetimi yok) | passed |
| Spend > day ayı 00 veya 13, günü 00 veya 32 ya da biçimi YYYY-AA-GG dışındaysa RangeError fırlatır | passed |
| Spend > day yılı dört haneli değilse RangeError fırlatır | passed |
| Spend > id 1 kabul edilir; id 0 ve 1.5 RangeError fırlatır | passed |
| Spend > kurucu id, day, category ve cents alanlarını aynı adlarla saklar | passed |
| Spend > kurucu note argümanını salt okunur note alanında aynen saklar | passed |
| Spend > note satır sonu CR içerirse RangeError fırlatır | passed |
| Spend > note satır sonu LF içerirse RangeError fırlatır | passed |
| Spend > note verilmezse beşinci argüman varsayılan olarak boş metin olur | passed |
| Spend > note virgül içerirse RangeError fırlatır | passed |
| Spend > note virgül ve satır sonu içermeyen metinleri, boş metin dahil, kabul eder | passed |
| SpendRepo > add aynı id ile ikinci bir kaydı RangeError ile reddeder | passed |
| SpendRepo > add farklı id li kayıtları saklar ve all bunları döndürür | passed |
| SpendRepo > all kayıtları day sırasına göre, eşitlikte id artan sırada döndürür | passed |
| SpendRepo > boş depo için toCsv yalnızca başlık satırını döndürür | passed |
| SpendRepo > fromCsv aynı id iki kez geçerse RangeError fırlatır | passed |
| SpendRepo > fromCsv başlık tam olarak id,day,category,cents değilse RangeError fırlatır | passed |
| SpendRepo > fromCsv beşinci alanı note olarak okur | passed |
| SpendRepo > fromCsv boş not alanını note için boş metin yapar | passed |
| SpendRepo > fromCsv eski 4 sütunlu başlığı id,day,category,cents RangeError ile reddeder | passed |
| SpendRepo > fromCsv geçersiz bir kaydı (kötü gün, kötü kategori, id 0, cents 0) RangeError ile reddeder | passed |
| SpendRepo > fromCsv id veya cents tam sayı değilse RangeError fırlatır | passed |
| SpendRepo > fromCsv tam olarak id,day,category,cents,note başlığını kabul eder ve yalnız başlık içeren metinden boş depo | passed |
| SpendRepo > fromCsv toCsv çıktısını aynı kayıtlara geri okur | passed |
| SpendRepo > fromCsv veri satırında tam 5 alan yoksa RangeError fırlatır | passed |
| SpendRepo > remove olmayan id için NotFoundError fırlatır | passed |
| SpendRepo > remove var olan kaydı siler; all sonrasında onu içermez | passed |
| SpendRepo > toCsv dolu notu satırın beşinci ve son alanı olarak yazar | passed |
| SpendRepo > toCsv her veri satırını id,day,category,cents,note biçiminde yazar ve boş notun son alanı boş kalır | passed |
| SpendRepo > toCsv ilk satırı tam olarak id,day,category,cents,note yapar, kayıtları id sırasıyla NL ile birleştirir ve s | passed |
| SpendRepo > toCsv sonra fromCsv, notlarıyla birlikte aynı kayıtları geri okur | passed |
| SpendService > SpendService kurucusu verilen depoyu herkese açık repo alanında tutar | passed |
| SpendService > byCategory ay biçimi geçersizse (ör. 2024-13, 2024-1) RangeError fırlatır | passed |
| SpendService > byCategory ay kategori toplamlarını döndürür; o ayda harcaması olmayan kategori yer almaz | passed |
| SpendService > byCategory o ayda hiç harcama yoksa boş nesne döndürür | passed |
| SpendService > largest n 0 için boş dizi döndürür; n 0 dan küçükse RangeError fırlatır | passed |
| SpendService > largest n harcamayı cents azalan, eşitlikte id artan sırada döndürür | passed |
| SpendService > monthTotal ay biçimi YYYY-AA dışındaysa RangeError fırlatır | passed |
| SpendService > monthTotal ay içindeki kayıtların cents toplamını, ay boşsa 0 döndürür | passed |
| SpendService > monthTotal ay kısmı 01-12 dışındaysa RangeError fırlatır; 01 ve 12 kabul edilir | passed |
| SpendService > record boş depoda id 1 olan kaydı oluşturup depoya ekler ve döndürür | passed |
| SpendService > record dördüncü argüman note yu yeni kayda geçirir ve depoya o notla ekler | passed |
| SpendService > record note verilmezse not alanını boş metin yapar | passed |
| SpendService > record virgül içeren note için RangeError fırlatır ve depoya kayıt eklemez | passed |
| SpendService > record yeni id yi mevcut en büyük id + 1 yapar | passed |
| SpendService bütçe > birden fazla aşan kategori kategori adına göre artan sırada, her biri kendi bütçesine göre listelen | passed |
| SpendService bütçe > bütçe bir kez konduktan sonra sonraki herhangi bir ayda da aynı aylık tutarla uygulanır | passed |
| SpendService bütçe > bütçe konduktan sonra o aya yapılan yeni bir harcama da overBudget a yansır | passed |
| SpendService bütçe > bütçe konulmadan önceki aylar da dahil her aya uygulanır: 2025-03 harcaması 7000, bütçe 5000 ise 20 | passed |
| SpendService bütçe > bütçeler yalnızca bellekte tutulur: fromCsv ile geri okunan depoyla kurulan yeni SpendService bütçe | passed |
| SpendService bütçe > harcama bütçenin altındaysa kategori overBudget listesinde yer almaz | passed |
| SpendService bütçe > harcama bütçeye tam eşitse kategori overBudget listesinde yer almaz | passed |
| SpendService bütçe > harcama bütçeyi bir kuruş aşarsa kategori listelenir ve overCents 1 olur | passed |
| SpendService bütçe > hiç bütçe konulmamışsa overBudget boş dizi döndürür | passed |
| SpendService bütçe > o ayda harcaması olmayan bütçeli kategori overBudget listesinde yer almaz | passed |
| SpendService bütçe > overBudget ay biçimi geçersizse (2025-13, 2025-6, 2025-00) RangeError fırlatır | passed |
| SpendService bütçe > overBudget geçerli 2025-12 ayı için hata vermeden sonuç döndürür | passed |
| SpendService bütçe > overBudget yalnızca istenen ayın harcamasına bakar; başka aydaki harcama sayılmaz | passed |
| SpendService bütçe > setBudget ikinci kez çağrılırsa yalnızca son verilen tutar geçerli olur | passed |
| SpendService bütçe > setBudget ile konan aylık bütçeyi aşan kategori overBudget ile, aşım tutarıyla (harcama eksi bütçe) | passed |
| SpendService bütçe > toCsv bütçeleri yazmaz: bütçe konulmuş servisin depo CSV çıktısı bütçe konulmadan öncekiyle aynıdır | passed |
