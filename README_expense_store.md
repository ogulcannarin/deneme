# Harcama Takip Programı

Harcamalarınızı kaydeden ve ay sonunda bu ayın toplamını gösteren komut satırı programı.

Tutarlar virgülle ondalık ayrılır (örn. `12,50`). Para birimi kaydedilmez.

## Kullanım

Harcama ekleme (açıklama birden çok kelime olabilir):

```
python harcama.py ekle 12,50 kahve
python harcama.py ekle 4,00 kahve ve simit
```

Tüm harcamaları listeleme:

```
python harcama.py listele
```

Bu ayın toplamını görme:

```
python harcama.py toplam
```

Geçersiz tutar (nokta ayraçlı, eksi, harf veya boş) hata mesajı verir ve program 2 çıkış koduyla biter.

## Veri dosyası

Kayıtlar varsayılan olarak çalışma klasöründeki `harcamalar.txt` dosyasında tutulur. Farklı bir dosya için `EXPENSE_FILE` ortam değişkenini kullanın:

```
EXPENSE_FILE=/tmp/butce.txt python harcama.py toplam
```
