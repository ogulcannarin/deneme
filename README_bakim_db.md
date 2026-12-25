# Araç Bakım Takip Programı

Aracınızın periyodik bakımlarını komut satırından takip eder. Veriler, komutu çalıştırdığınız klasördeki `bakim.db` dosyasında saklanır; dosya ilk kullanımda otomatik oluşturulur.

## Gereksinimler

- Python 3.10 veya üzeri (yalnızca standart kütüphane)
- `bakim.py` ve `bakim_db.py` dosyaları aynı klasörde olmalıdır.

## Kullanım

Komutlar:

- `python bakim.py ekle <ad> <aralik>`: Her `<aralik>` kilometrede bir yapılacak bakımı tanımlar.
- `python bakim.py yapildi <ad> <km>`: Bakımın verilen kilometrede yapıldığını kaydeder.
- `python bakim.py durum <km>`: Aracın kilometresine göre tüm bakımların durumunu gösterir.
- `python bakim.py gecmis <ad>`: Bakımın yapıldığı kilometreleri eskiden yeniye listeler.

Örnek kullanım:

```
python bakim.py ekle Yağ 10000
python bakim.py ekle "Yağ değişimi" 10000
python bakim.py yapildi Yağ 8000
python bakim.py durum 9000
python bakim.py gecmis Yağ
```

Çıktı örneği (`python bakim.py durum 9000` sonrası):

```
Yağ: 9000 km kaldı
```

## Kurallar

- Kilometre değerleri 0 veya daha büyük tam sayı olmalıdır.
- Aralık değeri pozitif tam sayı olmalıdır.
- Bakım adları büyük-küçük harfe duyarlıdır ve tam yazıldığı gibi karşılaştırılır.
- Aynı adlı bakım ikinci kez tanımlanamaz.
- Hatalar standart çıktıda açıklanır ve program çıkış kodu 2 ile sonlanır.
