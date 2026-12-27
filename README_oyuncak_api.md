# Oyuncak Kütüphanesi API

Bu servis, mahalle oyuncak kütüphanesi için bellekte çalışan küçük bir FastAPI REST API'sidir. Tüm veriler süreç belleğinde tutulur ve sunucu yeniden başlatıldığında sıfırlanır.

## Çalıştırma

```
uvicorn oyuncak_api:app --reload
```

## Uç noktalar

- `POST /toys` — body: `{"toy_id": "...", "name": "..."}`. Oyuncağı kütüphaneye ekler (201). Aynı `toy_id` zaten varsa 409 döner.
- `POST /loans` — body: `{"member_id": "...", "toy_id": "..."}`. Oyuncağı ödünç verir (200). Oyuncak ödünçteyse, ayrılmışsa (başka üye için) veya üye zaten üç oyuncak tutuyorsa 409 döner.
- `POST /queue` — body: `{"member_id": "...", "toy_id": "..."}`. Ödünçteki bir oyuncak için sıraya girer (200). Oyuncak boşta ise 409 döner; aynı üye aynı oyuncak için iki kez sıraya girerse 409 döner.
- `POST /returns` — body: `{"toy_id": "..."}`. Oyuncağı iade alır. Kuyrukta bekleyen varsa oyuncak ilk sıradaki üyeye ayrılır (`reserved_for`), ödünç verilmez; üye oyuncağı `POST /loans` ile almalıdır. Kuyruk boşsa `reserved_for` `null` döner.

Bilinmeyen `toy_id` için 404 döner.

## Kurallar

- Bir üye aynı anda en fazla üç oyuncak tutabilir.
- Ayrılmış bir oyuncak yalnızca ayrıldığı üye tarafından alınabilir; ayrılmış üye üç oyuncak tutarken bile oyuncak ona ayrılı kalır.
- Kuyruk katılma sırasına göre (FIFO) işler.
