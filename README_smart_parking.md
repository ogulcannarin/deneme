# Akıllı Otopark Yönetimi

Bu kütüphane otoparktaki boş alanları takip eder, sürücülere uygun park yeri önerir, rezervasyon yapılmasını sağlar, ücret hesaplar ve hatalı park durumunu tespit eder.

## Modül: smart_parking.py

Kütüphane olarak içe aktarılır; bir program olarak başlatılmaz.

### ParkingLot(space_ids)

- `space_ids`: park yeri kimliklerinin listesi, otopark sırasında. Boş liste ve tekrarlanan kimlik `ValueError` fırlatır.
- `free_spaces()`: boş park yerlerini otopark sırasıyla döndürür.
- `recommend()`: ilk boş ve rezerve edilmemiş park yerinin kimliğini (`str`) döndürür. Uygun alan yoksa `ValueError` fırlatır.
- `occupy(space_id, plate)`: aracı park yerine yerleştirir. Dolu alan için `ValueError`, bilinmeyen kimlik için `KeyError` fırlatır.
- `release(space_id, minutes)`: aracın ayrıldığını bildirir ve alanı boşaltır. Dolu olmayan alan veya negatif süre için `ValueError`, bilinmeyen kimlik için `KeyError` fırlatır.
- `reserve(space_id, plate)`: alanı belirtilen plaka için rezerve eder. Dolu veya zaten rezerve edilmiş alan için `ValueError`, bilinmeyen kimlik için `KeyError` fırlatır.
- `is_wrongly_parked(space_id, plate)`: verilen plakanın aracı, başka bir plaka için rezerve edilmiş alanda duruyorsa `True` döndürür. Bilinmeyen kimlik için `KeyError` fırlatır.

### calculate_fee(minutes, hourly_rate)

Ücreti `float` olarak döndürür. Ücret başlanan her saat için alınır; kısmi saatler bir sonraki tam saate yuvarlanır. Süre 0 dakika veya saatlik ücret 0 ise sonuç `0.0`'dır. Negatif süre veya negatif saatlik ücret `ValueError` fırlatır.

## Kurallar

- Rezerve edilen boş alan boş listesinde görünmez.
- Rezerve eden plaka alana park ederse hatalı park sayılmaz.
- Hatalı park eden araç alanı doldurur.
- Aracın ayrılması (`release`) hem park kaydını hem rezervasyonu temizler; alan tekrar boş listesinde görünür.
