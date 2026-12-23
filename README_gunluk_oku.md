# Sunucu Günlüğü Özeti

Bu program UTF-8 kodlu bir sunucu günlüğü dosyasını okur ve seviyelerine göre sayar.

Her satır şu biçimdedir (alanlar tek boşlukla ayrılır, mesaj boşluk içerebilir):

```
2027-03-01 14:05 HATA Disk dolu
```

Seviye `BİLGİ`, `UYARI` veya `HATA` olmalıdır. Biçime uymayan satırlar (geçersiz tarih veya saat dahil) bozuk sayılır; tamamen boş satırlar ne kayıt ne bozuk sayılır.

## Kullanım

```
python gunluk.py sunucu.txt
python gunluk.py sunucu.txt --gun 2027-03-02 --hatalar
```

- `--gun YYYY-AA-GG`: yalnızca o günün kayıtlarını sayar. Bozuk satır sayısı dosyanın tamamı için hesaplanır.
- `--hatalar`: sayım satırlarından sonra HATA kayıtlarını `<tarih> <saat> <mesaj>` biçiminde listeler.

Dosya bulunamazsa, `--gun` değeri geçersizse veya dosya UTF-8 değilse program bir mesaj yazar ve çıkış kodu 2 ile sonlanır.