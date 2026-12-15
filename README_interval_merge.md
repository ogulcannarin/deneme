# interval_merge

Tek dosyalı Python modülü: kapalı tam sayı aralıklarını birleştirir.

## Kullanım

```python
from interval_merge import merge

merge([(1, 3), (2, 6)])      # [(1, 6)]
merge([(1, 2), (2, 4)])      # [(1, 4)]
merge([(1, 2), (3, 4)])      # [(1, 2), (3, 4)]
merge([])                    # []
```

## Davranış

- Çakışan ve uç uca değen aralıklar tek aralıkta birleşir.
- Aralar açık kalan aralıklar ayrı döner.
- Sonuç başlangıca göre artan sıradadır; girdi sırası önemli değildir.
- Girdi listesi değiştirilmez.
- Başlangıcı bitişinden büyük aralık `ValueError` fırlatır.
- Tuple olmayan veya tam sayı olmayan sınırlar `TypeError` fırlatır.

## Gereksinimler

Yalnız Python 3.10+ standart kütüphanesi.
