# robots_rules

Standart kütüphane ile yazılmış bir robots.txt ayrıştırıcısıdır.

## Kullanım

```python
from robots_rules import parse_robots

rules = parse_robots("User-agent: *\nDisallow: /shop\nAllow: /shop/open\nCrawl-delay: 2\nSitemap: https://example.com/sitemap.xml")
rules.allowed("MyBot", "/shop/open/1")  # True
rules.allowed("MyBot", "/shopping")     # False
rules.crawl_delay("MyBot")             # 2.0
rules.sitemaps                         # ["https://example.com/sitemap.xml"]
```

## API

- `parse_robots(text: str) -> RobotsRules`: robots.txt metnini ayrıştırır.
- `RobotsRules.allowed(agent: str, path: str) -> bool`: yolun tarayıcı için serbest olup olmadığını döndürür.
- `RobotsRules.crawl_delay(agent: str) -> float | None`: seçili gruptaki ilk geçerli, negatif olmayan Crawl-delay değerini döndürür.
- `RobotsRules.sitemaps: list[str]`: Sitemap adreslerini dosya sırasıyla içerir.

## Kurallar

- Grup seçimi harf büyüklüğünden bağımsız ön ek eşleşmesiyle yapılır; en uzun uyan ad kazanır.
- Uyan adlı grup yoksa `*` grubu kullanılır.
- Yol kuralları yolun başından eşleşir; `*` herhangi bir karakter dizisidir, sondaki `$` yolun sonunu gerektirir.
- En uzun kural kazanır; eşitlikte `Allow` kazanır.
