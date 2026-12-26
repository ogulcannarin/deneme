import unittest

from link_service import LinkService
from link_api import handle

URL = "https://example.com/a"
URL2 = "http://example.org/b"


class ShortenTests(unittest.TestCase):
    def test_http_url_accepted(self):
        """http:// ile başlayan adres kabul edilir; shorten saklanan kodu döndürür ve resolve adresi verir."""
        s = LinkService()
        code = s.shorten(URL2)
        self.assertIsInstance(code, str)
        self.assertEqual(s.resolve(code), URL2)

    def test_https_url_accepted(self):
        'shorten(URL, "abc") https:// adresini kabul edip "abc" döndürür; resolve("abc") aynı adresi döndürür.'
        s = LinkService()
        self.assertEqual(s.shorten(URL, "abc"), "abc")
        self.assertEqual(s.resolve("abc"), URL)

    def test_url_without_scheme_rejected(self):
        """http:// veya https:// ile başlamayan adres ValueError verir."""
        s = LinkService()
        for bad in ["example.com", "ftp://x.y", ""]:
            with self.subTest(url=bad):
                with self.assertRaises(ValueError):
                    s.shorten(bad)

    def test_shorten_returns_stored_code(self):
        'shorten(URL, "xyz9") "xyz9" döndürür; resolve("xyz9") o adresi döndürür.'
        s = LinkService()
        self.assertEqual(s.shorten(URL, "xyz9"), "xyz9")
        self.assertEqual(s.resolve("xyz9"), URL)

    def test_code_length_3_accepted(self):
        '3 karakterlik küçük harf kod "abc" kabul edilir; shorten(URL, "abc") "abc" döndürür.'
        s = LinkService()
        self.assertEqual(s.shorten(URL, "abc"), "abc")

    def test_code_length_12_accepted(self):
        '12 karakterlik küçük harf kod "abcdefghijkl" kabul edilir; shorten(URL, "abcdefghijkl") aynı kodu döndürür.'
        s = LinkService()
        self.assertEqual(s.shorten(URL, "abcdefghijkl"), "abcdefghijkl")

    def test_code_length_2_rejected(self):
        """2 karakterlik kod ValueError verir."""
        s = LinkService()
        with self.assertRaises(ValueError):
            s.shorten(URL, "ab")

    def test_code_length_13_rejected(self):
        """13 karakterlik kod ValueError verir."""
        s = LinkService()
        with self.assertRaises(ValueError):
            s.shorten(URL, "abcdefghijklm")

    def test_code_uppercase_rejected(self):
        """Büyük harf içeren kod ValueError verir."""
        s = LinkService()
        with self.assertRaises(ValueError):
            s.shorten(URL, "ABC")

    def test_code_symbol_or_space_rejected(self):
        """Harf ve rakam dışında karakter (tire, boşluk, alt çizgi) içeren kod ValueError verir."""
        s = LinkService()
        for bad in ["ab-c", "ab c", "ab_c"]:
            with self.subTest(code=bad):
                with self.assertRaises(ValueError):
                    s.shorten(URL, bad)

    def test_code_digits_accepted(self):
        'Yalnız rakamlardan oluşan "123" kodu kabul edilir; shorten(URL, "123") "123" döndürür ve resolve("123") adresi döndürür.'
        s = LinkService()
        self.assertEqual(s.shorten(URL, "123"), "123")
        self.assertEqual(s.resolve("123"), URL)

    def test_duplicate_code_rejected(self):
        """Kullanımda olan kod ValueError verir ve eski bağlantı değişmez."""
        s = LinkService()
        s.shorten(URL, "abc")
        with self.assertRaises(ValueError):
            s.shorten(URL2, "abc")
        self.assertEqual(s.resolve("abc"), URL)

    def test_auto_code_sequence(self):
        """Kod verilmezse (None dahil) ilk kod lnk1, sonraki lnk2 olarak üretilir."""
        s = LinkService()
        self.assertEqual(s.shorten(URL), "lnk1")
        self.assertEqual(s.shorten(URL, None), "lnk2")

    def test_auto_code_skips_used(self):
        "Otomatik kod üretimi kullanımdaki kodu atlamalı: lnk2 doluyken ilk shorten lnk1, sonraki lnk3 döndürmeli; kodlar 'lnk1' ve 'lnk3' metin olarak verilir."
        s = LinkService()
        s.shorten(URL, "lnk2")
        self.assertEqual(s.shorten(URL), "lnk1")
        self.assertEqual(s.shorten(URL), "lnk3")


