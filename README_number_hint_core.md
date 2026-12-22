# Sayi Tahmin Oyunu

Bilgisayar 1 ile 100 arasinda (iki uc dahil) gizli bir tam sayi tutar. Siz sayilari yazarsiniz; program her tahminden sonra 'Daha yüksek' veya 'Daha düşük' ipucu verir. Dogru tahminde oyun biter.

## Calistirma

Programi proje klasorunde baslatin:

```
python hint_game_cli.py
```

Ornek oturum:

```
1 ile 100 arasinda bir sayi tuttum. Tahmin et!
50
Daha düşük
25
Daha yüksek
37
Tebrikler! Sayıyı 37 3 tahminde buldun.
```

Girdi sona erdiginde (Ctrl+D veya Ctrl+Z) program hata vermeden kapanir. Sayi olmayan girdilerde uyari gosterilir ve oyun devam eder.

## Dosyalar

- `number_hint_core.py`: oyun kurallari (`Game`, `new_secret`).
- `hint_game_cli.py`: konsol arayuzu.
