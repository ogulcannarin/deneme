# Satır Tabanlı Hesap Makinesi

Python 3.10 standart kütüphanesiyle çalışan, değişken tutabilen bir hesap makinesidir. İfadeler `eval` kullanılmadan ayrıştırılır.

## Başlatma

Varsayılan (2 ondalık hane):

    python hesap.py

Gösterim hanesini belirtmek için (0-10 arası):

    python hesap.py --ondalik 4

## Örnek Oturum

    a = 2 + 3
    a = 5
    2 * (a - 1)
    8
    liste
    a = 5
    sil a
    a silindi
    cik

## Satır Türleri

- `<ad> = <ifade>`: sonucu değişkene atar ve `<ad> = <değer>` yazar.
- `<ifade>`: yalnızca sonucu yazar.
- `liste`: değişkenleri ada göre sıralı listeler; yoksa `Değişken yok.` yazar.
- `sil <ad>`: değişkeni siler.
- `cik` ya da girdinin sonu: program normal biter.

Değişkenler çalışma klasöründeki `degiskenler.json` dosyasında saklanır ve sonraki açılışta yüklenir. Değişken adları büyük/küçük harfe duyarlıdır.
