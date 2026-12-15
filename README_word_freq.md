# word_freq

Tek dosyalı, yalnızca standart kütüphane kullanan kelime sıklığı modülü.

## Kullanım

```python
from word_freq import top_words

top_words("Çiğ köfte, çiğ", 2)
# [('çiğ', 2), ('köfte', 1)]
```

## Davranış

- Kelime: `str.isalpha()` doğru olan karakterlerden oluşan en uzun ardışık dizi. Rakam, boşluk ve noktalama ayraçtır.
- Sayım, kelimeler önce orijinal metinden ayrıldıktan sonra `str.lower()` ile küçük harfe çevrilerek yapılır.
- Sıralama: sayıya göre azalan, eşitlikte kelimeye göre alfabetik artan.
- `n < 1` ise `ValueError` fırlatılır.
- Farklı kelime sayısı `n`'den azsa hepsi döner; kelime yoksa boş liste döner.

## Fonksiyon

`top_words(text: str, n: int) -> list[tuple[str, int]]`
