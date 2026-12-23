# Fatura Kütüphanesi

Yalnız Python standart kütüphanesi kullanan, kuruş cinsinden tam sayı aritmetiğiyle çalışan bir fatura hesaplama ve metin yazma kütüphanesidir.

## Modüller

- `fatura_kalem.py`: `Kalem(ad, adet, birim, kdv)` sınıfı. `ad` baş ve sondaki boşluklardan arındırılır; `adet` pozitif tam sayı, `birim` 0 veya daha büyük tam sayı (kuruş), `kdv` 0, 1, 10 ya da 20 olmalıdır. Kurala uymayan değerler `ValueError` üretir. `tutar` özniteliği `adet * birim` değerini (KDV hariç) verir.
- `fatura_hesap.py`: `hesapla(kalemler, indirim=0)` fonksiyonu `ara_toplam`, `indirim`, `kdv` (oran -> tutar sözlüğü) ve `genel_toplam` anahtarlarını içeren bir sözlük döndürür. İndirim her kaleme ayrı uygulanır ve aşağı yuvarlanır. KDV, aynı orandaki indirimli tutarların toplamı üzerinden hesaplanır ve yarım kuruş yukarı yuvarlanır.
- `fatura_metin.py`: `yaz(kalemler, indirim=0)` fonksiyonu faturayı metin olarak döndürür. Tutarlar `1.234.567,89 TL` biçiminde yazılır ve metnin sonunda satır sonu yoktur.

## Kullanım

```python
from fatura_kalem import Kalem
from fatura_hesap import hesapla
from fatura_metin import yaz

kalemler = [Kalem('Kitap', 2, 1000, 20), Kalem('Defter', 3, 500, 1)]
print(hesapla(kalemler, 10))
print(yaz(kalemler, 10))
```

## Hata Durumları

Geçersiz adlar, sayılar, KDV oranları, indirim değerleri ve boş kalem listeleri `ValueError` ile bildirilir.
