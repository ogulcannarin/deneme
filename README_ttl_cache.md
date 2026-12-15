# ttl_cache

Tek dosyalı, yalnızca standart kütüphane kullanan süreli LRU önbelleği.

## Kullanım

```python
from ttl_cache import TTLCache

cache = TTLCache(capacity=2, ttl=10)
cache.put("a", "x", now=0)
cache.get("a", now=9)   # "x"
cache.get("a", now=10)  # KeyError: süre doldu
```

## Davranış

- `TTLCache(capacity, ttl)`: `capacity` veya `ttl` 1'den küçükse `ValueError`.
- `put(key, value, now)`: değeri `now` anında yazar. Anahtar varsa değeri ve yazılma anını yeniler ve anahtarı en son kullanılan yapar.
- `get(key, now)`: `now - yazılma_anı < ttl` ise değeri döndürür ve anahtarı en son kullanılan yapar. Yazılma anını değiştirmez. Anahtar yoksa veya süresi dolmuşsa `KeyError` fırlatır; süresi dolmuş kayıt silinir.
- Kapasite: dolu bir önbelleğe yeni anahtar yazılırken önce süresi dolmuş tüm kayıtlar silinir; hâlâ doluysa en uzun süredir kullanılmayan kayıt silinir.
- Zaman yalnızca `now` parametresiyle gelir; saat, ağ veya dosya erişimi yoktur.
- `now` değerlerinin monoton artması beklenir; geriye giden zaman tanımsızdır.
