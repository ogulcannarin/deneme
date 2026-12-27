# Yol Arkadaşı API

İş arkadaşlarının aynı araçla gidip gelmesi için bellek içi bir REST API. Uygulama `yol_arkadasi_api.py` dosyasındadır ve FastAPI ile çalışır.

## Uç noktalar

- `POST /trips`: Sürücü yolculuk ilanı açar. Gövde: `driver`, `departure`, `arrival`, `seats` (en az 1). Yanıt 201 ile `id`, `driver`, `departure`, `arrival`, `seats`, `free_seats` döner.
- `GET /trips?departure=...&arrival=...`: Yolculukları arar. Kalkış ve varış metinleri büyük-küçük harf duyarsız olarak yer adının herhangi bir yerinde aranır. İki filtre birlikte verilirse ikisi de eşleşmelidir. `departure` zorunlu değildir.
- `POST /trips/{id}/reservations`: Yolcu için koltuk ayırtır. Gövde: `passenger`. Yanıt 201 ile `trip_id`, `passenger`, `reservation_id` döner.
  - Sürücü kendi yolculuğuna koltuk ayıramaz (403).
  - Aynı yolcu aynı yolculuğu tekrar ayırtırsa mevcut ayırtma döner ve yeni koltuk alınmaz.
  - Boş koltuk yoksa 409 döner.
- `DELETE /trips/{id}/reservations/{reservation_id}` veya `POST /trips/{id}/reservations/{reservation_id}/cancel`: Ayırtmayı iptal eder. Yolcu adı gövdede (`passenger`) ya da sorgu parametresinde (`passenger`) verilir. Yanıt `{"cancelled": true}` olur. Yalnızca ayırtmayı yapan yolcu iptal edebilir, diğer istekler 403 alır.

## Notlar

- Tüm veriler bellekte tutulur. Uygulama yeniden başlatıldığında veriler silinir.
- Rotalar `async def` olarak tanımlıdır, bu nedenle koltuk sayımı tek olay döngüsü iş parçacığında yapılır ve son koltuk için yarış oluşmaz.
- Koltuk durumu yalnızca aktif ayırtmalardan hesaplanır. İptal edilen koltuk hemen tekrar kullanılabilir olur.
