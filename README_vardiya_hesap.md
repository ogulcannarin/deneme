# Vardiya Takip Programı

Çalışma vardiyalarını komut satırından kaydeden, listeleyen ve özetleyen küçük bir Python 3.10 programıdır.

## Dosyalar

- `vardiya_hesap.py`: süre, metin biçimi ve fazla mesai hesapları.
- `vardiya.py`: komut satırı arayüzü ve `vardiyalar.json` kaydı.

Kayıtlar, programı çalıştırdığınız klasördeki `vardiyalar.json` dosyasında saklanır.

## Kullanım

Vardiya eklemek için tarih ve başlangıç-bitiş saatlerini verin; mola isteğe bağlıdır:

```
python vardiya.py ekle 2024-03-05 09:00 17:00 --mola 30
python vardiya.py ekle 2024-03-06 08:00 12:00
```

Kayıtları listelemek (isteğe bağlı olarak yalnız bir ay):

```
python vardiya.py liste
python vardiya.py liste --ay 2024-03
```

Bir ayın özetini görmek:

```
python vardiya.py ozet 2024-03
```

Kayıt silmek için numarasını verin:

```
python vardiya.py sil 1
```

Hatalı girişlerde program kısa bir Türkçe mesaj yazar ve çıkış kodu 2 ile sonlanır; hiçbir kayıt yazılmaz.
