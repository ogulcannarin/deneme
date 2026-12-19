# md_table

Markdown tablolarını okuyup sütunları hizalanmış biçimde yeniden yazan, yalnızca standart kütüphane kullanan küçük bir Python modülüdür.

## API

- `parse(text) -> (başlıklar, hizalar, satırlar)`: İlk satırı başlık, ikinci satırı ayraç, kalan satırları veri olarak okur. Metnin başındaki ve sonundaki tamamen boş satırlar yok sayılır; yalnızca boşluktan oluşan satırlar veri satırıdır.
- `render(headers, aligns, rows) -> str`: Tabloyu hizalı biçimde üretir. Satırlar `\n` ile ayrılır, sonda satır sonu yoktur.
- `tidy(text) -> str`: `render(*parse(text))` ile aynı sonucu verir.

## Hizalama

| Ayraç | Hizalama |
| --- | --- |
| `:--` | left |
| `--:` | right |
| `:-:` | center |
| `---` veya `-` | none |

## Kurallar

- Hücreler `|` ile ayrılır; satır başındaki ve sonundaki `|` isteğe bağlıdır.
- `\|` kaçış dizisi gerçek bir `|` karakteridir; diğer ters bölüler olduğu gibi kalır.
- Eksik hücreli veri satırları boş metinlerle tamamlanır.
- Geçersiz ayraç, ayraç ile başlığın hücre sayısının farklı olması, başlıktan fazla hücresi olan veri satırı veya iki satırdan kısa metin `ValueError` verir.

## Örnek

```python
from md_table import tidy

print(tidy("ad|puan\n--|-:\nece|7"))
```

Çıktı:

```
| ad  | puan |
| --- | ---: |
| ece |    7 |
```
