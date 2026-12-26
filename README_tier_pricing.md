# Toplu Fiyatlı Sipariş

Bu paket iki standart kütüphane modülünden oluşur.

## tier_pricing.py

`unit_price(base_cents: int, qty: int) -> int`

- `qty` 10 veya fazlaysa %10, 50 veya fazlaysa %20 indirim uygulanır.
- Sonuç kuruş olarak aşağı yuvarlanır (tam sayı bölme).
- `base_cents` 0'dan küçükse veya `qty` 1'den küçükse `ValueError` fırlatılır.

## order_sheet.py

`Order` sınıfı sipariş satırlarını SKU'ya göre toplar.

- `add_line(sku, base_cents, qty) -> None`: Aynı SKU tekrar eklenirse adetler toplanır; taban fiyat ilk eklenen satırın fiyatı olarak kalır. Boş SKU (`''`) için `ValueError` fırlatılır. Fiyat ve adet bu aşamada doğrulanmaz.
- `total() -> int`: Her SKU için toplam adetle `unit_price(taban, toplam adet) * toplam adet` hesaplanır ve toplanır. Satırı olmayan siparişin toplamı 0'dır. Geçersiz fiyat veya adet bu çağrıda `ValueError` olarak ortaya çıkar.

## Örnek

```python
from order_sheet import Order

order = Order()
order.add_line("A", 1000, 10)
order.add_line("B", 1000, 1)
assert order.total() == 10000
```
