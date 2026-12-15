# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (tse845221ff443).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 18 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| decode > "3a1b2c" kodu "aaabcc" metnine açılır | passed |
| decode > baştaki sıfırlı sayı RangeError fırlatır: "03a" | passed |
| decode > boş kod boş dize döndürür | passed |
| decode > en küçük geçerli sayı 1 kabul edilir: "1a" -> "a" | passed |
| decode > sayı 0 olduğunda RangeError fırlatır: "0a" | passed |
| decode > sayı ile Unicode kod noktası çiftinde sayı kadar kopya üretilir: "2😀" -> "😀😀" | passed |
| decode > sayısız karakter RangeError fırlatır: "2ab" | passed |
| decode > sayısız karakter RangeError fırlatır: "a" | passed |
| decode > sonda karaktersiz sayı RangeError fırlatır: "3a1" | passed |
| decode > çok basamaklı sayı onluk olarak okunur: "10a" -> on tane "a" | passed |
| encode > "aaabcc" girdisi "3a1b2c" koduna çevrilir | passed |
| encode > bir Unicode kod noktası bir karakter sayılır: "😀😀a" -> "2😀1a" | passed |
| encode > boş dize girdisi boş dize döndürür | passed |
| encode > girdide 0 rakamı varsa RangeError fırlatılır | passed |
| encode > girdide 9 rakamı varsa RangeError fırlatılır | passed |
| encode > girdinin ortasındaki rakam da RangeError fırlatır: "ab3c" | passed |
| encode > tek tekrarlanmayan karakterler her biri "1" sayısıyla kodlanır: "abc" -> "1a1b1c" | passed |
| encode ve decode birlikte > her geçerli girdi için decode(encode(s)) özgün s değerine eşittir | passed |
