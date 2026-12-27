# yas_hesabi

Doğum tarihinden yaş ve sonraki doğum gününe kalan süreyi hesaplayan, yalnızca standart kütüphaneyi kullanan bir Python modülüdür.

## Fonksiyonlar

- `yas(dogum, bugun=None)`: `(yil, ay, gun)` üçlüsünü döndürür. `bugun` verilmezse bugünün tarihi kullanılır.
- `sonraki_dogum_gunune_kalan(dogum, bugun=None)`: bir sonraki doğum gününe kalan gün sayısını döndürür. Doğum günü o gün ise sonuç `0`dır.

## Kurallar

- 29 Şubat doğumlular, artık yıl olmayan yıllarda doğum günlerini 1 Mart'ta kutlar.
- Ay sayımında doğum tarihine ay eklenir ve gün, ayın son gününe kırpılır.
- Doğum tarihi referans tarihinden sonraysa `ValueError` fırlatılır.
- Tarih olmayan girdiler için `TypeError` fırlatılır.

## Kullanım

```python
from datetime import date
from yas_hesabi import yas, sonraki_dogum_gunune_kalan

yas(date(1990, 5, 15), date(2020, 5, 14))  # (29, 11, 29)
sonraki_dogum_gunune_kalan(date(1990, 5, 15), date(2020, 5, 14))  # 1
```
