# Kantin kasa programı

Satır satır çalışan basit bir kasa programıdır. Tutarlar kuruş olarak tam sayı tutulur ve `12.50` biçiminde gösterilir.

## Başlatma

```
python kasa.py
```

## Örnek kullanım

```
ekle kola 12.50
ekle tost büyük 45,00 2
indirim 10
fis
ode 60
cik
```

## Komutlar

- `ekle <ad> <fiyat> [adet]`: ürünü fişe ekler. Fiyat `12.50`, `12,50` veya `12` (lira) biçiminde olabilir.
- `cikar <ad>`: ürünü fişten tamamen çıkarır.
- `indirim <yüzde>`: fişin tamamına 0-100 arası yüzde indirim uygular.
- `fis`: fişi ve toplamı gösterir.
- `ode <tutar>`: ödemeyi alır, para üstünü gösterir ve yeni bir fiş başlatır.
- `cik`: programdan çıkar.
