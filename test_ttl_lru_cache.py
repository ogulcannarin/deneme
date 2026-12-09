import unittest

from ttl_lru_cache import LRUCache


class FakeClock:
    def __init__(self, now=0.0):
        self.now = now

    def __call__(self):
        return self.now


class LRUCacheAcceptanceTest(unittest.TestCase):
    def test_put_then_get_returns_value(self):
        'put ile eklenen anahtar get ile ayni degeri dondurur.'
        cache = LRUCache(2, clock=FakeClock())
        cache.put('a', 'A')
        self.assertEqual(cache.get('a'), 'A')

    def test_get_missing_returns_default_or_none(self):
        'Bulunmayan anahtar icin get verilen varsayilani, varsayilan verilmezse None dondurur.'
        cache = LRUCache(2, clock=FakeClock())
        self.assertIsNone(cache.get('x'))
        self.assertEqual(cache.get('x', 'D'), 'D')

    def test_delete_removes_key(self):
        'delete ile silinen anahtar sonrasinda get ile okunamaz ve varsayilan doner.'
        cache = LRUCache(2, clock=FakeClock())
        cache.put('a', 'A')
        cache.delete('a')
        self.assertEqual(cache.get('a', 'D'), 'D')

    def test_full_cache_evicts_least_recently_used_read(self):
        'Kapasite dolunca, son okunma en eski olan kayit cikarilir; okuma kullanim sayilir.'
        cache = LRUCache(2, clock=FakeClock())
        cache.put('a', 'A')
        cache.put('b', 'B')
        self.assertEqual(cache.get('a'), 'A')
        cache.put('c', 'C')
        self.assertEqual(cache.get('b', 'D'), 'D')
        self.assertEqual(cache.get('a'), 'A')
        self.assertEqual(cache.get('c'), 'C')

    def test_full_cache_evicts_oldest_put_without_reads(self):
        'Okuma yapilmadiginda kapasite asilinca en eski eklenen kayit cikarilir.'
        cache = LRUCache(2, clock=FakeClock())
        cache.put('a', 'A')
        cache.put('b', 'B')
        cache.put('c', 'C')
        self.assertEqual(cache.get('a', 'D'), 'D')
        self.assertEqual(cache.get('b'), 'B')
        self.assertEqual(cache.get('c'), 'C')

    def test_put_existing_key_marks_most_recent(self):
        "LRUCache(capacity, clock=...) ile: put('a','A') sonrası put('a','A2') değeri günceller ve anahtarı en son kullanılan yapar; kapasite aşımında get('b', default) default'u döner, 'a' ve 'c' korunur."
        cache = LRUCache(2, clock=FakeClock())
        cache.put('a', 'A')
        cache.put('b', 'B')
        cache.put('a', 'A2')
        cache.put('c', 'C')
        self.assertEqual(cache.get('b', 'D'), 'D')
        self.assertEqual(cache.get('a'), 'A2')
        self.assertEqual(cache.get('c'), 'C')

    def test_ttl_entry_expires_at_deadline(self):
        'ttl=10 ile eklenen kayit t=9.5 de okunur, t=10 da suresi dolmus sayilir ve varsayilan doner.'
        clock = FakeClock(0.0)
        cache = LRUCache(2, clock=clock)
        cache.put('a', 'V', ttl=10)
        clock.now = 9.5
        self.assertEqual(cache.get('a'), 'V')
        clock.now = 10
        self.assertEqual(cache.get('a', 'D'), 'D')

    def test_put_without_ttl_never_expires(self):
        'ttl verilmeden eklenen kayit cok sonra bile okunabilir.'
        clock = FakeClock(0.0)
        cache = LRUCache(2, clock=clock)
        cache.put('a', 'V')
        clock.now = 1000000.0
        self.assertEqual(cache.get('a'), 'V')

    def test_put_replaces_ttl(self):
        'Var olan anahtara yeniden put, degeri ve ttl degerini degistirir; ttl verilmezse kayit sona ermez.'
        clock = FakeClock(0.0)
        cache = LRUCache(3, clock=clock)
        cache.put('a', 'V', ttl=5)
        cache.put('a', 'W')
        cache.put('b', 'V', ttl=5)
        cache.put('b', 'W', ttl=50)
        clock.now = 10
        self.assertEqual(cache.get('a'), 'W')
        self.assertEqual(cache.get('b'), 'W')

    def test_expired_entry_does_not_occupy_capacity(self):
        'Suresi dolmus kayit kapasiteyi dolu saymaz; onun yerine canli kayitlar cikarilmaz.'
        clock = FakeClock(0.0)
        cache = LRUCache(2, clock=clock)
        cache.put('a', 'A')
        cache.put('b', 'B', ttl=1)
        clock.now = 2
        cache.put('c', 'C')
        self.assertEqual(cache.get('a'), 'A')
        self.assertEqual(cache.get('c'), 'C')

    def test_expired_read_is_miss_and_returns_default(self):
        'Suresi dolmus anahtar okunursa varsayilan doner ve ıska sayilir.'
        clock = FakeClock(0.0)
        cache = LRUCache(2, clock=clock)
        cache.put('a', 'V', ttl=1)
        clock.now = 2
        self.assertIsNone(cache.get('a'))
        self.assertEqual(cache.stats(), {'hits': 0, 'misses': 1})

    def test_stats_counts_hits_and_misses(self):
        'stats sozlugu olusturulduktan sonraki get isabet ve ıska sayilarini hits ve misses anahtarlarinda verir.'
        cache = LRUCache(2, clock=FakeClock())
        self.assertEqual(cache.stats(), {'hits': 0, 'misses': 0})
        cache.put('a', 'A')
        cache.get('a')
        cache.get('a')
        cache.get('x')
        self.assertEqual(cache.stats(), {'hits': 2, 'misses': 1})


if __name__ == '__main__':
    unittest.main()
