# Ayar Fark Aracı

İki ayar dosyasını karşılaştırır. Ayar dosyaları UTF-8 metin dosyalarıdır; her ayar `ad = değer` biçiminde bir satırdır.

## Kullanım

```
python ayar_fark.py eski.txt yeni.txt
python ayar_fark.py eski.txt yeni.txt --ozet
```

- Fark satırları ada göre alfabetik sıralanır: `+ ad = değer` (eklenen), `- ad = değer` (silinen), `~ ad: eski -> yeni` (değişen).
- `--ozet` yalnız sayıları gösterir: `eklenen: <n>, silinen: <n>, değişen: <n>`.
- Fark yoksa `fark yok` yazılır.
- Dosya bulunamazsa veya bir dosyada hatalı satır varsa mesaj yazılır ve program çıkış kodu 2 ile sona erer. Başarılı karşılaştırmada çıkış kodu 0'dır.

## Ayar dosyası kuralları

- Boş satırlar ve baştaki boşluklardan sonra `#` ile başlayan satırlar atlanır.
- İlk `=` işaretinden önce ad, sonrası değerdir; ikisinin de baştaki ve sondaki boşlukları atılır.
- Değer boş olabilir ve içinde `=` bulunabilir.
- Ad büyük/küçük harfe duyarlıdır.
- Eşitlik işareti olmayan satır, boş ad veya tekrarlanan ad hatalıdır.

## Modüller

- `ayar_oku.py`: `oku` ve `karsilastir` fonksiyonları, `HataliSatir` istisnası.
- `ayar_fark.py`: komut satırı girişi.
