import unittest
from robots_rules import parse_robots, RobotsRules


def lines(*items):
    return '\n'.join(items)


def ok(text, agent, path):
    return parse_robots(text).allowed(agent, path)


class ParseTests(unittest.TestCase):
    def test_parse_returns_rules_object(self):
        """parse_robots bir RobotsRules nesnesi döndürür."""
        rules = parse_robots(lines('User-agent: bot', 'Disallow: /x'))
        self.assertIsInstance(rules, RobotsRules)

    def test_empty_file_allows_everything(self):
        """Boş dosyada her yol serbesttir."""
        self.assertTrue(ok('', 'bot', '/x'))

    def test_field_names_case_insensitive(self):
        """Alan adları büyük/küçük harf duyarsızdır."""
        text = lines('USER-AGENT: bot', 'DISALLOW: /a')
        self.assertFalse(ok(text, 'bot', '/a/b'))

    def test_whitespace_around_colon_and_line(self):
        """Satır başı/sonu ve iki noktanın çevresindeki boşluklar atılır."""
        text = lines('   User-agent   :   bot   ', '  Disallow :  /a  ')
        self.assertFalse(ok(text, 'bot', '/a'))

    def test_comment_runs_to_end_of_line(self):
        """'#' den satır sonuna kadar yorumdur; değerden ayrılır."""
        text = lines('# tam satır yorum', 'User-agent: bot # not', 'Disallow: /a # x')
        self.assertFalse(ok(text, 'bot', '/a'))
        self.assertTrue(ok(text, 'bot', '/b'))

    def test_line_without_colon_keeps_group(self):
        """İki noktasız satır yok sayılır ve grubu bölmez."""
        text = lines('User-agent: bot', 'foo bar', 'Disallow: /a')
        self.assertFalse(ok(text, 'bot', '/a'))

    def test_unknown_field_keeps_group(self):
        """Tanınmayan alan yok sayılır ve grubu bölmez."""
        text = lines('User-agent: bot', 'Foo: 1', 'Disallow: /a')
        self.assertFalse(ok(text, 'bot', '/a'))

    def test_consecutive_user_agent_lines_share_group(self):
        """Arka arkaya User-agent satırları tek grubu başlatır."""
        text = lines('User-agent: a', 'User-agent: b', 'Disallow: /x')
        self.assertFalse(ok(text, 'a', '/x'))
        self.assertFalse(ok(text, 'b', '/x'))

    def test_user_agent_after_rule_starts_new_group(self):
        """Disallow sonrası User-agent yeni grup açar."""
        text = lines('User-agent: a', 'Disallow: /x', 'User-agent: b', 'Disallow: /y')
        self.assertTrue(ok(text, 'a', '/y'))
        self.assertTrue(ok(text, 'b', '/x'))
        self.assertFalse(ok(text, 'b', '/y'))

    def test_user_agent_after_crawl_delay_starts_new_group(self):
        """Crawl-delay sonrası User-agent yeni grup açar."""
        text = lines('User-agent: a', 'Crawl-delay: 1', 'User-agent: b', 'Disallow: /x')
        self.assertEqual(parse_robots(text).crawl_delay('a'), 1.0)
        self.assertFalse(ok(text, 'b', '/x'))
        self.assertIsNone(parse_robots(text).crawl_delay('b'))

    def test_rules_before_first_user_agent_ignored(self):
        """İlk User-agent'tan önceki Allow/Disallow geçersizdir."""
        text = lines('Disallow: /x', 'User-agent: bot', 'Allow: /')
        self.assertTrue(ok(text, 'bot', '/x'))

    def test_crawl_delay_before_first_user_agent_ignored(self):
        """İlk User-agent'tan önceki Crawl-delay geçersizdir."""
        text = lines('Crawl-delay: 5', 'User-agent: bot', 'Disallow: /x')
        self.assertIsNone(parse_robots(text).crawl_delay('bot'))

    def test_sitemaps_file_order_any_group(self):
        """Sitemap adresleri dosya sırasıyla, grup fark etmeksizin listelenir."""
        text = lines('Sitemap: https://ex.com/1.xml', 'User-agent: bot', 'Disallow: /x',
                     'Sitemap: https://ex.com/2.xml', 'User-agent: *',
                     'Sitemap: https://ex.com/3.xml')
        self.assertEqual(parse_robots(text).sitemaps,
                         ['https://ex.com/1.xml', 'https://ex.com/2.xml', 'https://ex.com/3.xml'])

    def test_sitemap_before_any_user_agent(self):
        """İlk User-agent'tan önceki Sitemap satırı da listeye girer."""
        text = lines('Sitemap: https://ex.com/s.xml', 'User-agent: bot', 'Disallow: /x')
        self.assertEqual(parse_robots(text).sitemaps, ['https://ex.com/s.xml'])


