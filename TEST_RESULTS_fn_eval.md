# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `fn_eval.test.ts`, the acceptance suite the task owner approved before any code was written (tsf94fd350dc72).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 101 passed, 0 failed.
- Reviewer verdict: changes_requested (OPEN OBJECTION: it was not resolved; the task owner decided to deliver).
  - `fn_lexer.ts` line 88: A string that ends in a lone backslash at the end of the source is an unclosed string. The lexer reads `charAt(i + 1)` as '' and throws the escape error first. That error carries the backslash's position, not the line and column where the string opened, so the stated rule for unclosed strings is broken for this input. Case: tokenize('"ab' + '\\') (source `"ab\`) throws SyntaxFault with line 1, column 4; the opening quote is at line 1, column 1.

| Test | Result |
|---|---|
| degerlendirme (fn_eval ve fn_run) > && sol tarafı false ise sağ tarafı değerlendirmez | passed |
| degerlendirme (fn_eval ve fn_run) > && sol tarafı true ise sağ tarafı değerlendirir ve sıfıra bölme RunFault verir | passed |
| degerlendirme (fn_eval ve fn_run) > / sıfıra doğru keser: 7 / 2 değeri 3, (0 - 7) / 2 değeri -3 | passed |
| degerlendirme (fn_eval ve fn_run) > :: listenin başına eleman ekler: 1 :: [2, 3] değeri [1, 2, 3], 0 :: [] değeri [0] | passed |
| degerlendirme (fn_eval ve fn_run) > boş liste boş listeye eşittir: [] == [] true | passed |
| degerlendirme (fn_eval ve fn_run) > boş listede head RunFault fırlatır | passed |
| degerlendirme (fn_eval ve fn_run) > boş listede tail RunFault fırlatır | passed |
| degerlendirme (fn_eval ve fn_run) > evaluate ve format: 1 + 2 değeri 3, [1, 2] değeri [1, 2], [] değeri [] | passed |
| degerlendirme (fn_eval ve fn_run) > fonksiyon argümanı isteklidir: (fn x => 5) (1 / 0) RunFault verir | passed |
| degerlendirme (fn_eval ve fn_run) > fonksiyon değeri <fn> olarak, fonksiyon listesi [<fn>] olarak biçimlenir | passed |
| degerlendirme (fn_eval ve fn_run) > hazır fonksiyon çağrıları maxSteps a sayılmaz: maxSteps 0 iken length [1, 2, 3] sonu | passed |
| degerlendirme (fn_eval ve fn_run) > head ilk elemanı, tail kalanı, isEmpty boşluğu, length sayıyı verir | passed |
| degerlendirme (fn_eval ve fn_run) > if yalnız seçilen dalı değerlendirir | passed |
| degerlendirme (fn_eval ve fn_run) > iç içe listeler eleman eleman karşılaştırılır: [[1]] == [[1]] true | passed |
| degerlendirme (fn_eval ve fn_run) > içteki let dıştaki bağlamayı gölgeler: let x = 1 in let x = 2 in x değeri 2 | passed |
| degerlendirme (fn_eval ve fn_run) > kullanıcı fonksiyonu uygulaması maxSteps 0 ile RunFault verir: (fn x => x) 1 | passed |
| degerlendirme (fn_eval ve fn_run) > let bağlanan değeri isteklidir: let x = 1 / 0 in 5 RunFault verir | passed |
| degerlendirme (fn_eval ve fn_run) > let ile bağlı kimlik Int ve Bool için kullanılır: sonuç 1 | passed |
| degerlendirme (fn_eval ve fn_run) > let rec 10000 seviye derinlikte (kuyruk çağrısı olmayan) 1..10000 toplamını 50005000 | passed |
| degerlendirme (fn_eval ve fn_run) > let rec 10000 seviye derinlikte 10000 değerini verir | passed |
| degerlendirme (fn_eval ve fn_run) > let rec ile 5 faktöriyel 120 eder | passed |
| degerlendirme (fn_eval ve fn_run) > let rec liste üzerinde özyinelemeyle [1, 2, 3] toplamını 6 verir | passed |
| degerlendirme (fn_eval ve fn_run) > liste elemanları isteklidir: [1 / 0] RunFault verir | passed |
| degerlendirme (fn_eval ve fn_run) > listeler elemanları eşitse eşittir: [1, 2] == [1, 2] true, [1] == [2] false | passed |
| degerlendirme (fn_eval ve fn_run) > maxSteps 3 iken aynı program RunFault verir, dördüncü uygulama sınırı aşar | passed |
| degerlendirme (fn_eval ve fn_run) > maxSteps 4 iken üç seviyeli geri sayım çalışır ve 0 verir | passed |
| degerlendirme (fn_eval ve fn_run) > metindeki yeni satır kaçışı ve ters eğik çizgi kaçışı kaynak yazımıyla aynı biçimde  | passed |
| degerlendirme (fn_eval ve fn_run) > metindeki çift tırnak, önüne ters eğik çizgi konarak biçimlenir | passed |
| degerlendirme (fn_eval ve fn_run) > run bir metin programında String türünü ve tırnaklı sonucu verir | passed |
| degerlendirme (fn_eval ve fn_run) > run fn x => x için a -> a türünü ve <fn> değerini verir | passed |
| degerlendirme (fn_eval ve fn_run) > run ile let bağlı kimlik Bool ve String için kullanılır ve String türü verir | passed |
| degerlendirme (fn_eval ve fn_run) > run içinde söz dizimi hatası SyntaxFault verir: let x = in x | passed |
| degerlendirme (fn_eval ve fn_run) > run içinde tanımsız ad TypeFault verir: x | passed |
| degerlendirme (fn_eval ve fn_run) > run tür ve biçimlendirilmiş değeri verir: 1 + 2 için Int ve 3 | passed |
| degerlendirme (fn_eval ve fn_run) > show tam sayıyı metne çevirir: show 42 sonucu 42 metnidir, show (0 - 5) sonucu -5 me | passed |
| degerlendirme (fn_eval ve fn_run) > sıfıra bölme RunFault fırlatır | passed |
| degerlendirme (fn_eval ve fn_run) > tam sayı 42 olarak, 0 - 5 ise -5 olarak biçimlenir | passed |
| degerlendirme (fn_eval ve fn_run) > true ve false Bool değerleridir: 1 < 2 true, 2 == 3 false | passed |
| degerlendirme (fn_eval ve fn_run) > tür hatası varsa run hiç çalıştırmaz: (1 / 0) + true TypeFault verir, RunFault değil | passed |
| degerlendirme (fn_eval ve fn_run) > varsayılan maxSteps 1000000 iken 1000001 uygulamalı program RunFault verir | passed |
| degerlendirme (fn_eval ve fn_run) > || sol tarafı true ise sağ tarafı değerlendirmez | passed |
| oncelik ve calistirma > && , || den sıkıdır: false && true || true değeri true | passed |
| oncelik ve calistirma > * + den sıkıdır: 1 + 2 * 3 değeri 7 | passed |
| oncelik ve calistirma > - soldan birleşir: 7 - 2 - 1 değeri 4 | passed |
| oncelik ve calistirma > / ve * aynı seviyededir ve soldan birleşir: 10 / 3 * 3 değeri 9 | passed |
| oncelik ve calistirma > :: , + dan gevşektir: 1 + 1 :: [3] değeri [2, 3] ve türü List Int | passed |
| oncelik ve calistirma > :: sağdan birleşir: 1 :: 2 :: [] değeri [1, 2] | passed |
| oncelik ve calistirma > == , && den sıkıdır: 1 == 1 && 2 < 3 değeri true | passed |
| oncelik ve calistirma > ad _ ile başlayabilir ve rakam içerebilir: let _a1 = 2 in _a1 * 3 değeri 6 | passed |
| oncelik ve calistirma > fn gövdesi mümkün olduğunca sağa uzanır: let f = fn x => x + 1 in f 2 değeri 3 | passed |
| oncelik ve calistirma > if else dalı sağa uzanır: if false then 1 else 2 + 3 değeri 5 | passed |
| oncelik ve calistirma > iki ++ işleci ve show uygulaması doğru birleşir: metin ++ show 1 ++ metin, sonuç a1b | passed |
| oncelik ve calistirma > let gövdesi sağa uzanır: let x = 1 in x + 1 değeri 2 | passed |
| oncelik ve calistirma > metnin içindeki # yorum değildir ve metnin parçasıdır | passed |
| oncelik ve calistirma > parantez ifadeyi gruplar: (1 + 2) * 3 değeri 9 | passed |
| oncelik ve calistirma > run yorum içeren programı doğru çalıştırır: satır sonuna kadar süren yorumdan sonra 1 + 2 değeri | passed |
| oncelik ve calistirma > uygulama + dan sıkıdır: head [5, 6] + 1 değeri 6 | passed |
| oncelik ve calistirma > uygulama soldan birleşir: let f = fn a => fn b => a - b in f 10 3 değeri 7 | passed |
| soz dizimi (fn_parser) > a < b < c SyntaxFault fırlatır | passed |
| soz dizimi (fn_parser) > boş program SyntaxFault fırlatır | passed |
| soz dizimi (fn_parser) > in anahtar sözcüğü olmayan let SyntaxFault fırlatır | passed |
| soz dizimi (fn_parser) > kapanmayan parantez SyntaxFault fırlatır: (1 + 2 | passed |
| soz dizimi (fn_parser) > sonunda işleç bulunan program SyntaxFault fırlatır: 1 + | passed |
| soz dizimi (fn_parser) > tam ifadeden sonra artan girdi SyntaxFault fırlatır: 1 ) | passed |
| soz dizimi (fn_parser) > yan yana iki değer uygulama sayılır: 1 2 bir SyntaxFault değil TypeFault verir | passed |
| sozcuk cozumleme (fn_lexer) > # yorumu satır sonuna kadar sürer ve atlanır | passed |
| sozcuk cozumleme (fn_lexer) > kapanmamış metin SyntaxFault fırlatır | passed |
| sozcuk cozumleme (fn_lexer) > kapanmamış metnin SyntaxFault hatası metnin açıldığı satır ve sütunu taşır | passed |
| sozcuk cozumleme (fn_lexer) > kaynağın ilk token satır 1 ve sütun 1 konumundadır | passed |
| sozcuk cozumleme (fn_lexer) > tanınmayan bir karakter tokenize içinde SyntaxFault fırlatır | passed |
| sozcuk cozumleme (fn_lexer) > tanınmayan karakterin SyntaxFault hatası satır 2 ve sütun 3 bilgisini taşır | passed |
| sozcuk cozumleme (fn_lexer) > tokenize, isimlerin ve sayıların metnini kaynak sırasıyla verir | passed |
| sozcuk cozumleme (fn_lexer) > tokenize, işleçleri (+, *, ++, ::) kendi metinleriyle verir | passed |
| sozcuk cozumleme (fn_lexer) > yeni satırdan sonraki token satır 2 ve sütun 3 alır, satır ve sütun 1den sayılır | passed |
| tur (fn_types) > Bool üzerinde < TypeFault verir: true < 1 | passed |
| tur (fn_types) > dalları farklı türde olan if TypeFault verir: if true then 1 else metin | passed |
| tur (fn_types) > derinlemesine tekrar eden değişken ilk göründüğü sırayla adlanır: fn f => fn x => f (f x) türü (a -> a) | passed |
| tur (fn_types) > dış fn parametresinin türü genelleştirilmez: fn f => let g = fn y => f y in if g true then g 1 == 1 els | passed |
| tur (fn_types) > elemanı farklı türde olan :: TypeFault verir: 1 :: [true] | passed |
| tur (fn_types) > fn x => fn y => x türü a -> b -> a | passed |
| tur (fn_types) > fn x => x + 1 türü Int -> Int | passed |
| tur (fn_types) > fonksiyon listeleri arasında == TypeFault verir: [fn x => x] == [] | passed |
| tur (fn_types) > fonksiyon listesi parantezle yazılır: [fn x => x + 1] türü List (Int -> Int) | passed |
| tur (fn_types) > hazır fonksiyonların türleri: head [1] Int, tail [1, 2] List Int, isEmpty [] Bool, length [1] Int, show | passed |
| tur (fn_types) > iki fonksiyon arasında == TypeFault verir: (fn x => x) == (fn x => x) | passed |
| tur (fn_types) > iç içe liste parantezle yazılır: [[1], []] türü List (List Int) | passed |
| tur (fn_types) > kimlik fn x => x türü a -> a | passed |
| tur (fn_types) > koşulu Bool olmayan if TypeFault verir: if 1 then 2 else 3 | passed |
| tur (fn_types) > length metne uygulanınca TypeFault verir | passed |
| tur (fn_types) > let ile bağlı ad farklı kullanımlarda farklı türde olabilir: let id = fn x => x in if id true then id 1 | passed |
| tur (fn_types) > liste [1, 2] türü List Int, boş liste [] türü List a | passed |
| tur (fn_types) > parametresi fonksiyon olan fn parantezli yazılır: fn f => f (f 1) türü (Int -> Int) -> Int | passed |
| tur (fn_types) > sayı Int, true ve false Bool, metin String türündedir | passed |
| tur (fn_types) > sonsuz tür fn x => x x TypeFault verir | passed |
| tur (fn_types) > tamsayı üzerinde ++ TypeFault verir: 1 ++ 2 | passed |
| tur (fn_types) > tamsayılar arasında == türü Bool: 1 == 2 Bool | passed |
| tur (fn_types) > tanımsız ad TypeFault verir: y + 1 | passed |
| tur (fn_types) > typeOf, 42 programının türü olarak Int verir | passed |
| tur (fn_types) > typeOf, uyuşmayan işlenenler için TypeFault verir: 1 + true | passed |
| tur (fn_types) > tür değişkeni üzerinde == kabul edilir: fn x => x == x türü a -> Bool | passed |
| tur (fn_types) > tür değişkenleri soldan sağa ilk görünme sırasıyla adlanır: fn y => fn x => x türü a -> b -> b | passed |
