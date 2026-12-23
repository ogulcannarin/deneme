# Hediye ve bütçe takip programı

Yakınlarınız için hediye fikirlerini ve bütçenizi komut satırından takip etmenizi sağlar. Veriler, programı çalıştırdığınız klasördeki `hediye.db` dosyasında SQLite ile saklanır. Python 3.10 veya üzeri gerekir; ek paket gerekmez.

## Dosyalar

- `hediye.py`: komut satırı girişi.
- `hediye_db.py`: veritabanı işlemleri (`HediyeDB` sınıfı).

## Kullanım

Kişi ekleyin (bütçe tam lira olmalıdır):

```
python hediye.py kisi Ayşe 500
```

Bir hediye fikri ekleyin, sonra listeleyin:

```
python hediye.py fikir Ayşe 'kahve makinesi' 300
python hediye.py liste Ayşe
```

Bir hediyeyi aldıysanız numarasıyla işaretleyin; alınmamış bir fikri silebilirsiniz:

```
python hediye.py al 1
python hediye.py sil 2
```

## Komutlar

- `kisi <ad> <bütçe>`: kişi ekler.
- `fikir <ad> <hediye> <fiyat>`: fikir ekler ve numarasını gösterir.
- `al <no>`: fikri alındı yapar ve kalan bütçeyi gösterir.
- `sil <no>`: alınmamış fikri siler.
- `liste <ad>`: fikirleri ve kalan bütçeyi gösterir.

İsimler büyük/küçük harfe ve boşluklara duyarlıdır: `Ayşe` ile `ayşe` farklı kişilerdir. Hatalı bir komutta program bir hata mesajı yazar, çıkış kodu 2 döner ve kayıt değişmez.