# gelir_vergisi

Kademeli (progresif) gelir vergisi hesaplayan küçük bir Python modülüdür. Dış bağımlılığı yoktur.

## Kullanım

```python
from gelir_vergisi import income_tax

sonuc = income_tax([(1000, 10), (3000, 20)], 2000)
# sonuc['total_tax']      -> toplam vergi
# sonuc['bracket_taxes']  -> her dilimden ödenen vergi listesi
# sonuc['take_home']      -> gelir eksi toplam vergi
```

## Kurallar

- Dilimler `(üst_limit, yüzde)` çiftleridir. Limitler kümülatiftir ve kesin artan olmalıdır.
- Yüzdeler düz sayıdır: `12.5` değeri %12,5 anlamına gelir.
- Son dilimin üst limitini aşan gelir, son dilimin yüzdesiyle vergilendirilir.
- Geçersiz girdiler (boş dilim listesi, sayısal olmayan değerler, artan olmayan limitler, negatif gelir veya yüzde) `ValueError` fırlatır.
- Tutarlar yuvarlanmadan döndürülür.
