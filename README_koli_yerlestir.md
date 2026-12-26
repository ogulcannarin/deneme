# Koli Yerleştirme

Eşyaları ağırlıklarına göre kolilere yerleştiren komut satırı programı. Yalnızca Python 3.10 standart kütüphanesi kullanılır.

## Dosya biçimi

Her satır `<ad>;<gram>` biçimindedir. Ağırlık yalnızca ASCII rakamlardan oluşan pozitif bir tam sayı olmalıdır. Boş satırlar atlanır.

```
ekmek;5
sut;3
peynir;4
```

## Çalıştırma

```
python koli.py esyalar.txt --kapasite 10
python koli.py paket.txt --kapasite 5
```

Hata durumlarında program ilgili mesajı yazar ve çıkış kodu 2 ile sonlanır.
