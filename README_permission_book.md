# permission_book

Standart kutuphane ile yazilmis, rol tabanli bir yetki defteri modulu.

## Kullanim

```python
from permission_book import PermissionBook

book = PermissionBook()
book.add_role("staff")
book.set_rule("staff", "docs:*", True)
book.add_role("intern", ("staff",))
book.set_rule("intern", "docs:edit", False)
book.assign("ayse", "intern")

book.can("ayse", "docs:read")  # True
book.can("ayse", "docs:edit")  # False
book.who_can("docs:read")       # ["ayse"]
```

## Yetki ve desenler

- Yetki adi `alan:islem` bicimindedir; iki parca da bos olmayan, yalnizca kucuk a-z harflerinden olusur.
- Kural deseni tam bir yetki adi, `alan:*` veya `*` olabilir.

## Karar kurali

Kullaniciya dogrudan atanan roller uzaklik 0'dir; ust roller 1, onlarin ustleri 2 seklinde artar. Yetkiyle eslesen kurallar arasinda en yakin uzakliktakiler gecerlidir. Bu uzaklikta en az bir yasak varsa sonuc `False`, yoksa `True` olur. Eslesen kural yoksa sonuc `False` olur.

## Hatalar

- Gecersiz yetki ya da desen: `ValueError`.
- Var olan rolun tekrar eklenmesi: `ValueError`.
- Bilinmeyen rol ya da ust rol: `KeyError`.
- Dongu olusturacak `add_parent` cagrisi: `ValueError`; bbu durumda hicbir sey degismez.
