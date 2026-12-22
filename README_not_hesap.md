# Ders Not Hesaplama Kütüphanesi

Bu kütüphane bir dersin notlarını hesaplar. Dört modülden oluşur:

- `not_modeller.py`: `Degerlendirme(ad, agirlik)` ve `Ogrenci(numara, ad)` veri sınıfları ve girdi doğrulaması.
- `not_hesap.py`: `agirlikli_ortalama(notlar, degerlendirmeler)` ve `harf_notu(ortalama, final_notu=None)` fonksiyonları.
- `sinif.py`: `Sinif` sınıfı; öğrenci ekleme, not girme, ortalama, harf notu, sıralama ve istatistik.
- `not_rapor.py`: `rapor_metni(sinif)` ile metin raporu.

## Kullanım

```python
from not_modeller import Degerlendirme, Ogrenci
from sinif import Sinif
from not_rapor import rapor_metni

sinif = Sinif([Degerlendirme('vize', 40), Degerlendirme('final', 60)])
sinif.ogrenci_ekle(Ogrenci('202301', 'Ayşe Kaya'))
sinif.not_gir('202301', 'vize', 80)
sinif.not_gir('202301', 'final', 70)
print(rapor_metni(sinif))
```

## Kurallar

- Ağırlıkların toplamı 100 olmalıdır.
- Puanlar 0 ile 100 arasında olmalıdır; girilmemiş puan 0 sayılır.
- Adı tam olarak `final` olan değerlendirmede puan 40'ın altındaysa harf notu FF olur.
- Harf notu eşikleri: 90 AA, 85 BA, 80 BB, 75 CB, 70 CC, 65 DC, 60 DD, 50 FD, altı FF.
- Sıralama ortalamaya göre azalan, eşitlikte öğrenci numarasına göre artan yapılır.
