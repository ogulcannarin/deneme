# Yemek Tarifi Ölçekleyici

Bu araç yemek tariflerini kişi sayısına göre ölçekler ve alışveriş listesi çıkarır. Yalnızca Python 3.10 standart kütüphanesi kullanır.

## Tarif dosyası biçimi

Dosyalar UTF-8 olmalıdır.

```
# Ev Yapımı Kek
kişi: 4
2 | kg | un
1/2 | | yumurta
1 1/2 | su | süt
```

- İlk satır `# <tarif adı>` biçiminde olmalıdır.
- İkinci satır `kişi: <pozitif tam sayı>` biçiminde olmalıdır.
- Diğer satırlar `<miktar> | <birim> | <malzeme>` biçimindedir. Birim boş bırakılabilir.
- Miktar tam sayı, ondalık sayı (0.5), kesir (1/2) ya da karma sayı (1 1/2) olabilir.
- Boş satırlar yok sayılır.

## Kullanım

Komutları tarif dosyalarının bulunduğu klasörde çalıştırın.

Bir tarifi göstermek:

```
python tarif.py goster kek.txt
python tarif.py goster kek.txt --kisi 2
```

Birden fazla tariften alışveriş listesi çıkarmak:

```
python tarif.py liste kek.txt ekmek.txt
python tarif.py liste kek.txt ekmek.txt --kisi 1
```

`--kisi` verilirse her tarif o kişi sayısına ölçeklenir. Geçersiz kişi sayısında program bir açıklama yazar ve 2 çıkış koduyla biter.
