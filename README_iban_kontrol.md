# iban_kontrol

Standart kütüphane ile yazılmış, IBAN doğrulama ve biçimlendirme modülü.

## Fonksiyonlar

- `is_valid_iban(iban) -> bool`: IBAN'ın genel kurallara göre geçerli olup olmadığını döndürür. Boşluklar yok sayılır, küçük harfler kabul edilir. Uzunluk 15 ile 34 karakter arasında olmalı ve mod-97 kontrolü 1 vermelidir. Geçersiz girdide hata fırlatmaz, `False` döndürür.
- `format_iban(iban) -> str`: IBAN'ı büyük harfe çevirip boşluksuz hâliyle dörder karakterlik gruplara böler ve grupları tek boşlukla ayırır. Son grup kısa olabilir. IBAN geçersizse `ValueError` fırlatır.

## Kapsam

Ülkeye özgü IBAN uzunluk tabloları kullanılmaz; yalnızca genel kurallar uygulanır.

## Kullanım

```python
from iban_kontrol import format_iban, is_valid_iban

is_valid_iban('gb82 west 1234 5698 7654 32')  # True
format_iban('GB82WEST12345698765432')  # 'GB82 WEST 1234 5698 7654 32'
```