class ServiceTests(unittest.TestCase):
    def test_resolve_returns_url_and_counts(self):
        """resolve adresi döndürür ve her çağrıda tıklanma sayısını 1 artırır; diğer kodlar etkilenmez."""
        s = LinkService()
        s.shorten(URL, "abc")
        s.shorten(URL2, "def")
        self.assertEqual(s.resolve("abc"), URL)
        self.assertEqual(s.resolve("abc"), URL)
        self.assertEqual(s.hits("abc"), 2)
        self.assertEqual(s.hits("def"), 0)

    def test_resolve_unknown_keyerror(self):
        """Bilinmeyen kod için resolve KeyError verir."""
        s = LinkService()
        with self.assertRaises(KeyError):
            s.resolve("nope")

    def test_hits_starts_at_zero_and_is_read_only(self):
        """Yeni kodun tıklanma sayısı 0'dır ve hits sayıyı değiştirmez."""
        s = LinkService()
        s.shorten(URL, "abc")
        self.assertEqual(s.hits("abc"), 0)
        self.assertEqual(s.hits("abc"), 0)

    def test_hits_unknown_keyerror(self):
        """Bilinmeyen kod için hits KeyError verir."""
        s = LinkService()
        with self.assertRaises(KeyError):
            s.hits("nope")

    def test_delete_removes_code(self):
        """delete kodu siler; sonrasında resolve ve hits KeyError verir."""
        s = LinkService()
        s.shorten(URL, "abc")
        self.assertIsNone(s.delete("abc"))
        with self.assertRaises(KeyError):
            s.resolve("abc")
        with self.assertRaises(KeyError):
            s.hits("abc")

    def test_delete_unknown_keyerror(self):
        """Bilinmeyen kod için delete KeyError verir."""
        s = LinkService()
        with self.assertRaises(KeyError):
            s.delete("nope")


class ApiPostTests(unittest.TestCase):
    def test_post_valid_returns_201(self):
        """Geçerli gövde ile POST /links 201 ve {\"code\": kod} döndürür; kod bağlantıyı saklar."""
        s = LinkService()
        status, body = handle(s, "POST", "/links", {"url": URL})
        self.assertEqual(status, 201)
        self.assertEqual(set(body.keys()), {"code"})
        self.assertEqual(s.resolve(body["code"]), URL)

    def test_post_with_code_returns_201_and_code(self):
        """code verilen POST, 201 ve aynı kodu {\"code\": ...} içinde döndürür."""
        s = LinkService()
        status, body = handle(s, "POST", "/links", {"url": URL, "code": "mycode"})
        self.assertEqual((status, body), (201, {"code": "mycode"}))

    def test_post_missing_url_400(self):
        """url alanı eksikse POST handle (status, body) demetinde 400 döndürür."""
        s = LinkService()
        status, body = handle(s, "POST", "/links", {})
        self.assertEqual(status, 400)

    def test_post_no_body_400(self):
        """Gövde yoksa (None) POST 400 döndürür."""
        s = LinkService()
        status, body = handle(s, "POST", "/links")
        self.assertEqual(status, 400)

    def test_post_invalid_url_400(self):
        """http:// veya https:// olmayan url ile POST handle (status, body) demetinde 400 döndürür."""
        s = LinkService()
        status, body = handle(s, "POST", "/links", {"url": "example.com"})
        self.assertEqual(status, 400)

    def test_post_invalid_code_400(self):
        """Geçersiz biçimde code ile POST handle (status, body) demetinde 400 döndürür."""
        s = LinkService()
        status, body = handle(s, "POST", "/links", {"url": URL, "code": "ab"})
        self.assertEqual(status, 400)

    def test_post_duplicate_code_400(self):
        """Kullanımda olan code ile POST handle (status, body) demetinde 400 döndürür ve hata gövdesi {\"error\": metin} biçimindedir."""
        s = LinkService()
        self.assertEqual(handle(s, "POST", "/links", {"url": URL, "code": "abc"})[0], 201)
        status, body = handle(s, "POST", "/links", {"url": URL2, "code": "abc"})
        self.assertEqual(status, 400)
        self.assertIn("error", body)


