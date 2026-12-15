# list_chunks

Yalnızca standart kütüphane kullanan tek dosyalı bir Python modülüdür.

## Fonksiyonlar

- `chunks(items, size)`: Listeyi sırayla `size` uzunluğunda, çakışmayan parçalara böler. Son parça daha kısa olabilir. Boş liste için `[]` döndürür.
- `windows(items, size)`: Ardışık `size` uzunluğundaki tüm kayan pencereleri döndürür. Liste `size`'dan kısaysa `[]` döndürür.

İki fonksiyon da `size` değeri 1'den küçükse `ValueError` fırlatır. Girdi listesi değiştirilmez; her zaman yeni bir liste döndürülür.

## Kullanım

```python
from list_chunks import chunks, windows

chunks([1, 2, 3, 4, 5], 2)  # [[1, 2], [3, 4], [5]]
windows([1, 2, 3, 4], 2)    # [[1, 2], [2, 3], [3, 4]]
```
