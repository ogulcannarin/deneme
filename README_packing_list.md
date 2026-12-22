# Paketleme Listesi

Tatile çıkarken yanınıza alacaklarınızı takip etmek için Python ile yazılmış, Türkçe komut satırı programı.

Liste yalnızca program çalışırken bellekte tutulur; program kapatıldığında liste silinir.

## Gereksinimler

- Python 3.10 veya üzeri

## Başlatma

```
python packing_app.py
```

## Komutlar

- `ekle <ad>`: listeye yeni bir öğe ekler. Ad birden fazla kelime içerebilir, örneğin `ekle güneş kremi`.
- `işaretle <ad>`: öğeyi çantaya konmuş (paketlendi) olarak işaretler, örneğin `işaretle pasaport`.
- `eksikler`: henüz paketlenmemiş öğeleri listeler.
- `liste`: tüm öğeleri `<ad> - eksik` veya `<ad> - paketlendi` biçiminde gösterir.
- `çık`: programı kapatır.

## Örnek Oturum

```
$ python packing_app.py
Komutlar: ekle <ad>, işaretle <ad>, eksikler, liste, çık
ekle pasaport
'pasaport' listeye eklendi.
ekle güneş kremi
'güneş kremi' listeye eklendi.
işaretle pasaport
Uyarı: bilinmeyen komut: işaretle. Komutlar: ekle <ad>, işaretle <ad>, eksikler, liste, çık
işaretle pasaport
'pasaport' paketlendi olarak işaretlendi.
liste
pasaport - paketlendi
güneş kremi - eksik
```

Girdi sonlandığında (Ctrl+D) program normal şekilde kapanır.