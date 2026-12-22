# Satış Kayıtları Kütüphanesi

Yalnızca Python standart kütüphanesini kullanan üç modülden oluşur.

- `satis_oku.py`: `oku(metin)` CSV metnini okur ve doğrulanmış sözlük listesi döndürür. Başlık `tarih,urun,bolge,adet,fiyat` sütunlarını herhangi bir sırada içerebilir. Fiyat lira metni olarak girilir ve kuruşa çevrilir. Hatalı veri satırları `satır <n>` ifadesiyle bildirilir.
- `satis_grup.py`: `grupla(kayitlar, alan)` kayıtları `urun`, `bolge` veya `ay` alanına göre toplar; `suz(kayitlar, bas, son, bolge)` tarih aralığı ve bölgeye göre süzer.
- `satis_tablo.py`: `tablo(satirlar, baslik)` grupla sonucunu hizalı metin tabloya çevirir.

Bölge karşılaştırmaları büyük/küçük harf duyarsızdır (Unicode casefold). Takvimde geçersiz tarihler reddedilir.
