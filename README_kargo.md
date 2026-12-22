# Kargo Ücreti Hesaplayıcı

Bu proje, şehir, paket ölçüleri ve ağırlığa göre kargo ücreti hesaplayan küçük bir Python kütüphanesi ve komut satırı katmanıdır.

## Dosyalar

- `kargo_paket.py`: `Paket` sınıfı. Ölçüleri (cm) ve ağırlığı (kg) doğrular, `desi` ve `ucretli_agirlik` özelliklerini sağlar.
- `kargo_sehir.py`: `bolge_bul(sehir)` şehir adından bölge numarasını döndürür. Türkçe büyük/küçük harf kurallarına uyar; baştaki ve sondaki boşluklar yok sayılır.
- `kargo_tarife.py`: `ucret(paket, bolge, ekspres=False)` ücreti tam sayı kuruş olarak döndürür.
- `kargo.py`: `main(argv, out, err)` komut satırı girişidir.

## Kullanım

```
python kargo.py <şehir> <en> <boy> <yükseklik> <kg> [--ekspres]
```

Sayılarda nokta ya da virgül kullanılabilir. `--ekspres` yalnızca son konumda verilir.

Örnek çıktı:

```
Bölge: 2
Desi: 8.00
Ücretli ağırlık: 8.00 kg
Ücret: 149.00 TL
```

Hatalı girişte mesaj hata akışına yazılır ve çıkış kodu 2 olur.

## Ücret kuralları

- Taban ücret: bölge 1 için 50 TL, bölge 2 için 65 TL, bölge 3 için 80 TL.
- Ücretli ağırlığın 1 kg üzerindeki her başlamış kilogram için bölge 1 için 9 TL, bölge 2 için 12 TL, bölge 3 için 15 TL eklenir.
- Ekspres gönderimde toplamın yarısı eklenir.
- Ücretli ağırlık 30 kg'ı aşan paketler kabul edilmez.
