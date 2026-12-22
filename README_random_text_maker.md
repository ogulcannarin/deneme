# Rastgele Sifre Uretici

Bu program istediginiz uzunlukta rastgele bir sifre uretir. Sifre her zaman harf icerir; rakam ve sembol eklenip eklenmeyecegini siz secersiniz.

## Calistirma

Programi, dosyalarin bulundugu klasorde su komutla baslatin:

```
python text_maker_cli.py
```

Program sirasiyla soyleri sorar:

1. Sifre uzunlugu: 1 veya daha buyuk bir tam sayi girin.
2. Rakam ve sembol eklensin mi? evet veya hayir yazin. Bu secim rakamlari ve sembolleri birlikte acar veya kapatir.

Ornek:

```
$ python text_maker_cli.py
Sifre uzunlugu: 12
Rakam ve sembol eklensin mi? (evet/hayir): hayir
Sifre: aBcDeFgHiJkL
```

```
$ python text_maker_cli.py
Sifre uzunlugu: 20
Rakam ve sembol eklensin mi? (evet/hayir): evet
Sifre: q7#Lz!0mR$xW2vB9&kYt
```

Gecersiz uzunluk (0, negatif sayi veya sayi olmayan metin) girilirse program "Uzunluk 1 veya daha buyuk bir tam sayi olmali" mesajini gosterir ve 2 cikis koduyla kapanir.

## Dosyalar

- `random_text_maker.py`: `generate_password(length, include_extras)` fonksiyonu; sifreyi `secrets` modulu ile olusturur.
- `text_maker_cli.py`: komut satiri arayuzu.