class ApiRouteTests(unittest.TestCase):
    def test_get_redirects_and_counts_hit(self):
        """GET /links/<kod> 302 ve {\"location\": adres} döndürür ve tıklanma sayısını 1 artırır."""
        s = LinkService()
        s.shorten(URL, "abc")
        status, body = handle(s, "GET", "/links/abc")
        self.assertEqual((status, body), (302, {"location": URL}))
        self.assertEqual(s.hits("abc"), 1)

    def test_get_unknown_404(self):
        """Bilinmeyen kod için GET /links/<kod> 404 döndürür."""
        s = LinkService()
        status, body = handle(s, "GET", "/links/nope")
        self.assertEqual(status, 404)

    def test_stats_returns_url_and_hits(self):
        """GET /links/<kod>/stats 200 ve {\"code\": kod, \"url\": adres, \"hits\": sayı} döndürür."""
        s = LinkService()
        s.shorten(URL, "abc")
        handle(s, "GET", "/links/abc")
        handle(s, "GET", "/links/abc")
        status, body = handle(s, "GET", "/links/abc/stats")
        self.assertEqual((status, body), (200, {"code": "abc", "url": URL, "hits": 2}))

    def test_stats_body_has_exact_keys(self):
        "GET /links/<code>/stats 200 döndürür; gövde tam olarak 'code', 'url', 'hits' anahtarlarına sahip sözlük olmalı; code istenen kod (örn. 'def'), url saklanan adres, hits tamsayı sayaç."
        s = LinkService()
        s.shorten(URL2, "def")
        handle(s, "GET", "/links/def")
        status, body = handle(s, "GET", "/links/def/stats")
        self.assertEqual(status, 200)
        self.assertEqual(set(body.keys()), {"code", "url", "hits"})
        self.assertEqual(body["code"], "def")
        self.assertEqual(body["url"], URL2)
        self.assertEqual(body["hits"], 1)

    def test_stats_does_not_count_hit(self):
        """stats çağrısı tıklanma sayısını artırmaz."""
        s = LinkService()
        s.shorten(URL, "abc")
        handle(s, "GET", "/links/abc/stats")
        handle(s, "GET", "/links/abc/stats")
        self.assertEqual(s.hits("abc"), 0)

    def test_stats_unknown_404(self):
        """Bilinmeyen kod için GET /links/<kod>/stats 404 döndürür."""
        s = LinkService()
        status, body = handle(s, "GET", "/links/nope/stats")
        self.assertEqual(status, 404)

    def test_delete_200_returns_deleted_code(self):
        """DELETE /links/<kod> başarılıysa 200 ve {\"deleted\": kod} döndürür ve kodu siler."""
        s = LinkService()
        s.shorten(URL, "abc")
        self.assertEqual(handle(s, "DELETE", "/links/abc"), (200, {"deleted": "abc"}))
        with self.assertRaises(KeyError):
            s.resolve("abc")
        status, body = handle(s, "GET", "/links/abc")
        self.assertEqual(status, 404)

    def test_delete_unknown_404(self):
        """Bilinmeyen kod için DELETE /links/<kod> 404 döndürür."""
        s = LinkService()
        status, body = handle(s, "DELETE", "/links/nope")
        self.assertEqual(status, 404)

    def test_unknown_route_404(self):
        """Tanımsız yöntem veya yol 404 döndürür."""
        s = LinkService()
        s.shorten(URL, "abc")
        for method, path in [("PUT", "/links/abc"), ("PATCH", "/links"), ("GET", "/links"),
                             ("DELETE", "/links"), ("GET", "/other"), ("GET", "/links/abc/x/y"),
                             ("POST", "/links/abc")]:
            with self.subTest(method=method, path=path):
                status, body = handle(s, method, path)
                self.assertEqual(status, 404)

    def test_method_case_sensitive_404(self):
        """Yöntem adı tam eşleşir: küçük harfli 'get' 404 döndürür ve tıklanma sayısını artırmaz."""
        s = LinkService()
        s.shorten(URL, "abc")
        status, body = handle(s, "get", "/links/abc")
        self.assertEqual(status, 404)
        self.assertEqual(s.hits("abc"), 0)

    def test_error_body_has_error_text(self):
        """Her hata yanıtının gövdesi yalnız 'error' anahtarı içerir ve değeri boş olmayan metindir."""
        s = LinkService()
        s.shorten(URL, "abc")
        cases = [
            ("POST", "/links", {}),
            ("GET", "/links/nope", None),
            ("GET", "/links/nope/stats", None),
            ("DELETE", "/links/nope", None),
            ("PUT", "/links", None),
        ]
        for method, path, body in cases:
            with self.subTest(method=method, path=path):
                status, resp = handle(s, method, path, body)
                self.assertEqual(set(resp.keys()), {"error"})
                self.assertIsInstance(resp["error"], str)
                self.assertTrue(len(resp["error"]) > 0)


class UpdateUrlTests(unittest.TestCase):
    def test_update_url_changes_target(self):
        """update_url mevcut kodun adresini değiştirir, None döndürür; resolve yeni adresi verir."""
        s = LinkService()
        s.shorten(URL, 'abc')
        self.assertIsNone(s.update_url('abc', URL2))
        self.assertEqual(s.resolve('abc'), URL2)

    def test_update_url_keeps_hits(self):
        """update_url tıklanma sayısını değiştirmez: önce 2 tıklanma varsa güncellemeden sonra hits 2 kalır."""
        s = LinkService()
        s.shorten(URL, 'abc')
        s.resolve('abc')
        s.resolve('abc')
        s.update_url('abc', URL2)
        self.assertEqual(s.hits('abc'), 2)

    def test_update_url_unknown_keyerror(self):
        """Olmayan kod için update_url KeyError verir."""
        s = LinkService()
        with self.assertRaises(KeyError):
            s.update_url('nope', URL2)

    def test_update_url_invalid_keeps_old(self):
        """http:// veya https:// ile başlamayan adres ValueError verir ve eski adres aynen kalır."""
        s = LinkService()
        s.shorten(URL, 'abc')
        for bad in ['example.com', 'ftp://x.y', '']:
            with self.subTest(url=bad):
                with self.assertRaises(ValueError):
                    s.update_url('abc', bad)
        self.assertEqual(s.resolve('abc'), URL)

    def test_update_url_unknown_code_checked_first(self):
        "LinkService.update_url('nope', 'example.com') on a store without that code raises KeyError (the missing code is checked before the invalid address, which would otherwise raise ValueError)."
        s = LinkService()
        with self.assertRaises(KeyError):
            s.update_url('nope', 'example.com')


class ResetHitsTests(unittest.TestCase):
    def test_reset_hits_returns_previous_and_zeroes(self):
        """reset_hits önceki tıklanma sayısını döndürür ve sayıyı 0 yapar."""
        s = LinkService()
        s.shorten(URL, 'abc')
        s.resolve('abc')
        s.resolve('abc')
        s.resolve('abc')
        self.assertEqual(s.reset_hits('abc'), 3)
        self.assertEqual(s.hits('abc'), 0)

    def test_reset_hits_zero_count_returns_zero(self):
        """Hiç tıklanmamış kod için reset_hits 0 döndürür."""
        s = LinkService()
        s.shorten(URL, 'abc')
        self.assertEqual(s.reset_hits('abc'), 0)
        self.assertEqual(s.hits('abc'), 0)

    def test_reset_hits_unknown_keyerror(self):
        """Olmayan kod için reset_hits KeyError verir."""
        s = LinkService()
        with self.assertRaises(KeyError):
            s.reset_hits('nope')

    def test_reset_hits_leaves_other_codes(self):
        """reset_hits yalnız verilen kodu etkiler; diğer kodların sayısı aynı kalır."""
        s = LinkService()
        s.shorten(URL, 'abc')
        s.shorten(URL2, 'def')
        s.resolve('def')
        s.resolve('def')
        s.resolve('abc')
        s.reset_hits('abc')
        self.assertEqual(s.hits('def'), 2)


