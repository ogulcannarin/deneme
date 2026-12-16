# range_union

Kapalı tamsayı aralıklarını birleştiren tek dosyalı Python modülü.

## Kullanım

```python
from range_union import merge

merge([(1, 2), (2, 4), (4, 6)])  # [(1, 6)]
merge([(1, 2), (3, 4)])          # [(1, 2), (3, 4)]
merge([])                        # []
```

## Davranış

- `merge(intervals)` çakışan ve uç uca değen aralıkları tek aralıkta birleştirir.
- Sonuç başlangıca göre artan sıradadır; girdi sırası önemli değildir.
- Girdi listesi değiştirilmez.
- Başlangıcı bitişinden büyük bir aralık varsa `ValueError` fırlatılır.
- Yalnızca standart kütüphane kullanılır.
