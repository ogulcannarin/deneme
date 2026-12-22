# isbn13_rules

Standart kütüphane ile yazılmış tek dosyalı ISBN-13 doğrulama modülü.

## Kullanım

```python
from isbn13_rules import is_valid_isbn13

is_valid_isbn13("978-0-306-40615-7")  # True
is_valid_isbn13("9780306406158")      # False
is_valid_isbn13(None)                 # False
```

## Kurallar

- Tire (`-`) karakterleri her konumda yok sayılır.
- Kalan metin tam olarak 13 ASCII rakam (0-9) olmalıdır.
- Ağırlıklar soldan sağa 1, 3, 1, 3, ... şeklindedir; ağırlıklı toplam 10'a tam bölünmelidir.
- Metin olmayan girdiler için `False` döner; fonksiyon hiçbir durumda istisna fırlatmaz.

## Gereksinimler

- Python 3.10 veya üzeri.
- Harici bağımlılık yoktur.