class TopTests(unittest.TestCase):
    def _build(self, counts):
        s = LinkService()
        for code, count in counts.items():
            s.shorten(URL, code)
            for _ in range(count):
                s.resolve(code)
        return s

    def test_top_orders_by_hits_then_code(self):
        """top çoktan aza sıralar; eşit tıklanmada kod alfabetik sıralanır."""
        s = self._build({'bbb': 2, 'aaa': 2, 'ccc': 5, 'ddd': 0})
        self.assertEqual(s.top(3), [('ccc', 5), ('aaa', 2), ('bbb', 2)])

    def test_top_limits_to_n(self):
        """top(1) en çok tıklanan tek kodu [(kod, tıklanma)] olarak döndürür."""
        s = self._build({'bbb': 2, 'aaa': 2, 'ccc': 5, 'ddd': 0})
        self.assertEqual(s.top(1), [('ccc', 5)])

    def test_top_returns_all_when_fewer_than_n(self):
        """Kod sayısı n'den azsa top hepsini verir; sıfır tıklanmalı kodlar dahildir."""
        s = self._build({'aaa': 1, 'bbb': 0})
        self.assertEqual(s.top(5), [('aaa', 1), ('bbb', 0)])

    def test_top_n_equal_to_count(self):
        """n tam kod sayısına eşitse top hepsini verir."""
        s = self._build({'aaa': 1, 'bbb': 0})
        self.assertEqual(s.top(2), [('aaa', 1), ('bbb', 0)])

    def test_top_empty_service(self):
        """Hiç kod yokken top boş liste döndürür."""
        s = LinkService()
        self.assertEqual(s.top(3), [])

    def test_top_rejects_non_positive_or_string(self):
        """n pozitif tam sayı değilse (0, negatif, metin) top ValueError verir."""
        s = self._build({'aaa': 1})
        for bad in [0, -1, '3']:
            with self.subTest(n=bad):
                with self.assertRaises(ValueError):
                    s.top(bad)


class ApiPatchTests(unittest.TestCase):
    def test_patch_updates_link(self):
        """PATCH /links/<kod> geçerli gövdeyle handle (status, body) demetini (200, {'code': kod, 'url': yeni adres}) olarak döndürür; adres değişir."""
        s = LinkService()
        s.shorten(URL, 'abc')
        self.assertEqual(handle(s, 'PATCH', '/links/abc', {'url': URL2}), (200, {'code': 'abc', 'url': URL2}))
        self.assertEqual(s.get_url('abc'), URL2)

    def test_patch_keeps_hits(self):
        "PATCH /links/<code> (status, body) döndürür ve tıklanma sayısını değiştirmez; GET /links/<code>/stats gövdesi 'hits' anahtarıyla tıklanma sayısını içerir."
        s = LinkService()
        s.shorten(URL, 'abc')
        handle(s, 'GET', '/links/abc')
        handle(s, 'PATCH', '/links/abc', {'url': URL2})
        status, body = handle(s, 'GET', '/links/abc/stats')
        self.assertEqual(body['hits'], 1)

    def test_patch_unknown_404_before_body(self):
        """Handle (status, body) demetini döndürür; olmayan kod PATCH 404 verir; gövde kontrol edilmeden önce denetlenir (gövde yok ya da geçersiz olsa da)."""
        s = LinkService()
        status, body = handle(s, 'PATCH', '/links/nope', None)
        self.assertEqual(status, 404)
        status, body = handle(s, 'PATCH', '/links/nope', {'url': 'example.com'})
        self.assertEqual(status, 404)
        self.assertIn('error', body)

    def test_patch_non_object_body_400(self):
        """Gövde sözlük değilse PATCH handle (status, body) demetinde 400 ve {'error': metin} döndürür."""
        s = LinkService()
        s.shorten(URL, 'abc')
        for body in [None, [URL2]]:
            with self.subTest(body=body):
                status, resp = handle(s, 'PATCH', '/links/abc', body)
                self.assertEqual(status, 400)
                self.assertEqual(set(resp.keys()), {'error'})
                self.assertTrue(len(resp['error']) > 0)

    def test_patch_missing_url_400(self):
        """url alanı yoksa PATCH handle (status, body) demetinde 400 döndürür ve adres değişmez."""
        s = LinkService()
        s.shorten(URL, 'abc')
        status, resp = handle(s, 'PATCH', '/links/abc', {'link': URL2})
        self.assertEqual(status, 400)
        self.assertEqual(s.get_url('abc'), URL)

    def test_patch_invalid_url_400(self):
        """http:// veya https:// olmayan ya da metin olmayan url ile PATCH handle (status, body) demetinde 400 döndürür; adres değişmez."""
        s = LinkService()
        s.shorten(URL, 'abc')
        for bad in ['example.com', 5]:
            with self.subTest(url=bad):
                status, resp = handle(s, 'PATCH', '/links/abc', {'url': bad})
                self.assertEqual(status, 400)
                self.assertEqual(set(resp.keys()), {'error'})
                self.assertTrue(len(resp['error']) > 0)
        self.assertEqual(s.get_url('abc'), URL)


