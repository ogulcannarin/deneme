# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts2e5dba76968e).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 18 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| parseHex > # işareti olmayan metni RangeError ile reddeder | passed |
| parseHex > #000 ve #fff sınır değerlerini sırasıyla {0,0,0} ve {255,255,255} olarak okur | passed |
| parseHex > #rgb biçimindeki her haneyi ikiler: #f0a, #ff00aa ile aynı sonucu verir | passed |
| parseHex > #rrggbb biçimini r, g, b bileşenlerine çevirir: #ff00aa -> {r:255, g:0, b:170} | passed |
| parseHex > 5 haneli veya 8 haneli değeri RangeError ile reddeder | passed |
| parseHex > boş metni ve yalnızca # işaretini RangeError ile reddeder | passed |
| parseHex > büyük/küçük harf fark etmez: #FFF, #fff ve #Fff aynı sonucu verir | passed |
| parseHex > hex olmayan karakter içeren metni RangeError ile reddeder | passed |
| parseHex > karışık büyük/küçük harfli #rrggbb değerini doğru okur: #AbCdEf -> {171, 205, 239} | passed |
| parseHex > sondaki boşluk içeren metni RangeError ile reddeder | passed |
| parseHex ve toHex birlikte > parseHex sonucunu toHex ile geri çevirmek #rgb değerini #rrggbb olarak verir: #f0a -> #ff00 | passed |
| toHex > 0 altındaki bir bileşeni RangeError ile reddeder | passed |
| toHex > 0 ve 255 sınır değerlerini kabul eder: {0,0,0} -> #000000, {255,255,255} -> #ffffff | passed |
| toHex > 255 üstü bir bileşeni RangeError ile reddeder | passed |
| toHex > bileşenleri #rrggbb biçiminde, küçük harfle döndürür: {171, 205, 239} -> #abcdef | passed |
| toHex > her bileşeni iki haneye tamamlar: {r:1, g:2, b:3} -> #010203 | passed |
| toHex > sayı olmayan bir bileşeni (NaN) RangeError ile reddeder | passed |
| toHex > tam sayı olmayan bir bileşeni (1.5) RangeError ile reddeder | passed |
