# Yapılacaklar Programı

Satır satır komut alan, Türkçe bir yapılacaklar programıdır. İşler çalışma klasöründeki `isler.json` dosyasında saklanır.

## Başlatma

```
python yapilacak.py
```

## Örnek kullanım

```
ekle süt al
1. eklendi
ekle ekmek
2. eklendi
bitir 1
1. bitti
liste
[x] 1. süt al
[ ] 2. ekmek
cik
```

## Komutlar

- `ekle <metin>`: iş ekler.
- `bitir <no>`: işi bitmiş yapar.
- `sil <no>`: işi siler.
- `liste`: işleri numara sırasıyla gösterir.
- `geri`: son ekle, bitir veya sil işlemini geri alır. Geri alma geçmişi yalnızca program açıkken geçerlidir.
- `cik`: programı kapatır.

Silinen veya geri alınan işlerin numaraları tekrar kullanılmaz.