class GroupSelectionTests(unittest.TestCase):
    def test_agent_match_case_insensitive(self):
        """Grup adı tarayıcı adıyla harf büyüklüğü gözetmeden eşleşir."""
        text = lines('User-agent: MyBot', 'Disallow: /x')
        self.assertFalse(ok(text, 'mybot', '/x'))

    def test_agent_name_prefix_match(self):
        """Grup adı tarayıcı adının başlangıcıysa grup uygulanır."""
        text = lines('User-agent: Bot', 'Disallow: /x')
        self.assertFalse(ok(text, 'BotNet/2.0', '/x'))

    def test_agent_name_not_prefix_no_match(self):
        """Grup adı tarayıcı adının başlangıcı değilse grup uygulanmaz."""
        text = lines('User-agent: bot', 'Disallow: /x', 'User-agent: *', 'Disallow: /y')
        self.assertTrue(ok(text, 'robot', '/x'))
        self.assertFalse(ok(text, 'robot', '/y'))

    def test_longest_matching_name_selected(self):
        """Uyan en uzun ad seçilir."""
        text = lines('User-agent: bot', 'Disallow: /x', 'User-agent: botnet', 'Allow: /x')
        self.assertTrue(ok(text, 'botnet/1', '/x'))
        self.assertFalse(ok(text, 'bot/1', '/x'))

    def test_same_name_groups_merged(self):
        """Aynı adlı grupların kuralları birleşir."""
        text = lines('User-agent: bot', 'Disallow: /x', '', 'User-agent: bot', 'Disallow: /y')
        self.assertFalse(ok(text, 'bot', '/x'))
        self.assertFalse(ok(text, 'bot', '/y'))

    def test_star_groups_merged(self):
        """Birden çok '*' grubunun kuralları birleşir."""
        text = lines('User-agent: *', 'Disallow: /a', 'User-agent: *', 'Disallow: /b')
        self.assertFalse(ok(text, 'other', '/a'))
        self.assertFalse(ok(text, 'other', '/b'))

    def test_star_group_used_when_no_named_applies(self):
        """Uyan adlı grup yoksa '*' grubu kullanılır."""
        text = lines('User-agent: *', 'Disallow: /x')
        self.assertFalse(ok(text, 'other', '/x'))

    def test_no_star_no_named_allows_all(self):
        """Uyan grup ve '*' grubu yoksa her yol serbesttir."""
        text = lines('User-agent: bot', 'Disallow: /')
        self.assertTrue(ok(text, 'other', '/'))

    def test_star_rules_ignored_when_named_applies(self):
        """Adlı grup uyduğunda '*' kuralları uygulanmaz."""
        text = lines('User-agent: *', 'Disallow: /x', 'User-agent: bot', 'Allow: /')
        self.assertTrue(ok(text, 'bot', '/x'))

    def test_crawl_delay_from_star_group_fallback(self):
        """Adlı grup yoksa crawl_delay '*' grubundan okunur."""
        text = lines('User-agent: *', 'Crawl-delay: 4')
        self.assertEqual(parse_robots(text).crawl_delay('bot'), 4.0)


class MatchingTests(unittest.TestCase):
    def test_rule_matches_from_start_of_path(self):
        """Kural değeri yolun başından itibaren eşleşir."""
        text = lines('User-agent: *', 'Disallow: /a')
        self.assertFalse(ok(text, 'bot', '/a/b'))
        self.assertTrue(ok(text, 'bot', '/b/a'))

    def test_star_wildcard_matches_any_sequence(self):
        """'*' boş dahil herhangi bir karakter dizisiyle eşleşir."""
        text = lines('User-agent: *', 'Disallow: /a*c')
        self.assertFalse(ok(text, 'bot', '/abc'))
        self.assertFalse(ok(text, 'bot', '/ac'))
        self.assertTrue(ok(text, 'bot', '/ab'))

    def test_dollar_requires_end_of_path(self):
        """Sondaki '$' eşleşmenin yolun tam sonunda bitmesini ister."""
        text = lines('User-agent: *', 'Disallow: /a$')
        self.assertFalse(ok(text, 'bot', '/a'))
        self.assertTrue(ok(text, 'bot', '/ab'))
        self.assertTrue(ok(text, 'bot', '/a/'))

    def test_longest_value_wins(self):
        """Uyan kurallardan değeri en uzun olan kazanır."""
        text = lines('User-agent: *', 'Disallow: /shop', 'Allow: /shop/open')
        self.assertTrue(ok(text, 'bot', '/shop/open/1'))
        self.assertFalse(ok(text, 'bot', '/shop/x'))

    def test_longer_allow_beats_shorter_disallow_any_order(self):
        """Kural sırası fark etmeksizin en uzun değer kazanır."""
        text = lines('User-agent: *', 'Allow: /shop/open', 'Disallow: /shop')
        self.assertTrue(ok(text, 'bot', '/shop/open/1'))
        self.assertFalse(ok(text, 'bot', '/shop/x'))

    def test_tie_allow_wins(self):
        """Eşit uzunlukta uyan kurallarda Allow kazanır."""
        text = lines('User-agent: *', 'Allow: /a', 'Disallow: /a')
        self.assertTrue(ok(text, 'bot', '/a'))
        text2 = lines('User-agent: *', 'Disallow: /a', 'Allow: /a')
        self.assertTrue(ok(text2, 'bot', '/a'))

    def test_empty_value_has_no_effect(self):
        """Boş değerli kuralın etkisi yoktur."""
        self.assertTrue(ok(lines('User-agent: *', 'Disallow:'), 'bot', '/anything'))
        self.assertFalse(ok(lines('User-agent: *', 'Disallow: /a', 'Allow:'), 'bot', '/a'))

    def test_no_matching_rule_allows(self):
        """Uyan kural yoksa yol serbesttir."""
        text = lines('User-agent: *', 'Disallow: /private')
        self.assertTrue(ok(text, 'bot', '/public'))

    def test_example_shop_rules(self):
        """Örnek: /shop yasak, /shop/open serbest, /shopping yasak."""
        text = lines('User-agent: *', 'Disallow: /shop', 'Allow: /shop/open')
        self.assertTrue(ok(text, 'bot', '/shop/open/1'))
        self.assertFalse(ok(text, 'bot', '/shopping'))


