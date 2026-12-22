# Bitki sulama takibi

Evdeki bitkilerinizi ne zaman sulayacağınızı takip eden komut satırı programı. Yalnızca Python 3 standart kütüphanesi (sqlite3, argparse) kullanır.

Veriler, programı çalıştırdığınız klasördeki `bitkiler.db` dosyasında tutulur.

## Dosyalar

- `bitki.py`: komut satırı arayüzü
- `bitki_db.py`: SQLite veritabanı işlemleri (`BitkiDB` sınıfı)

## Kullanım

Bitki ekleme (ad, sulama aralığı gün olarak, son sulama tarihi):

    python bitki.py ekle Kaktus 3 2024-01-10

Sulama kaydetme:

    python bitki.py sula Kaktus 2024-01-20

Bugün itibarıyla durum (tarih YYYY-AA-GG biçiminde):

    python bitki.py durum 2024-01-15

Sulama geçmişi ve silme:

    python bitki.py gecmis Kaktus
    python bitki.py sil Kaktus

Hatalı girdilerde program açıklayıcı bir mesaj gösterir ve 2 çıkış kodu ile biter.
