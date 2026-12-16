# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `rle_codec.test.ts`, the acceptance suite the task owner approved before any code was written (ts32800799e746).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 23 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| decode > decode, "10a" değerini 10 tane 'a' yapar | passed |
| decode > decode, "12a" değerini 12 tane 'a' yapar | passed |
| decode > decode, "1a" değerini "a" yapar | passed |
| decode > decode, "3a1b2c" değerini "aaabcc" yapar | passed |
| decode > decode, baştaki sıfırı olan sayıda RangeError fırlatır ("00a") | passed |
| decode > decode, baştaki sıfırı olan sayıda RangeError fırlatır ("01a") | passed |
| decode > decode, boş dizeyi boş dizeye çevirir | passed |
| decode > decode, karakterden önce sayısı olmayan bir karakter bulunduğunda RangeError fırlatır ("3ab") | passed |
| decode > decode, sayı 0 ise RangeError fırlatır ("0a") | passed |
| decode > decode, sayısız karakter olduğunda RangeError fırlatır ("a") | passed |
| decode > decode, sonda karakteri olmayan bir sayı varsa RangeError fırlatır ("3a2") | passed |
| encode > encode, "aaabcc" değerini "3a1b2c" yapar | passed |
| encode > encode, 12 tekrarlı 'a' karakterini "12a" yapar (çok basamaklı sayı) | passed |
| encode > encode, boş dizeyi boş dizeye çevirir | passed |
| encode > encode, boşluk karakterlerini de aynı kuralla kodlar: "  " -> "2 " | passed |
| encode > encode, girdide rakam varsa RangeError fırlatır ("0") | passed |
| encode > encode, girdide rakam varsa RangeError fırlatır ("9x") | passed |
| encode > encode, girdide rakam varsa RangeError fırlatır ("a1") | passed |
| encode > encode, her ardışık tekrar grubunu sayı ve karakterle kodlar; tek karakter için sayı 1 yazılır | passed |
| round trip > decode(encode(s)) her geçerli girdi için s'ye eşittir ("aaabcc") | passed |
| round trip > decode(encode(s)) her geçerli girdi için s'ye eşittir (9 ve 10 tekrarlı karakterler) | passed |
| round trip > decode(encode(s)) her geçerli girdi için s'ye eşittir (boş dize) | passed |
| round trip > decode(encode(s)) her geçerli girdi için s'ye eşittir (karışık metin) | passed |