class ApiResetTests(unittest.TestCase):
    def test_reset_returns_previous(self):
        """POST /links/<kod>/reset 200 ve {'code': kod, 'hits': 0, 'previous': önceki sayı} döndürür ve sayıyı sıfırlar."""
        s = LinkService()
        s.shorten(URL, 'abc')
        handle(s, 'GET', '/links/abc')
        handle(s, 'GET', '/links/abc')
        handle(s, 'GET', '/links/abc')
        self.assertEqual(handle(s, 'POST', '/links/abc/reset'), (200, {'code': 'abc', 'hits': 0, 'previous': 3}))
        self.assertEqual(s.hits('abc'), 0)

    def test_reset_zero_previous(self):
        """Tıklanmamış kodda reset previous 0 döndürür."""
        s = LinkService()
        s.shorten(URL, 'abc')
        self.assertEqual(handle(s, 'POST', '/links/abc/reset'), (200, {'code': 'abc', 'hits': 0, 'previous': 0}))

    def test_reset_unknown_404(self):
        """Olmayan kod için POST /links/<kod>/reset 404 ve boş olmayan 'error' metni döndürür."""
        s = LinkService()
        status, resp = handle(s, 'POST', '/links/nope/reset')
        self.assertEqual(status, 404)
        self.assertEqual(set(resp.keys()), {'error'})
        self.assertTrue(len(resp['error']) > 0)

    def test_reset_other_methods_404(self):
        """Reset yolunda POST dışındaki yöntemler 404 döndürür ve tıklanma sayısını değiştirmez."""
        s = LinkService()
        s.shorten(URL, 'abc')
        handle(s, 'GET', '/links/abc')
        for method in ['GET', 'DELETE', 'PATCH']:
            with self.subTest(method=method):
                status, resp = handle(s, method, '/links/abc/reset')
                self.assertEqual(status, 404)
        self.assertEqual(s.hits('abc'), 1)


