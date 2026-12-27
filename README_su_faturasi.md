# su_faturasi

Python modulu: aylik su faturasini hesaplar.

## Kullanim

```python
from su_faturasi import compute_bills

readings = [
    ('2026-01', 100.0, 'A1'),
    ('2026-02', None, 'A1'),
    ('2026-03', 130.0, 'A1'),
]
tiers = [(10.0, 2.0), (None, 3.5)]
print(compute_bills(readings, tiers))
```

- `readings`: `(ay 'YYYY-MM', okuma veya None, sayac seri no)` girdileri, ay sirasina gore (artan).
- `tiers`: `(aylik kumulatif ust sinir m3 veya None, m3 birim fiyati)` ciftleri; son kademenin ust siniri None.
- Donus: her girdi ayi icin `(ay, tuketim, tutar)` listesi. Okunmayan ayin tuketimi ve tutari None'dir.

## Kurallar

- Okunmayan ay None doner; sonraki okunan ay tuketimi son bilinen okumadan hesaplanir.
- Sayac degisiminde: eski sayacin son okumasi ile onceki okumasi arasindaki fark + yeni sayacin okumasi (yeni sayac sifirdan baslar).
- Ayni sayacta okuma bir oncekinden kucukse `ValueError` firlatilir.
- Kademeli fiyat her ay icin kumulatif olarak uygulanir; ust sinirlar dahildir.
- Gecersiz girdiler `ValueError` ile reddedilir.
