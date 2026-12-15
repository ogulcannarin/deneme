# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts0a7016c48e87).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 15 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| decode > decode("") boş dize döndürür | passed |
| decode > decode("1a") "a", decode("10a") on tane a döndürür | passed |
| decode > decode("2😀") "😀😀" döndürür: sayıdan sonraki tek Unicode kod noktası kopyalanır | passed |
| decode > decode("3a1b2c") "aaabcc" döndürür: her sayı+karakter çifti o kadar kopyaya açılır | passed |
| decode > sayı 0 ise ("0a") RangeError fırlatır | passed |
| decode > sayıda baştaki sıfır varsa ("01a") RangeError fırlatır | passed |
| decode > sayısı olmayan karakter varsa ("abc") RangeError fırlatır | passed |
| decode > sonda karakteri olmayan sayı varsa ("3a2") RangeError fırlatır | passed |
| encode > 9 tane a için "9a", 10 tane a için "10a" döndürür: koşu uzunluğu tam ondalık sayı olarak yazılır | passed |
| encode > encode("") boş dize döndürür | passed |
| encode > encode("aaabcc") "3a1b2c" döndürür: ardışık aynı karakterler uzunluk + karakter olarak yazılır | passed |
| encode > encode("abc") "1a1b1c" döndürür: tek karakterlik her koşu da 1 ile yazılır | passed |
| encode > encode("😀😀") "2😀" döndürür: karakter bir Unicode kod noktasıdır | passed |
| encode > girdide rakam varsa RangeError fırlatır: "a1", "0" ve "9" için | passed |
| gidiş-dönüş > geçerli her girdi s için decode(encode(s)) === s sağlanır | passed |
