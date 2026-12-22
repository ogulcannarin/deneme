# Film Puanlama Programı

İzlediğiniz filmleri ekleyip 1-10 arası puanlayan komut satırı programı. Veriler bulunduğunuz klasördeki filmler.db dosyasında (sqlite3) tutulur.

## Kullanım

Örnek komutlar:

    python film.py ekle Inception 2010
    python film.py puanla Inception 2010 8
    python film.py liste
    python film.py liste --en-az 7
    python film.py sil Inception 2010

Bir film adı ve yılıyla tanımlanır. Ad karşılaştırmasında büyük/küçük harf önemsizdir; ekranda filmin ilk eklendiği yazım gösterilir.

Komutlar:

- ekle <ad> <yıl>
- puanla <ad> <yıl> <puan>
- liste [--en-az P]
- sil <ad> <yıl>

## Dosyalar

- film_db.py: FilmDB sınıfı, veritabanı işleri
- film.py: komut satırı arayüzü
