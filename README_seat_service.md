# Etkinlik Bileti Servisi

Bu modül yalnızca Python standart kütüphanesini kullanır.

## Dosyalar

- seat_service.py: TicketService sınıfı. Etkinlikleri bellekte tutar; kimlikler 1'den başlayarak artar. Katılımcılar kayıt sırasıyla saklanır.
- seat_api.py: handle(service, method, path, body=None) fonksiyonu. Durum tutmaz; tüm işlemleri verilen TicketService örneği üzerinden yapar ve (durum kodu, gövde) çiftleri döndürür.

## Uç noktalar

- POST /events: gövde {name, capacity}; 201 ve {id} döner.
- POST /events/<id>/bookings: gövde {person}; 201 ve {remaining} döner.
- DELETE /events/<id>/bookings/<person>: 200 ve {remaining} döner.
- GET /events/<id>: 200 ve etkinlik bilgisi döner.

Hata yanıtlarının gövdesi her zaman {error: metin} biçimindedir.

## Hata kuralları

- Geçersiz veya eksik create alanları: 400.
- Bilinmeyen etkinlik, tanımsız yol veya sayısal olmayan kimlik: 404. Etkinlik kontrolü kişi kontrolünden önce yapılır.
- Dolu etkinlik, tekrar kayıt, kayıtsız kişinin iptali veya eksik kişi: 409.
