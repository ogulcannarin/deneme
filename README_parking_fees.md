# parking_fees

AVM otoparkı ücret hesaplayıcısı. Yalnızca Python standart kütüphanesi kullanılır.

## Kullanım

```python
from parking_fees import fee

fee("2026-03-02 10:00", "2026-03-02 12:20")          # 9000
fee("2026-03-01 10:00", "2026-03-02 11:30", "car")    # 21500
fee("2026-03-02 10:00", "2026-03-02 10:00", "van")    # 0
```

- `entry` ve `exit`: `YYYY-MM-DD HH:MM` biçiminde metin.
- `vehicle`: `"car"` (varsayılan), `"motorcycle"` veya `"van"`.
- Dönüş değeri kuruş cinsinden tamsayıdır.

## Hata durumları

Geçersiz araç türü, katı biçime uymayan ya da var olmayan tarih/saat ve çıkışın girişten önce olması durumunda `ValueError` yükseltilir.

## Ücret kuralları

1. Toplam kalış 15 dakika ve altıysa ücret 0'dır.
2. Giriş ve çıkış aynı takvim gününde ve çıkış en geç 07:00 ise (07:00 dahil) araç türünden bağımsız sabit 3000 alınır.
3. Diğer durumlarda kalış girişten itibaren 24 saatlik dilimlere bölünür; son dilim daha kısa olabilir.
4. Her dilimde ilk başlamış saat taban ücret, sonraki her başlamış saat saatlik ücret ile hesaplanır ve dilim ücreti günlük tavanı geçemez.

| Araç | Taban (ilk saat) | Sonraki her saat | Günlük tavan |
|---|---|---|---|
| car | 4000 | 2500 | 15000 |
| motorcycle | 2000 | 1000 | 6000 |
| van | 6000 | 4000 | 25000 |
