import unittest
from document_search import SearchEngine


def _engine(pairs):
    engine = SearchEngine()
    for doc_id, text in pairs:
        engine.add(doc_id, text)
    return engine


class DocumentSearchTest(unittest.TestCase):

    def test_added_document_is_found(self):
        """Adding a document under an id makes it returned by a search for one of its words (r1)."""
        engine = _engine([('d1', 'Kitap okumak güzel')])
        self.assertEqual(engine.search('kitap'), ['d1'])

    def test_search_on_empty_engine_returns_empty_list(self):
        """A search on an engine with no documents returns an empty list (r3)."""
        engine = SearchEngine()
        self.assertEqual(engine.search('kitap'), [])

    def test_removed_document_disappears(self):
        """After remove(id), that document is absent from every later search result, while other documents stay (r2)."""
        engine = _engine([('d1', 'kitap masa'), ('d2', 'kitap sandalye')])
        self.assertCountEqual(engine.search('kitap'), ['d1', 'd2'])
        engine.remove('d1')
        self.assertEqual(engine.search('kitap'), ['d2'])
        self.assertEqual(engine.search('masa'), [])

    def test_removed_document_not_found_by_phrase(self):
        'Python: after remove(id), search(\'"hafta sonu"\') (quoted phrase, returns a list of id strings) omits the removed id; the other matching document id remains in the result.'
        engine = _engine([('d1', 'ilk hafta sonu'), ('d2', 'hafta sonu tatil')])
        self.assertCountEqual(engine.search('"hafta sonu"'), ['d1', 'd2'])
        engine.remove('d1')
        self.assertEqual(engine.search('"hafta sonu"'), ['d2'])

    def test_several_words_need_all_of_them(self):
        """A multi-word query returns only documents containing all the query words (AND) (r3, q6)."""
        engine = _engine([('d1', 'elma armut'), ('d2', 'elma'), ('d3', 'armut kiraz')])
        self.assertEqual(engine.search('elma armut'), ['d1'])
        self.assertEqual(engine.search('elma kiraz'), [])

    def test_query_word_order_does_not_matter(self):
        """Plain query words match in any order: 'armut elma' finds the document holding both words (r3)."""
        engine = _engine([('d1', 'elma armut'), ('d2', 'elma')])
        self.assertEqual(engine.search('armut elma'), ['d1'])

    def test_phrase_matches_adjacent_words_in_order(self):
        'Python: search(\'"hafta sonu"\') (quoted phrase) returns a list of ids only for documents where \'hafta\' and \'sonu\' appear adjacent in that order; documents with separated or reversed words are excluded.'
        engine = _engine([('d1', 'ilk hafta sonu tatil'), ('d2', 'hafta ve sonu'), ('d3', 'sonu hafta')])
        self.assertEqual(engine.search('"hafta sonu"'), ['d1'])

    def test_phrase_in_wrong_order_does_not_match(self):
        'Python: search(\'"sonu hafta"\') returns a list of ids containing the words adjacent in exactly that order; a document with \'hafta sonu\' in the opposite order must not appear.'
        engine = _engine([('d1', 'ilk hafta sonu tatil'), ('d3', 'sonu hafta')])
        self.assertEqual(engine.search('"sonu hafta"'), ['d3'])

    def test_phrase_combined_with_plain_word(self):
        'Python: search(\'"hafta sonu" tatil\') mixes a quoted phrase and a plain word; it returns a list of ids of documents containing the adjacent phrase AND the word \'tatil\'.'
        engine = _engine([('d1', 'hafta sonu tatil'), ('d4', 'hafta sonu is')])
        self.assertEqual(engine.search('"hafta sonu" tatil'), ['d1'])

    def test_turkish_dotted_capital_i_folds_to_i(self):
        """Capital dotted I (İ) folds to i: 'istanbul' and 'İSTANBUL' find 'İstanbul kışı'; 'KIŞI' finds 'kışı' (r5, q2)."""
        engine = _engine([('d1', 'İstanbul kışı güzel')])
        self.assertEqual(engine.search('istanbul'), ['d1'])
        self.assertEqual(engine.search('İSTANBUL'), ['d1'])
        self.assertEqual(engine.search('KIŞI'), ['d1'])

    def test_dotless_capital_i_folds_to_dotless_i(self):
        """Capital I folds to dotless ı: 'ILIK' finds 'ılık', 'KİTAP' finds 'kitap', and 'KITAP' does not find 'kitap' (r5, q2)."""
        engine = _engine([('d1', 'ılık su'), ('d2', 'kitap')])
        self.assertEqual(engine.search('ILIK'), ['d1'])
        self.assertEqual(engine.search('KİTAP'), ['d2'])
        self.assertEqual(engine.search('KITAP'), [])

    def test_phrase_search_ignores_case(self):
        """A quoted phrase matches regardless of letter case: '\"HAFTA SONU\"' finds 'hafta sonu' (r5)."""
        engine = _engine([('d1', 'ilk hafta sonu'), ('d2', 'hafta')])
        self.assertEqual(engine.search('"HAFTA SONU"'), ['d1'])

    def test_whole_words_only_no_substring_match(self):
        """A query word matches whole words only: 'kitap' does not match 'kitaplar' and 'kitaplar' does not match 'kitap' (q4)."""
        engine = _engine([('d1', 'kitaplar burada'), ('d2', 'kitap burada')])
        self.assertEqual(engine.search('kitap'), ['d2'])
        self.assertEqual(engine.search('kitaplar'), ['d1'])

    def test_more_occurrences_rank_first(self):
        """Results are ordered by relevance: 'kitap kitap kitap' ranks above 'kitap' for the query 'kitap' (r6, q1)."""
        engine = _engine([('d1', 'kitap kitap kitap'), ('d2', 'kitap'), ('d3', 'elma')])
        self.assertEqual(engine.search('kitap'), ['d1', 'd2'])

    def test_rarer_word_ranks_higher(self):
        """Rarer words weigh more (TF-IDF): with 3 documents, 'alfa alfa beta' ranks above 'alfa beta beta' for 'alfa beta' (q1, r6)."""
        engine = _engine([('d1', 'alfa alfa beta'), ('d2', 'alfa beta beta'), ('d3', 'beta')])
        self.assertEqual(engine.search('alfa beta'), ['d1', 'd2'])

    def test_large_collection_gives_exact_results(self):
        """With 3000 documents, a two-word query returns exactly the ids whose text holds both words, and a unique word returns its one document (r7)."""
        pairs = []
        for i in range(3000):
            kind = 'ozel' if i % 7 == 0 else 'diger'
            pairs.append(('d%d' % i, 'ortak metin ' + kind + ' n%d' % i))
        engine = _engine(pairs)
        expected = sorted('d%d' % i for i in range(0, 3000, 7))
        self.assertEqual(sorted(engine.search('ozel ortak')), expected)
        self.assertEqual(engine.search('n1234'), ['d1234'])


if __name__ == '__main__':
    unittest.main()
