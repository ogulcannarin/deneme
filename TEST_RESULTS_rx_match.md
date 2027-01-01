# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `rx_match.test.ts`, the acceptance suite the task owner approved before any code was written (ts72a3b9adf976).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 64 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| (a+)+b deseni 5000 a karakteri içeren metinde null döndürür (üstel süre yok) | passed |
| Atomlara (^, $, kelime sınırı) niceleyici uygulanırsa PatternError fırlatır | passed |
| Aynı başlangıçta önce soldaki seçenek denenir; açgözlü niceleyici önce çok tekrarı dener | passed |
| Aynı grup adının iki kez kullanılması PatternError fırlatır | passed |
| Bilinmeyen harf ya da rakam kaçışı PatternError fırlatır | passed |
| Boş desen ab metninde üç boş eşleşme verir (konum 0, 1 ve 2) | passed |
| Boş karakter kümesi [] PatternError fırlatır | passed |
| Boşluk sınıfı (s) boşluk, sekme, satır sonu, satır başı, form besleme ve dikey sekmeyi kapsar; S diğerlerini | passed |
| Desen sonunda tek ters eğik çizgi PatternError fırlatır | passed |
| Eşleşmeyen yakalayan grup groups içinde null, eşleşmeyen adlı grup named içinde null olur | passed |
| Geçerli niceleyici biçiminde olmayan { düz karakterdir: a{,2}, a{x} ve a{1 kendileri gibi eşleşir | passed |
| Geçersiz desen PatternError (Error alt sınıfı) fırlatır ve position 0 ile desen uzunluğu arasındadır | passed |
| Geçersiz desenle new Pattern PatternError fırlatır | passed |
| Kapanmamış karakter kümesi [abc] PatternError fırlatır | passed |
| Kapanmamış ya da fazladan parantez (a, (?:a, a)) PatternError fırlatır | passed |
| Kelime sınıfı (w) ASCII harf, rakam ve alt çizgiyi kapsar; W kalan karakterleri kapsar | passed |
| Kelime sınırları yalnız ASCII harf, rakam ve alt çizgiyi kelime karakteri sayar | passed |
| Kelime sınırı (b) sınır noktasında, sınır olmayan (B) yerde eşleşir | passed |
| Köşeli parantez kümesi ve aralık [a-z] doğru karakteri bulur | passed |
| Match alanları: index ve end UTF-16 ofsetleri, text eşleşen metin, groups ve named değerleri doğru doldurur | passed |
| Niceleyiciler *, +, ?, {n}, {n,} ve {n,m} doğru sayıda tekrar eder | passed |
| Nokta her karakterle eşleşir ama satır sonu ile eşleşmez; düz karakterler metinde bulunur | passed |
| Noktalama önündeki ters eğik çizgi o karakteri değişmez biçimde eşleştirir | passed |
| Olumsuz küme [^ab] listelenmeyen ilk karakteri bulur | passed |
| Rakam sınıfı (d) yalnız ASCII rakamlarını ayırır; D kalan karakterleri alır | passed |
| Sekme, satır sonu ve satır başı kaçışları ilgili karakterleri eşleştirir | passed |
| Seçenekler soldan sağa denenir; (a|ab)(c|bcd)(d*) abcd üzerinde groups a, bcd, boş metin verir | passed |
| Tekrar edecek bir şeyi olmayan niceleyici (*a, a**, (|*)) PatternError fırlatır | passed |
| Tekrarlanan bir grup groups içinde son turdaki değeri verir | passed |
| Tembel niceleyiciler (*?, +?, ??, {n,m}?) en az tekrarı tercih eder | passed |
| Ters aralık [z-a] PatternError fırlatır; [a-a] tek karakterlik aralık olarak kabul edilir | passed |
| Yakalayan grup (...) yakalar, (?:...) yakalamaz, (?<ad>...) adlı yakalar | passed |
| Yüzey çiftli karakter iki UTF-16 birimi sayılır; sonraki b karakteri index 2 ve end 3 alır | passed |
| ^ yalnız metnin başında, $ yalnız metnin sonunda eşleşir | passed |
| ^, $ ve kelime sınırı bütün metne göre değerlendirilir; from değerine göre değil | passed |
| exec from negatif, tam sayı değil ya da metin uzunluğundan büyükse RangeError fırlatır | passed |
| exec from tam metin uzunluğuna eşitken kabul edilir ve sonda boş eşleşme döndürür | passed |
| exec from verilmezse 0 konumundan başlar; verilirse o konumdan arar | passed |
| expand başka dolar kodlarını aynen bırakır; $0 grup değil, sabit $0 metnidir | passed |
| expand grup numarasını, adlı grubu ve tüm eşleşmeyi doğru yerleştirir: $1, $<ad>, $& | passed |
| expand iki dolar işaretini tek dolar yapar; $$1 metni $1 olur | passed |
| expand iki haneli grup numarasını o grup varsa okur, yoksa tek haneli okur | passed |
| expand katılmayan grubu boş metin yapar | passed |
| expand olmayan grup numarası ya da adı için PatternError fırlatır; position şablondaki $ yeridir | passed |
| findAll boş eşleşmeden sonra bir karakter ilerler; a* için baa metninde konumlar 0-0, 1-3, 3-3 olur | passed |
| findAll önceki eşleşmenin bittiği yerdeki boş eşleşmeyi sayar; a* için aab metninde 0-2, 2-2, 3-3 olur | passed |
| findAll üst üste binmeyen eşleşmeleri soldan sağa döndürür | passed |
| karakter kümesi içinde rakam sınıfı ile alt çizgi ve olumsuz boşluk sınıfı çalışır | passed |
| n > m ya da 1000 üstü sayı içeren {n,m} PatternError fırlatır; a{1000} ve a{1,1000} kabul edilir | passed |
| parse geçerli bir deseni hata fırlatmadan ağaca çevirir ve run a(b|c)+ deseninin xabcb içinde abcb bulmasını sağlar | passed |
| replace boş eşleşmelerde de çalışır: x* deseni ab metninde -a-b- üretir | passed |
| replace fonksiyona eşleşme nesnesini verir; eşleşme konumları 1, 3, 4 ve sonuç ab olur | passed |
| replace fonksiyonun döndürdüğü metni $ genişletmeden olduğu gibi ekler | passed |
| replace her findAll eşleşmesini metin şablonuyla değiştirir | passed |
| replace metin şablonunu expand kurallarıyla genişletir ($&, $1, $$, $<ad>) | passed |
| replace şablonundaki geçersiz $ kodu yalnız eşleşme genişletilirken PatternError fırlatır; eşleşme yoksa hata yoktur | passed |
| run doğrudan derlenmiş programda x|xy desenini xy üzerinde x olarak bulur | passed |
| run ile from ve sonrasında başlayan en soldaki eşleşme bulunur | passed |
| split baştaki ayırıcıdan sonra boş ilk parça üretir: virgül ile ,a metni boş metin ve a parçalarına ayrılır | passed |
| split boş eşleşmelerle bölmez; eşleşme yoksa metnin tamamını tek parça olarak döndürür | passed |
| split findAll eşleşmeleri arasındaki parçaları döndürür | passed |
| split yakalanan grupların değerlerini parçalara eklemez | passed |
| test metnin herhangi bir yerinde eşleşme varsa true, yoksa false döndürür | passed |
| Çakışan gruplarda açgözlü ve tembel niceleyiciler tekrar sayılarını sırayla seçer | passed |