class CrawlDelayTests(unittest.TestCase):
    def test_crawl_delay_integer(self):
        """Tam sayı Crawl-delay float olarak döner."""
        value = parse_robots(lines('User-agent: bot', 'Crawl-delay: 2')).crawl_delay('bot')
        self.assertEqual(value, 2.0)
        self.assertIsInstance(value, float)

    def test_crawl_delay_decimal(self):
        """Ondalıklı Crawl-delay değeri olduğu gibi döner."""
        self.assertEqual(parse_robots(lines('User-agent: bot', 'Crawl-delay: 2.5')).crawl_delay('bot'), 2.5)

    def test_crawl_delay_zero(self):
        """Sıfır negatif olmadığı için geçerli bir değerdir."""
        self.assertEqual(parse_robots(lines('User-agent: bot', 'Crawl-delay: 0')).crawl_delay('bot'), 0.0)

    def test_crawl_delay_negative_skipped(self):
        """Negatif Crawl-delay atlanır; sonraki geçerli değer kullanılır."""
        text = lines('User-agent: bot', 'Crawl-delay: -1', 'Crawl-delay: 3')
        self.assertEqual(parse_robots(text).crawl_delay('bot'), 3.0)
        self.assertIsNone(parse_robots(lines('User-agent: bot', 'Crawl-delay: -1')).crawl_delay('bot'))

    def test_crawl_delay_invalid_skipped(self):
        """Sayı olmayan Crawl-delay atlanır."""
        text = lines('User-agent: bot', 'Crawl-delay: soon')
        self.assertIsNone(parse_robots(text).crawl_delay('bot'))

    def test_crawl_delay_later_valid_after_invalid(self):
        """İlk Crawl-delay geçersizse seçili gruptaki sonraki geçerli değer kullanılır."""
        text = lines('User-agent: bot', 'Crawl-delay: soon', 'Crawl-delay: 5')
        self.assertEqual(parse_robots(text).crawl_delay('bot'), 5.0)

    def test_crawl_delay_first_valid_across_merged_groups(self):
        """Birleşen aynı adlı gruplarda dosya sırasıyla ilk geçerli değer kullanılır."""
        text = lines('User-agent: bot', 'Crawl-delay: 7', 'User-agent: bot', 'Crawl-delay: 9')
        self.assertEqual(parse_robots(text).crawl_delay('bot'), 7.0)
        text2 = lines('User-agent: bot', 'Disallow: /x', 'User-agent: bot', 'Crawl-delay: 6')
        self.assertEqual(parse_robots(text2).crawl_delay('bot'), 6.0)

    def test_crawl_delay_none_without_delay(self):
        """Seçili grupta Crawl-delay yoksa None döner."""
        self.assertIsNone(parse_robots(lines('User-agent: bot', 'Disallow: /x')).crawl_delay('bot'))

    def test_crawl_delay_not_from_unselected_group(self):
        """Adlı grup uyduğunda '*' grubunun Crawl-delay değeri kullanılmaz."""
        text = lines('User-agent: *', 'Crawl-delay: 4', 'User-agent: bot', 'Disallow: /x')
        self.assertIsNone(parse_robots(text).crawl_delay('bot'))


if __name__ == '__main__':
    unittest.main()
