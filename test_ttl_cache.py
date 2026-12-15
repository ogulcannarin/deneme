import unittest
from ttl_cache import TTLCache


class ConstructionTests(unittest.TestCase):
    def test_capacity_below_one_raises(self):
        """capacity 0 ve -1 ile TTLCache ValueError fırlatır."""
        for bad in (0, -1):
            with self.assertRaises(ValueError):
                TTLCache(bad, 10)

    def test_capacity_one_accepted(self):
        """capacity 1 kabul edilir ve bir kayıt tutabilir."""
        cache = TTLCache(1, 10)
        cache.put('a', 1, 0)
        self.assertEqual(cache.get('a', 0), 1)

    def test_ttl_below_one_raises(self):
        """ttl 0 ve -1 ile TTLCache ValueError fırlatır."""
        for bad in (0, -1):
            with self.assertRaises(ValueError):
                TTLCache(2, bad)

    def test_ttl_one_accepted(self):
        """ttl 1 kabul edilir; yazıldığı anda değer okunabilir (0 - 0 < 1)."""
        cache = TTLCache(2, 1)
        cache.put('a', 1, 0)
        self.assertEqual(cache.get('a', 0), 1)


class ExpiryTests(unittest.TestCase):
    def test_put_then_get_returns_value(self):
        "put(key,value,now) sonrası süre dolmadan get(key,now) yazılan value nesnesinin kendisini ('x' gibi) aynen döndürmeli; ttl=10, put 0, get 3."
        cache = TTLCache(5, 10)
        cache.put('a', 'x', 0)
        self.assertEqual(cache.get('a', 3), 'x')

    def test_get_within_ttl_returns_value(self):
        "now - yazılma_anı < ttl iken get değeri döndürmeli; ttl=10, put 'x' at 0, get('a',9) 'x' dönmeli."
        cache = TTLCache(5, 10)
        cache.put('a', 'x', 0)
        self.assertEqual(cache.get('a', 9), 'x')

    def test_get_at_ttl_raises_keyerror(self):
        """now - yazılma == ttl iken (10 - 0 = 10) get KeyError fırlatır; süresi dolan kayıt silinir."""
        cache = TTLCache(5, 10)
        cache.put('a', 'x', 0)
        with self.assertRaises(KeyError):
            cache.get('a', 10)
        with self.assertRaises(KeyError):
            cache.get('a', 10)

    def test_get_missing_key_raises_keyerror(self):
        """hiç yazılmamış bir anahtar için get KeyError fırlatır."""
        cache = TTLCache(5, 10)
        with self.assertRaises(KeyError):
            cache.get('missing', 0)

    def test_overwrite_renews_expiry(self):
        "Aynı anahtara ikinci put değeri yeni değerle ('new') değiştirmeli ve süreyi yeni now'dan yenilemeli; ttl=10, put 'old' at 0, put 'new' at 5, get at 12 'new' dönmeli."
        cache = TTLCache(5, 10)
        cache.put('a', 'old', 0)
        cache.put('a', 'new', 5)
        self.assertEqual(cache.get('a', 12), 'new')

    def test_get_does_not_renew_write_time(self):
        "Başarılı get yazılma anını değiştirmemeli; ttl=10, put 'x' at 0, get('a',9) 'x' dönmeli, sonra get('a',10) KeyError fırlatmalı."
        cache = TTLCache(5, 10)
        cache.put('a', 'x', 0)
        self.assertEqual(cache.get('a', 9), 'x')
        with self.assertRaises(KeyError):
            cache.get('a', 10)


class EvictionTests(unittest.TestCase):
    def test_get_refreshes_recency(self):
        """Başarılı get anahtarı en son kullanılan yapar; dolu cache'e yeni anahtar gelince okunmayan b silinir."""
        cache = TTLCache(2, 100)
        cache.put('a', 1, 0)
        cache.put('b', 2, 0)
        self.assertEqual(cache.get('a', 1), 1)
        cache.put('c', 3, 2)
        with self.assertRaises(KeyError):
            cache.get('b', 2)
        self.assertEqual(cache.get('a', 2), 1)
        self.assertEqual(cache.get('c', 2), 3)

    def test_new_key_evicts_lru(self):
        """Dolu cache'e yeni anahtar yazılınca süresi dolmamış en uzun süredir kullanılmayan kayıt silinir."""
        cache = TTLCache(2, 100)
        cache.put('a', 1, 0)
        cache.put('b', 2, 0)
        cache.put('c', 3, 0)
        with self.assertRaises(KeyError):
            cache.get('a', 0)
        self.assertEqual(cache.get('b', 0), 2)
        self.assertEqual(cache.get('c', 0), 3)

    def test_overwrite_when_full_does_not_evict(self):
        """Dolu cache'te var olan bir anahtarın üzerine yazmak kayıt silmez."""
        cache = TTLCache(2, 100)
        cache.put('a', 1, 0)
        cache.put('b', 2, 0)
        cache.put('a', 10, 0)
        self.assertEqual(cache.get('b', 0), 2)
        self.assertEqual(cache.get('a', 0), 10)

    def test_write_counts_as_use(self):
        "Üzerine yazma kullanım sayılmalı; capacity=2, ttl=100: put a='a1'@0, b='b1'@0, a='a2'@1, c='c1'@2 sonrası b KeyError vermeli, get('a',2) 'a2' dönmeli."
        cache = TTLCache(2, 100)
        cache.put('a', 'a1', 0)
        cache.put('b', 'b1', 0)
        cache.put('a', 'a2', 1)
        cache.put('c', 'c1', 2)
        with self.assertRaises(KeyError):
            cache.get('b', 2)
        self.assertEqual(cache.get('a', 2), 'a2')

    def test_expired_removed_before_lru(self):
        """Dolu cache'te yeni anahtar için önce süresi dolmuş kayıtlar silinir; süresi dolmamış en eski kayıt korunur."""
        cache = TTLCache(2, 10)
        cache.put('a', 'a', 0)
        cache.put('b', 'b', 5)
        self.assertEqual(cache.get('a', 5), 'a')
        cache.put('c', 'c', 10)
        self.assertEqual(cache.get('b', 10), 'b')
        self.assertEqual(cache.get('c', 10), 'c')
        with self.assertRaises(KeyError):
            cache.get('a', 10)


if __name__ == '__main__':
    unittest.main()