class MaxHitsTests(unittest.TestCase):
    def test_max_hits_positive_int_accepted(self):
        "shorten(url, 'abc', max_hits=1) ve shorten(url2, 'def', max_hits=5) kodu ('abc', 'def') döndürür; remaining('def') 5 verir. Pozitif tam sayılar (1 dahil) kabul edilir."
        s = LinkService()
        self.assertEqual(s.shorten(URL, 'abc', max_hits=1), 'abc')
        self.assertEqual(s.shorten(URL2, 'def', max_hits=5), 'def')
        self.assertEqual(s.remaining('def'), 5)

    def test_max_hits_invalid_rejected(self):
        """max_hits pozitif tam sayı değilse (0, -1, '3', 1.5, True, False) shorten ValueError verir."""
        s = LinkService()
        for bad in [0, -1, '3', 1.5, True, False]:
            with self.subTest(max_hits=bad):
                with self.assertRaises(ValueError):
                    s.shorten(URL, 'abc', max_hits=bad)

    def test_max_hits_invalid_creates_no_link(self):
        "shorten(url, 'abc', max_hits=0) ValueError verir ve 'abc' kodunu oluşturmaz; sonra shorten(url, 'abc') 'abc' döndürür ve remaining('abc') None olur."
        s = LinkService()
        with self.assertRaises(ValueError):
            s.shorten(URL, 'abc', max_hits=0)
        self.assertEqual(s.shorten(URL, 'abc'), 'abc')
        self.assertIsNone(s.remaining('abc'))

    def test_max_hits_none_is_unlimited(self):
        """max_hits None verilirse bağlantı sınırsızdır: remaining None döndürür ve birçok kez açılır."""
        s = LinkService()
        s.shorten(URL, 'abc', max_hits=None)
        self.assertIsNone(s.remaining('abc'))
        for _ in range(5):
            self.assertEqual(s.resolve('abc'), URL)
        self.assertEqual(s.hits('abc'), 5)

    def test_max_hits_omitted_is_unlimited(self):
        """max_hits hiç verilmezse bağlantı sınırsızdır: remaining None döndürür ve birçok kez açılır."""
        s = LinkService()
        s.shorten(URL, 'abc')
        self.assertIsNone(s.remaining('abc'))
        for _ in range(5):
            self.assertEqual(s.resolve('abc'), URL)
        self.assertEqual(s.hits('abc'), 5)

    def test_limited_link_opens_exactly_max_hits(self):
        """max_hits=3 olan bağlantı tam 3 kez açılır; 4. resolve ValueError verir."""
        s = LinkService()
        s.shorten(URL, 'abc', max_hits=3)
        for _ in range(3):
            self.assertEqual(s.resolve('abc'), URL)
        with self.assertRaises(ValueError):
            s.resolve('abc')

    def test_max_hits_one_allows_single_open(self):
        """max_hits=1 bağlantı bir kez açılır; ikinci resolve ValueError verir."""
        s = LinkService()
        s.shorten(URL, 'abc', max_hits=1)
        self.assertEqual(s.resolve('abc'), URL)
        with self.assertRaises(ValueError):
            s.resolve('abc')

    def test_exhausted_resolve_does_not_count(self):
        """Hakkı biten bağlantıda resolve ValueError verir ve tıklanma sayısını artırmaz; sayı max_hits'te kalır."""
        s = LinkService()
        s.shorten(URL, 'abc', max_hits=2)
        s.resolve('abc')
        s.resolve('abc')
        for _ in range(2):
            with self.assertRaises(ValueError):
                s.resolve('abc')
        self.assertEqual(s.hits('abc'), 2)

    def test_linkexhausted_is_exception_class(self):
        """Hakkı biten bağlantıda resolve ValueError verir ve mesajı 'link has no remaining hits' olur."""
        s = LinkService()
        s.shorten(URL, 'abc', max_hits=1)
        s.resolve('abc')
        with self.assertRaises(ValueError) as cm:
            s.resolve('abc')
        self.assertEqual(str(cm.exception), 'link has no remaining hits')

    def test_remaining_counts_down(self):
        """remaining kalan hakkı verir: max_hits=3 için 3, bir açılıştan sonra 2, üç açılıştan sonra 0."""
        s = LinkService()
        s.shorten(URL, 'abc', max_hits=3)
        self.assertEqual(s.remaining('abc'), 3)
        s.resolve('abc')
        self.assertEqual(s.remaining('abc'), 2)
        s.resolve('abc')
        s.resolve('abc')
        self.assertEqual(s.remaining('abc'), 0)

    def test_remaining_unknown_keyerror(self):
        """Bilinmeyen kod için remaining KeyError verir."""
        s = LinkService()
        with self.assertRaises(KeyError):
            s.remaining('nope')

    def test_remaining_does_not_change_hits(self):
        """remaining tıklanma sayısını değiştirmez."""
        s = LinkService()
        s.shorten(URL, 'abc', max_hits=3)
        s.remaining('abc')
        s.remaining('abc')
        self.assertEqual(s.hits('abc'), 0)

    def test_reset_hits_renews_allowance(self):
        """reset_hits hakkı yeniler: max_hits=2 bağlantı tükendikten sonra sıfırlanınca yeniden 2 kez açılır."""
        s = LinkService()
        s.shorten(URL, 'abc', max_hits=2)
        s.resolve('abc')
        s.resolve('abc')
        with self.assertRaises(ValueError):
            s.resolve('abc')
        s.reset_hits('abc')
        self.assertEqual(s.remaining('abc'), 2)
        self.assertEqual(s.resolve('abc'), URL)
        self.assertEqual(s.resolve('abc'), URL)
        with self.assertRaises(ValueError):
            s.resolve('abc')

    def test_delete_then_unlimited_recreate(self):
        """Silinen kod sınırsız olarak yeniden oluşturulursa eski sınır taşınmaz: remaining None ve birçok açılış."""
        s = LinkService()
        s.shorten(URL, 'abc', max_hits=1)
        s.resolve('abc')
        s.delete('abc')
        s.shorten(URL2, 'abc')
        self.assertIsNone(s.remaining('abc'))
        for _ in range(3):
            self.assertEqual(s.resolve('abc'), URL2)

    def test_max_hits_applies_per_code(self):
        """Sınırlı bir kod, aynı serviste duran sınırsız kodları etkilemez."""
        s = LinkService()
        s.shorten(URL, 'abc', max_hits=1)
        s.shorten(URL2, 'def')
        s.resolve('abc')
        self.assertEqual(s.resolve('def'), URL2)
        self.assertEqual(s.resolve('def'), URL2)
        self.assertIsNone(s.remaining('def'))


