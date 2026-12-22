# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `title_slug.test.ts`, the acceptance suite the task owner approved before any code was written (tsac51d5089df1).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 37 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| slugify > Türkçe büyük harfler ASCII karşılığına çevrilir: ÇĞIİÖŞÜ → cgiiosu | passed |
| slugify > Türkçe harfler sadeleştirildikten sonra metin küçük harfe çevrilir: ABC Ü → abc-u | passed |
| slugify > Türkçe küçük harfler ASCII karşılığına çevrilir: çğıöşü → cgiosu | passed |
| slugify > a-z ve 0-9 dışındaki ardışık karakterler tek tire olur: a--b  c!!d → a-b-c-d | passed |
| slugify > baştaki ve sondaki tireler atılır: !!hello world!! → hello-world | passed |
| slugify > boş metin yazi döner: boş metin → yazi | passed |
| slugify > harf olmayan karakter ayırıcıdır ve sondaki ayırıcı atılır: café → caf | passed |
| slugify > ilk kelime sığmıyorsa ilk maxLength karakteri alınır: merhaba dunya ve 3 → mer | passed |
| slugify > ilk kelime sığmıyorsa maxLength 1 ile ilk karakter alınır: ab cd ve 1 → a | passed |
| slugify > maxLength -5 RangeError fırlatır | passed |
| slugify > maxLength 0 RangeError fırlatır | passed |
| slugify > maxLength 1 kabul edilir: a ve 1 → a | passed |
| slugify > maxLength 10 ile tam sığan kelime dizisi alınır: bir iki üç dört ve 10 → bir-iki-uc | passed |
| slugify > maxLength 61 verilirse ilk iki kelime alınır: 30 a, 30 b, 10 c ve 61 → 30 a tire 30 b | passed |
| slugify > rakamlar korunur: 2024 yılı 5 test → 2024-yili-5-test | passed |
| slugify > sonuç boşken maxLength 1 ise yazi değişmeden döner: !!! ve 1 → yazi | passed |
| slugify > sonuç boşsa yazi döner: !!! → yazi | passed |
| slugify > sonuç maxLength ile tam eşitse kesilmez: bir iki üç dört ve 15 → bir-iki-uc-dort | passed |
| slugify > uzun sonuçta en uzun tam kelime dizisi alınır: bir iki üç dört ve 14 → bir-iki-uc | passed |
| slugify > varsayılan maxLength 60 kullanılır: 30 a, 30 b, 10 c kelimeleri → 30 a | passed |
| slugify > örnek: Merhaba Dünya! → merhaba-dunya | passed |
| slugify > örnek: bir iki üç dört ve 9 → bir-iki | passed |
| uniqueSlug > -2 de doluysa -3 döner: merhaba-dunya ve merhaba-dunya-2 taken → merhaba-dunya-3 | passed |
| uniqueSlug > boş slug yazi kabul edilir: !!! taken yazi → yazi-2 | passed |
| uniqueSlug > ek maxLength den uzunsa RangeError fırlatır: a taken, maxLength 1 | passed |
| uniqueSlug > ek maxLength ile eşitse RangeError fırlatır: ab taken, maxLength 2 | passed |
| uniqueSlug > kök 1 karaktere kısaltılabilir: ab taken, maxLength 3 → a-2 | passed |
| uniqueSlug > kök ek dahil maxLength olacak şekilde kısaltılır: abcdefghij taken, maxLength 10 → abcdefgh-2 | passed |
| uniqueSlug > kök ek uzunluğu kadar kısaltılır: abcdef taken ve abcd-2..abcd-9 taken, maxLength 6 → abc-10 | passed |
| uniqueSlug > maxLength 0 RangeError fırlatır | passed |
| uniqueSlug > taken bir Set gibi Iterable olabilir: Set içinde merhaba-dunya → merhaba-dunya-2 | passed |
| uniqueSlug > taken değilse maxLength 1 ile kısaltılmış temel slug döner: ab ve 1 → a | passed |
| uniqueSlug > taken yalnızca tam eşleşmeyi çakışma sayar: ab taken değilse ab-2 varken ab döner | passed |
| uniqueSlug > temel slug taken içinde yoksa slugify sonucu döner: Merhaba Dünya → merhaba-dunya | passed |
| uniqueSlug > temel slug taken içindeyse -2 eklenir: merhaba-dunya taken → merhaba-dunya-2 | passed |
| uniqueSlug > örnek devamı: bir-iki-uc ve bir-iki-2 taken, maxLength 10 → bir-iki-3 | passed |
| uniqueSlug > örnek: bir iki üç, taken bir-iki-uc, maxLength 10 → bir-iki-2 | passed |
