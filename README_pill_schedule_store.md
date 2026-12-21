# Ilac Takip Programi

Evdeki ilaclarin saatlerini ve kalan adetlerini takip eden komut satiri programi.

## Baslatma

Veri dosyasinin yolunu (JSON) argüman olarak verin. Dosya yoksa program bos bir kayitla baslar, varsa mevcut kayitlari yukler.

```
python pill_schedule_app.py ilaclar.json
```

## Komutlar

- `add <ilac adi> <HH:MM[,HH:MM...]> <adet>`: Ilac ekler. Ornek: `add Aspirin 500 mg 08:00,20:00 12`
- `count <ilac adi> <adet>`: Kalan adedi elle gunceller. Ornek: `count Aspirin 500 mg 27`
- `list`: Tum ilaclari, saatlerini ve kalan adetlerini listeler.
- `quit`: Kaydedip programi kapatir. Girdi sonu (Ctrl+D / Ctrl+Z) da programi kaydederek kapatir.

Kalan adet kendiliginden azalmaz; her degisikligi `count` komutuyla siz girersiniz.

## Ornek Oturum

```
python pill_schedule_app.py ilaclar.json
add Aspirin 500 mg 08:00,20:00 12
add Vitamin D 09:00 30
list
quit
```

Sonraki calistirmada `list` komutu ayni kayitlari gosterir.

## Hatalar

Gecersiz saat (HH:MM disinda), negatif veya tam olmayan adet ve bilinmeyen ilac adi gibi hatalar Turkce bir mesajla gosterilir; kayit degismez.