class MaxHitsApiTests(unittest.TestCase):
    def test_api_post_max_hits_201(self):
        """POST /links max_hits=2 ile 201 ve {'code': kod} döndürür; kalan hak 2 olur."""
        s = LinkService()
        status, body = handle(s, 'POST', '/links', {'url': URL, 'code': 'abc', 'max_hits': 2})
        self.assertEqual((status, body), (201, {'code': 'abc'}))
        self.assertEqual(s.remaining('abc'), 2)

    def test_api_post_max_hits_null_is_unlimited(self):
        """POST /links gövdesinde max_hits null ise alan verilmemiş sayılır: 201 döner ve bağlantı sınırsızdır."""
        s = LinkService()
        status, body = handle(s, 'POST', '/links', {'url': URL, 'code': 'abc', 'max_hits': None})
        self.assertEqual((status, body), (201, {'code': 'abc'}))
        self.assertIsNone(s.remaining('abc'))

    def test_api_post_invalid_max_hits_400(self):
        """POST /links geçersiz max_hits ile 400 ve boş olmayan 'error' metni döndürür; bağlantı oluşmaz."""
        s = LinkService()
        for bad in [0, -1, '3', True, 1.5]:
            with self.subTest(max_hits=bad):
                status, body = handle(s, 'POST', '/links', {'url': URL, 'code': 'abc', 'max_hits': bad})
                self.assertEqual(status, 400)
                self.assertEqual(set(body.keys()), {'error'})
                self.assertTrue(len(body['error']) > 0)
        self.assertEqual(handle(s, 'GET', '/links/abc')[0], 404)

    def test_api_get_last_allowed_302(self):
        """max_hits=1 bağlantıda ilk GET /links/<kod> 302 ve {'location': adres} döndürür."""
        s = LinkService()
        s.shorten(URL, 'abc', max_hits=1)
        self.assertEqual(handle(s, 'GET', '/links/abc'), (302, {'location': URL}))

    def test_api_get_exhausted_410(self):
        """Hakkı biten bağlantıda GET /links/<kod> 410 döndürür; gövde yalnız boş olmayan 'error' metnidir."""
        s = LinkService()
        s.shorten(URL, 'abc', max_hits=1)
        handle(s, 'GET', '/links/abc')
        status, body = handle(s, 'GET', '/links/abc')
        self.assertEqual(status, 410)
        self.assertEqual(set(body.keys()), {'error'})
        self.assertIsInstance(body['error'], str)
        self.assertTrue(len(body['error']) > 0)

    def test_api_410_does_not_count(self):
        """410 yanıtı tıklanma sayısını artırmaz; stats hits max_hits değerinde kalır."""
        s = LinkService()
        s.shorten(URL, 'abc', max_hits=1)
        handle(s, 'GET', '/links/abc')
        handle(s, 'GET', '/links/abc')
        handle(s, 'GET', '/links/abc')
        status, body = handle(s, 'GET', '/links/abc/stats')
        self.assertEqual(body['hits'], 1)

    def test_api_stats_remaining_for_limited(self):
        """Sınırlı bağlantının stats yanıtı code, url, hits ve remaining alanlarını içerir; remaining kalan hakkı verir."""
        s = LinkService()
        s.shorten(URL, 'abc', max_hits=2)
        handle(s, 'GET', '/links/abc')
        status, body = handle(s, 'GET', '/links/abc/stats')
        self.assertEqual(status, 200)
        self.assertEqual(body, {'code': 'abc', 'url': URL, 'hits': 1, 'remaining': 1})
        handle(s, 'GET', '/links/abc')
        status, body = handle(s, 'GET', '/links/abc/stats')
        self.assertEqual(body['remaining'], 0)

    def test_api_stats_unlimited_keys_unchanged(self):
        """Sınırsız bağlantının stats yanıtı tam olarak code, url, hits anahtarlarını içerir; remaining yoktur."""
        s = LinkService()
        s.shorten(URL, 'abc')
        status, body = handle(s, 'GET', '/links/abc/stats')
        self.assertEqual(status, 200)
        self.assertEqual(set(body.keys()), {'code', 'url', 'hits'})

    def test_api_reset_renews_allowance(self):
        """POST /links/<kod>/reset sonrası tükenmiş bağlantı yeniden açılabilir: GET 302 döndürür."""
        s = LinkService()
        s.shorten(URL, 'abc', max_hits=1)
        handle(s, 'GET', '/links/abc')
        self.assertEqual(handle(s, 'GET', '/links/abc')[0], 410)
        self.assertEqual(handle(s, 'POST', '/links/abc/reset')[0], 200)
        self.assertEqual(handle(s, 'GET', '/links/abc'), (302, {'location': URL}))


class DisableServiceTests(unittest.TestCase):
    def test_disable_keeps_url_and_code(self):
        """disable None döndürür; kod saklı kalır, adresi değişmez ve tıklanma sayısı 0 kalır."""
        s = LinkService()
        s.shorten(URL, 'abc')
        self.assertIsNone(s.disable('abc'))
        self.assertEqual(s.get_url('abc'), URL)
        self.assertEqual(s.hits('abc'), 0)

    def test_disabled_resolve_raises_valueerror(self):
        """Kapalı kodda resolve ValueError verir."""
        s = LinkService()
        s.shorten(URL, 'abc')
        s.disable('abc')
        with self.assertRaises(ValueError):
            s.resolve('abc')

    def test_disabled_refused_resolve_does_not_count(self):
        """Kapalı koda yapılan resolve denemeleri tıklanma sayısını artırmaz; kapatma da sayıyı değiştirmez."""
        s = LinkService()
        s.shorten(URL, 'abc')
        s.resolve('abc')
        s.resolve('abc')
        s.disable('abc')
        self.assertEqual(s.hits('abc'), 2)
        for _ in range(2):
            with self.assertRaises(ValueError):
                s.resolve('abc')
        self.assertEqual(s.hits('abc'), 2)

    def test_disabled_limited_link_keeps_remaining(self):
        """Kapalı sınırlı bağlantıda reddedilen resolve kalan hakkı (remaining) değiştirmez."""
        s = LinkService()
        s.shorten(URL, 'abc', max_hits=2)
        s.disable('abc')
        with self.assertRaises(ValueError):
            s.resolve('abc')
        self.assertEqual(s.remaining('abc'), 2)

    def test_enable_restores_resolve(self):
        """enable None döndürür; kapalı kod yeniden açılır, resolve aynı adresi döndürür ve sayıyı 1 artırır."""
        s = LinkService()
        s.shorten(URL, 'abc')
        s.disable('abc')
        self.assertIsNone(s.enable('abc'))
        self.assertEqual(s.resolve('abc'), URL)
        self.assertEqual(s.hits('abc'), 1)

    def test_disable_affects_only_that_code(self):
        """Bir kodu kapatmak diğer kodların açık kalmasını ve sayılarını etkilemez."""
        s = LinkService()
        s.shorten(URL, 'abc')
        s.shorten(URL2, 'def')
        s.disable('abc')
        self.assertEqual(s.resolve('def'), URL2)
        self.assertEqual(s.hits('def'), 1)

    def test_disable_unknown_keyerror(self):
        """Olmayan kod için disable KeyError verir."""
        s = LinkService()
        with self.assertRaises(KeyError):
            s.disable('nope')

    def test_enable_unknown_keyerror(self):
        """Olmayan kod için enable KeyError verir."""
        s = LinkService()
        with self.assertRaises(KeyError):
            s.enable('nope')

    def test_is_disabled_states(self):
        """Yeni kod açıktır (is_disabled False); disable sonrası True, enable sonrası yeniden False döner."""
        s = LinkService()
        s.shorten(URL, 'abc')
        self.assertIs(s.is_disabled('abc'), False)
        s.disable('abc')
        self.assertIs(s.is_disabled('abc'), True)
        s.enable('abc')
        self.assertIs(s.is_disabled('abc'), False)

    def test_is_disabled_unknown_keyerror(self):
        """Olmayan kod için is_disabled KeyError verir."""
        s = LinkService()
        with self.assertRaises(KeyError):
            s.is_disabled('nope')

    def test_delete_recreate_starts_enabled(self):
        """Kapalı kod silinip yeniden oluşturulursa açık başlar: resolve yeni adresi döndürür."""
        s = LinkService()
        s.shorten(URL, 'abc')
        s.disable('abc')
        s.delete('abc')
        s.shorten(URL2, 'abc')
        self.assertIs(s.is_disabled('abc'), False)
        self.assertEqual(s.resolve('abc'), URL2)


