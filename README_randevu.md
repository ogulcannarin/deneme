# Randevu Takvimi

Python 3.10 standart kütüphanesiyle çalışan komut satırı randevu takvimi. Veriler, komutu çalıştırdığınız klasördeki `randevu.db` dosyasında saklanır ve program kapandıktan sonra da durur.

## Dosyalar

- `randevu_db.py`: `CakismaHatasi` ve `Takvim` sınıfları (sqlite3 veritabanı katmanı).
- `randevu.py`: komut satırı arayüzü.

## Kullanım

Komutları proje klasöründe çalıştırın:

```
python randevu.py ekle 2026-12-24 14:00 60 Diş hekimi
python randevu.py gun 2026-12-24
```

Diğer komutlar:

```
python randevu.py ertele 1 2026-12-25 10:00
python randevu.py sil 1
python randevu.py bos 2026-12-25
```

- `ekle <tarih> <saat> <süre> <başlık>`: tarih YYYY-MM-DD, saat SS:DD, süre 5 ile 480 dakika arası.
- `gun <tarih>`: o günün randevularını saate göre listeler.
- `ertele <no> <tarih> <saat>`: süreyi koruyarak randevuyu taşır.
- `sil <no>`: randevuyu siler; silinen numara tekrar kullanılmaz.
- `bos <tarih>`: 09:00-18:00 arasındaki boş aralıkları listeler.

Hatalı girişlerde program açıklayıcı bir mesaj gösterir ve 2 çıkış kodu ile biter. Uç uca gelen randevular (örneğin 13:30-14:00 ve 14:00-15:00) çakışma sayılmaz.
