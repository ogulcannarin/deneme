# Nöbet Çizelgesi Kütüphanesi

Bu kütüphane yalnızca standart kütüphane kullanarak nöbet çizelgesi hazırlar. Tarihler `datetime.date` nesneleri olarak verilir.

## Modüller

- `nobet_kisi.py`: `Kisi(ad, izinler=())` sınıfı. Ad boş ya da yalnız boşluklardan oluşamaz. `izinler` tekrarsız, sıralı bir demet olarak saklanır. `musait(gun)` o gün izinli değilse `True` döndürür.
- `nobet_plan.py`: `planla(kisiler, baslangic, gun_sayisi)` ardışık günler için `(gun, ad)` kayıtlarından oluşan bir liste döndürür. Bir kişi o gün izinliyse ve önceki gün nöbet tutmuşsa seçilemez. Kalanlar arasında en az nöbet tutan kişi seçilir; eşitlikte `kisiler` listesinde önce gelen kişi alınır. Kimse seçilemiyorsa ad `None` olur.
- `nobet_rapor.py`: `ozet(plan, kisiler)` her kişi için `(ad, toplam, hafta_sonu)` üçlüsü verir. `metin(plan)` her gün için `YYYY-AA-GG Gün Ad` biçiminde satırlar üretir.

## Kullanım

```python
from datetime import date
from nobet_kisi import Kisi
from nobet_plan import planla
from nobet_rapor import metin, ozet

kisiler = [Kisi('Ali'), Kisi('Ayşe', izinler=[date(2027, 3, 2)]), Kisi('Mehmet')]
plan = planla(kisiler, date(2027, 3, 1), 5)
print(metin(plan))
print(ozet(plan, kisiler))
```