class DisableApiTests(unittest.TestCase):
    def test_api_disabled_get_410(self):
        """Kapalı kodda GET /links/<kod> 410 ve tam olarak {'error': 'link is disabled'} döndürür; location yoktur."""
        s = LinkService()
        s.shorten(URL, 'abc')
        s.disable('abc')
        self.assertEqual(handle(s, 'GET', '/links/abc'), (410, {'error': 'link is disabled'}))

    def test_api_disabled_precedes_exhausted(self):
        """Hem kapalı hem hakkı bitmiş kodda GET 410 ve {'error': 'link is disabled'} döndürür."""
        s = LinkService()
        s.shorten(URL, 'abc', max_hits=1)
        handle(s, 'GET', '/links/abc')
        s.disable('abc')
        self.assertEqual(handle(s, 'GET', '/links/abc'), (410, {'error': 'link is disabled'}))

    def test_api_disable_returns_200(self):
        """POST /links/<kod>/disable 200 ve {'code': kod, 'disabled': True} döndürür; sonraki GET 410 verir."""
        s = LinkService()
        s.shorten(URL, 'abc')
        self.assertEqual(handle(s, 'POST', '/links/abc/disable'), (200, {'code': 'abc', 'disabled': True}))
        self.assertEqual(handle(s, 'GET', '/links/abc')[0], 410)

    def test_api_enable_returns_200(self):
        """POST /links/<kod>/enable 200 ve {'code': kod, 'disabled': False} döndürür; sonraki GET 302 verir."""
        s = LinkService()
        s.shorten(URL, 'abc')
        handle(s, 'POST', '/links/abc/disable')
        self.assertEqual(handle(s, 'POST', '/links/abc/enable'), (200, {'code': 'abc', 'disabled': False}))
        self.assertEqual(handle(s, 'GET', '/links/abc'), (302, {'location': URL}))

    def test_api_disable_unknown_404(self):
        """Var olan kodda POST disable 200 verir; olmayan kod için POST /links/<kod>/disable 404 ve boş olmayan 'error' metni döndürür."""
        s = LinkService()
        s.shorten(URL, 'abc')
        self.assertEqual(handle(s, 'POST', '/links/abc/disable')[0], 200)
        status, resp = handle(s, 'POST', '/links/nope/disable')
        self.assertEqual(status, 404)
        self.assertEqual(set(resp.keys()), {'error'})
        self.assertTrue(len(resp['error']) > 0)

    def test_api_enable_unknown_404(self):
        """Var olan kodda POST enable 200 verir; olmayan kod için POST /links/<kod>/enable 404 ve boş olmayan 'error' metni döndürür."""
        s = LinkService()
        s.shorten(URL, 'abc')
        self.assertEqual(handle(s, 'POST', '/links/abc/enable')[0], 200)
        status, resp = handle(s, 'POST', '/links/nope/enable')
        self.assertEqual(status, 404)
        self.assertEqual(set(resp.keys()), {'error'})
        self.assertTrue(len(resp['error']) > 0)

    def test_api_disabled_get_does_not_count(self):
        """Kapalı koda GET 410 verir ve tıklanma sayısını artırmaz."""
        s = LinkService()
        s.shorten(URL, 'abc')
        handle(s, 'POST', '/links/abc/disable')
        handle(s, 'GET', '/links/abc')
        handle(s, 'GET', '/links/abc')
        self.assertEqual(s.hits('abc'), 0)

    def test_api_disable_other_methods_404(self):
        """Disable yolunda POST dışındaki yöntemler 404 döndürür ve kodu kapatmaz."""
        s = LinkService()
        s.shorten(URL, 'abc')
        self.assertEqual(handle(s, 'POST', '/links/abc/disable')[0], 200)
        handle(s, 'POST', '/links/abc/enable')
        for method in ['GET', 'DELETE', 'PATCH']:
            with self.subTest(method=method):
                status, resp = handle(s, method, '/links/abc/disable')
                self.assertEqual(status, 404)
        self.assertEqual(handle(s, 'GET', '/links/abc'), (302, {'location': URL}))


if __name__ == "__main__":
    unittest.main()
