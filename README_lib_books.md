# Ödünç Kütüphane

Bu modül yalnızca Python standart kütüphanesini kullanır.

## Dosyalar

- `lib_books.py`: `Book` sınıfı (`isbn`, `title`, `copies`). Boş `isbn` veya `title`, ya da 0'dan küçük `copies` değeri `ValueError` fırlatır.
- `lib_lending.py`: `Library` sınıfı.
  - `add_book(book)`: Aynı `isbn` zaten varsa `ValueError` fırlatır.
  - `borrow(isbn, member)`: Kitap yoksa `KeyError`; boş kopya yoksa veya üye kitabı zaten ödünç almışsa `ValueError` fırlatır.
  - `return_book(isbn, member)`: Üye kitabı ödünç almamışsa `ValueError` fırlatır.
  - `available(isbn)`: Boştaki kopya sayısını döndürür; kitap yoksa `KeyError` fırlatır.

Hata durumunda kayıtlar değişmez.
