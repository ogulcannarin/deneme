# Koli Yerleştirme

Bu proje, eşyaları ağırdan hafife sıralayıp ilk uygun koliye yerleştirir.

## Dosyalar

- `koli_yerlestir.py`: `yerlestir(esyalar, kapasite)` yerleştirme fonksiyonu.
- `koli.py`: komut satırı programı.

## Girdi biçimi

Her satır `<ad>;<gram>` biçimindedir. Ad noktalı virgül içerebilir; son noktalı virgülden sonrası ağırlıktır ve pozitif tam sayı olmalıdır.

## Kullanım

```
python koli.py esyalar.txt --kapasite 10
python koli.py "kargo listesi.txt" --kapasite 1000
```
