# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts8f6646464260).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 19 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| parseHex > #rgb biçimindeki her haneyi ikiler: #f0a -> r=255, g=0, b=170 | passed |
| parseHex > #rrggbb biçimini r, g, b bileşenlerine ayırır: #1a2B3c -> r=26, g=43, b=60 | passed |
| parseHex > #rrggbb sınır değerleri: #000000 -> 0,0,0 ve #FFFFFF -> 255,255,255 | passed |
| parseHex > 4 haneli metin (#ffff) RangeError fırlatır | passed |
| parseHex > 8 haneli metin (#ffffffff) RangeError fırlatır | passed |
| parseHex > Baştaki/sondaki boşluk içeren metin (" #fff ") geçerli biçim değildir ve RangeError fırlatır | passed |
| parseHex > Onaltılık hane büyük/küçük harf duyarsızdır: #F0A ile #f0a aynı sonucu verir | passed |
| parseHex > Onaltılık olmayan karakter içeren metin (#gggggg) RangeError fırlatır | passed |
| parseHex > Sınır değerler: #000 -> r=0, g=0, b=0 ve #fff -> r=255, g=255, b=255 | passed |
| parseHex > Önek olmayan metin (#siz: fff) RangeError fırlatır | passed |
| parseHex ve toHex birlikte > toHex(parseHex("#f0a")) sonucu "#ff00aa" olur | passed |
| toHex > Bileşen -1 ise RangeError fırlatır | passed |
| toHex > Bileşen 256 ise RangeError fırlatır | passed |
| toHex > Bileşenleri küçük harfli #rrggbb metnine çevirir: {255,0,170} -> "#ff00aa" | passed |
| toHex > NaN bileşen RangeError fırlatır | passed |
| toHex > Sonsuz bileşen (Infinity) RangeError fırlatır | passed |
| toHex > Sınır değerler 0 ve 255 kabul edilir: {0,0,0} -> "#000000" ve {255,255,255} -> "#ffffff" | passed |
| toHex > Tam sayı olmayan bileşen (1.5) RangeError fırlatır | passed |
| toHex > Çıktı küçük harflidir: {171,205,239} -> "#abcdef" | passed |
