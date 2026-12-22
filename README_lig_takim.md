# Mahalle Futbol Ligi Puan Tablosu

Saf Python 3.10 ile yazılmış küçük bir puan tablosu kütüphanesi.

## Modüller

- `lig_takim.py`: `Takim` sınıfı. Ad doğrulama ve kırpma, sayaçlar, `averaj` ve `puan` özellikleri, `sonuc_isle(atilan, yenilen)` metodu.
- `lig_mac.py`: `mac_coz(satir)` fonksiyonu. `Ev Takımı 2-1 Deplasman Takımı` biçimindeki satırı `(ev_takim, ev_gol, dep_gol, dep_takim)` dörtlüsüne çevirir.
- `lig_tablo.py`: `Lig` sınıfı. `takim_ekle(ad)`, `mac_ekle(satir)`, `tablo()` ve `lider()`.
- `lig_rapor.py`: `tablo_metni(lig)` fonksiyonu. Tabloyu metin olarak üretir.

## Kullanım

```python
from lig_tablo import Lig
from lig_rapor import tablo_metni

lig = Lig()
lig.takim_ekle("Kara Kartal")
lig.takim_ekle("Mavi Yıldız")
lig.mac_ekle("Kara Kartal 2-1 Mavi Yıldız")
print(tablo_metni(lig))
```

## Kurallar

- Galibiyet 3 puan, beraberlik 1 puan, mağlubiyet 0 puan.
- Sıralama: puan, averaj, atılan gol (büyükten küçüğe), sonra takım adı (alfabetik).
- Takım adları baş ve sondaki boşluklardan arındırılır; büyük/küçük harf farklı takım demektir.
- Hatalı bir maç hiçbir sayıyı değiştirmez.
- Aynı ev sahibi-deplasman eşleşmesi tekrar girilemez; yerleri değişen rövanş maçı kabul edilir.
