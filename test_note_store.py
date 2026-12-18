import unittest
import uuid
from note_store import NoteStore
from note_query import parse_query, search


def new_path():
    return '/tmp/notes_test_' + uuid.uuid4().hex + '.db'


class NoteStoreTests(unittest.TestCase):
    def setUp(self):
        self.store = NoteStore()

    def tearDown(self):
        self.store.close()

    def test_default_store_is_in_memory_and_usable(self):
        "NoteStore() with no path is usable: add('Hello','body',[]) returns 1 and get(1)['title'] returns 'Hello'."
        self.assertEqual(self.store.add('Hello', 'body', []), 1)
        self.assertEqual(self.store.get(1)['title'], 'Hello')

    def test_file_path_persists_after_close(self):
        "Notes saved via NoteStore(path) survive close(); a new NoteStore(path) returns get(id) with keys title ('Plan'), body ('body text') and tags (['work']) for the note added with body 'body text'."
        path = new_path()
        first = NoteStore(path)
        nid = first.add('Plan', 'body text', ['work'])
        first.close()
        second = NoteStore(path)
        try:
            note = second.get(nid)
        finally:
            second.close()
        self.assertEqual(note['title'], 'Plan')
        self.assertEqual(note['body'], 'body text')
        self.assertEqual(note['tags'], ['work'])

    def test_first_id_is_one_and_ids_increase(self):
        '''Three successive adds return the ids 1, 2 and 3.'''
        ids = [self.store.add('t', 'b', []) for _ in range(3)]
        self.assertEqual(ids, [1, 2, 3])

    def test_title_is_stripped(self):
        '''add stores the title with surrounding whitespace removed: '  Hi there  ' becomes 'Hi there'.'''
        nid = self.store.add('  Hi there  ', 'b', [])
        self.assertEqual(self.store.get(nid)['title'], 'Hi there')

    def test_blank_title_raises_value_error(self):
        '''add raises ValueError when the title is empty or whitespace only.'''
        with self.assertRaises(ValueError):
            self.store.add('', 'b', [])
        with self.assertRaises(ValueError):
            self.store.add('   ', 'b', [])

    def test_tags_stripped_lowercased_deduplicated(self):
        '''Tags are stripped and lower-cased and duplicates dropped: [' Work', 'work ', 'HOME'] is stored as ['home', 'work'].'''
        nid = self.store.add('t', 'b', [' Work', 'work ', 'HOME'])
        self.assertEqual(self.store.get(nid)['tags'], ['home', 'work'])

    def test_tag_pattern_edges_accepted(self):
        '''The tags '0', '9', '-' and 'a-9' match [a-z0-9-]+ and are accepted; get returns them sorted as ['-', '0', '9', 'a-9'].'''
        nid = self.store.add('t', 'b', ['0', '9', '-', 'a-9'])
        self.assertEqual(self.store.get(nid)['tags'], ['-', '0', '9', 'a-9'])

    def test_invalid_tag_raises_value_error(self):
        '''add raises ValueError for a tag that does not match [a-z0-9-]+ after strip and lower-case, such as 'a b', 'under_score', '' or 'x.y'.'''
        for bad in ['a b', 'under_score', '', 'x.y', 'tag!']:
            with self.assertRaises(ValueError):
                self.store.add('t', 'b', [bad])

    def test_get_returns_shape_and_sorted_tags(self):
        '''get returns a dict with keys id, title, body and tags, with tags sorted alphabetically: ['zeta', 'alpha'] becomes ['alpha', 'zeta'].'''
        nid = self.store.add('Title', 'Body', ['zeta', 'alpha'])
        note = self.store.get(nid)
        self.assertEqual(set(note.keys()), {'id', 'title', 'body', 'tags'})
        self.assertEqual(note['id'], nid)
        self.assertEqual(note['title'], 'Title')
        self.assertEqual(note['body'], 'Body')
        self.assertEqual(note['tags'], ['alpha', 'zeta'])

    def test_get_unknown_id_raises_key_error(self):
        '''get raises KeyError for an id that was never issued.'''
        with self.assertRaises(KeyError):
            self.store.get(999)

    def test_update_changes_only_given_fields(self):
        "update(nid, body='new body') changes only body to 'new body'; title stays 'Old' and tags stay ['a'], where the note was added as title 'Old', body 'body', tags ['a']."
        nid = self.store.add('Old', 'body', ['a'])
        self.store.update(nid, body='new body')
        note = self.store.get(nid)
        self.assertEqual(note['title'], 'Old')
        self.assertEqual(note['body'], 'new body')
        self.assertEqual(note['tags'], ['a'])

    def test_update_title_and_tags_replace(self):
        '''update with title and tags stores the new title (stripped) and replaces the tags with the new ones.'''
        nid = self.store.add('Old', 'body', ['a', 'b'])
        self.store.update(nid, title='  New  ', tags=['C'])
        note = self.store.get(nid)
        self.assertEqual(note['title'], 'New')
        self.assertEqual(note['body'], 'body')
        self.assertEqual(note['tags'], ['c'])

    def test_update_empty_tags_list_removes_all_tags(self):
        '''update with tags=[] removes all tags from the note.'''
        nid = self.store.add('t', 'b', ['x', 'y'])
        self.store.update(nid, tags=[])
        self.assertEqual(self.store.get(nid)['tags'], [])

    def test_update_validates_like_add(self):
        '''update raises ValueError for a blank title and for a tag that does not match [a-z0-9-]+.'''
        nid = self.store.add('t', 'b', [])
        with self.assertRaises(ValueError):
            self.store.update(nid, title='   ')
        with self.assertRaises(ValueError):
            self.store.update(nid, tags=['bad tag'])

    def test_update_unknown_id_raises_key_error(self):
        '''update raises KeyError for an id that does not exist.'''
        with self.assertRaises(KeyError):
            self.store.update(999, body='x')

    def test_delete_removes_note(self):
        '''After delete, get raises KeyError for the deleted id and all() no longer lists it.'''
        keep = self.store.add('keep', 'b', [])
        gone = self.store.add('gone', 'b', [])
        self.store.delete(gone)
        with self.assertRaises(KeyError):
            self.store.get(gone)
        self.assertEqual([n['id'] for n in self.store.all()], [keep])

    def test_delete_unknown_raises_key_error(self):
        '''delete raises KeyError for an id that does not exist.'''
        with self.assertRaises(KeyError):
            self.store.delete(999)

    def test_ids_never_reused_after_deleting_highest(self):
        '''After deleting the note with the highest id, the next add returns 3 (larger than every id issued), not the deleted id 2.'''
        self.store.add('a', 'b', [])
        self.store.add('b', 'b', [])
        self.store.delete(2)
        self.assertEqual(self.store.add('c', 'b', []), 3)

    def test_ids_never_reused_after_deleting_all(self):
        '''After every note is deleted, the next add returns 3 because ids 1 and 2 were already issued.'''
        a = self.store.add('a', 'b', [])
        b = self.store.add('b', 'b', [])
        self.store.delete(a)
        self.store.delete(b)
        self.assertEqual(self.store.add('c', 'b', []), 3)

    def test_all_returns_every_note_ordered_by_id(self):
        'all() returns a list of dicts with keys id, title, body, tags (same shape as get), ordered by id, with remaining notes only after deletes; tags sorted alphabetically.'
        self.store.add('one', 'b1', ['x'])
        mid = self.store.add('two', 'b2', [])
        self.store.add('three', 'b3', ['y', 'x'])
        self.store.delete(mid)
        notes = self.store.all()
        self.assertEqual([n['id'] for n in notes], [1, 3])
        self.assertEqual(notes[0], {'id': 1, 'title': 'one', 'body': 'b1', 'tags': ['x']})
        self.assertEqual(notes[1]['tags'], ['x', 'y'])

    def test_all_empty_store_returns_empty_list(self):
        '''all on a store with no notes returns an empty list.'''
        self.assertEqual(self.store.all(), [])

    def test_tag_counts_counts_notes_per_tag(self):
        '''tag_counts maps each tag to the number of notes having it.'''
        self.store.add('a', 'b', ['work', 'home'])
        self.store.add('b', 'b', ['work'])
        self.store.add('c', 'b', ['home'])
        self.assertEqual(self.store.tag_counts(), {'work': 2, 'home': 2})

    def test_tag_counts_omits_unused_tags(self):
        '''A tag no longer used by any note is absent from tag_counts.'''
        nid = self.store.add('a', 'b', ['x', 'y'])
        self.store.update(nid, tags=['y'])
        counts = self.store.tag_counts()
        self.assertNotIn('x', counts)
        self.assertEqual(counts, {'y': 1})


class NoteQueryTests(unittest.TestCase):
    def setUp(self):
        self.store = NoteStore()

    def tearDown(self):
        self.store.close()

    def test_modules_export_public_names(self):
        '''note_store provides NoteStore and note_query provides parse_query and search as callables.'''
        self.assertTrue(callable(parse_query))
        self.assertTrue(callable(search))
        self.assertIsInstance(self.store, NoteStore)

    def test_parse_query_splits_each_term_kind(self):
        '''parse_query puts tag:x in tags, -tag:x in not_tags, -word in not_words and other words in words.'''
        result = parse_query('tag:work -tag:old -draft plan')
        self.assertEqual(set(result.keys()), {'tags', 'not_tags', 'words', 'not_words'})
        self.assertEqual(result['tags'], ['work'])
        self.assertEqual(result['not_tags'], ['old'])
        self.assertEqual(result['words'], ['plan'])
        self.assertEqual(result['not_words'], ['draft'])

    def test_parse_query_phrase_is_one_word_item(self):
        '''A double-quoted phrase becomes one item in words without its quotes: '"release plan" x' gives ['release plan', 'x'].'''
        result = parse_query('"release plan" x')
        self.assertEqual(result['words'], ['release plan', 'x'])

    def test_parse_query_keeps_order_of_appearance(self):
        '''Items of each list keep the order in which they appear: 'b "c d" a' gives words ['b', 'c d', 'a'].'''
        result = parse_query('b "c d" a')
        self.assertEqual(result['words'], ['b', 'c d', 'a'])

    def test_parse_query_lowercases_tags_and_words(self):
        '''parse_query lower-cases tag names and words, including phrases and excluded terms.'''
        result = parse_query('TAG:Work -Tag:Old Hello "Release PLAN" -Draft')
        self.assertEqual(result['tags'], ['work'])
        self.assertEqual(result['not_tags'], ['old'])
        self.assertEqual(result['words'], ['hello', 'release plan'])
        self.assertEqual(result['not_words'], ['draft'])

    def test_parse_query_keeps_duplicate_terms(self):
        '''A repeated term appears again in the parsed list: 'tag:work tag:work' gives tags ['work', 'work'].'''
        result = parse_query('tag:work tag:work')
        self.assertEqual(result['tags'], ['work', 'work'])

    def test_parse_query_unterminated_quote_raises(self):
        '''parse_query raises ValueError when a double quote opened at the start of a term is never closed.'''
        with self.assertRaises(ValueError):
            parse_query('x "release plan')

    def test_quote_inside_term_is_ordinary(self):
        '''A quote character inside a term that does not start with a quote is an ordinary character: 'ab"cd' gives words ['ab"cd'].'''
        result = parse_query('ab"cd')
        self.assertEqual(result['words'], ['ab"cd'])

    def test_parse_query_empty_text_gives_empty_lists(self):
        '''parse_query of empty text gives four empty lists.'''
        result = parse_query('')
        self.assertEqual(result, {'tags': [], 'not_tags': [], 'words': [], 'not_words': []})

    def test_search_empty_query_matches_all_notes(self):
        '''An empty query returns the ids of every note in ascending order.'''
        for title in ['a', 'b', 'c']:
            self.store.add(title, 'x', [])
        self.assertEqual(search(self.store, ''), [1, 2, 3])

    def test_search_required_tag(self):
        '''tag:x returns only the ids of notes having tag x.'''
        self.store.add('a', 'b', ['work'])
        self.store.add('b', 'b', ['home'])
        self.store.add('c', 'b', ['work', 'home'])
        self.assertEqual(search(self.store, 'tag:work'), [1, 3])

    def test_search_tag_must_match_exactly(self):
        '''tag:work does not match a note whose tag is only 'networking'.'''
        self.store.add('a', 'b', ['networking'])
        self.store.add('b', 'b', ['work'])
        self.assertEqual(search(self.store, 'tag:work'), [2])

    def test_search_excluded_tag(self):
        '''-tag:x excludes every note having tag x.'''
        self.store.add('a', 'b', ['old'])
        self.store.add('b', 'b', ['new'])
        self.store.add('c', 'b', [])
        self.assertEqual(search(self.store, '-tag:old'), [2, 3])

    def test_search_word_case_insensitive_title_or_body(self):
        '''A word matches case-insensitively in the title or in the body.'''
        self.store.add('Notes', 'Deadline is FRIDAY', [])
        self.store.add('Friday report', 'other', [])
        self.store.add('x', 'y', [])
        self.assertEqual(search(self.store, 'friday'), [1, 2])
        self.assertEqual(search(self.store, 'FRIDAY'), [1, 2])

    def test_search_word_is_substring(self):
        '''A word matches when it is a substring: 'plan' matches the title 'Planning'.'''
        self.store.add('Planning', 'b', [])
        self.store.add('Notes', 'b', [])
        self.assertEqual(search(self.store, 'plan'), [1])

    def test_search_phrase_substring(self):
        '''A quoted phrase matches only as a case-insensitive substring of title or body: '"release plan"' matches body 'The Release Plan is set' but not 'release notes plan'.'''
        self.store.add('Notes', 'The Release Plan is set', [])
        self.store.add('x', 'release notes plan', [])
        self.assertEqual(search(self.store, '"release plan"'), [1])

    def test_search_excluded_word_in_title_or_body(self):
        "A -word term excludes notes whose title or body contains that word case-insensitively, e.g. body 'a DRAFT' or title 'Draft plan' are excluded by query 'plan -draft'."
        self.store.add('Plan', 'a DRAFT', [])
        self.store.add('Draft plan', '', [])
        self.store.add('Plan', 'final', [])
        self.assertEqual(search(self.store, 'plan -draft'), [3])

    def test_search_requires_all_terms(self):
        '''A note is returned only when it matches every term: tag:work plus word x returns only the note having both.'''
        self.store.add('a', 'x', ['work'])
        self.store.add('b', 'x', [])
        self.store.add('c', 'y', ['work'])
        self.assertEqual(search(self.store, 'tag:work x'), [1])

    def test_search_example_query(self):
        '''The query 'tag:work "release plan" -draft' returns the ids of notes with tag work whose title or body has 'release plan' and no 'draft'.'''
        self.store.add('Release plan', 'v1', ['work'])
        self.store.add('Release plan', 'draft copy', ['work'])
        self.store.add('Release plan', 'v2', ['home'])
        self.store.add('Notes', 'release plan with notes', ['work'])
        self.assertEqual(search(self.store, 'tag:work "release plan" -draft'), [1, 4])

    def test_search_results_ascending(self):
        '''Results are in ascending id order even after a deleted id leaves a gap.'''
        self.store.add('a', 'x', ['work'])
        self.store.add('b', 'x', ['work'])
        self.store.add('c', 'x', ['work'])
        self.store.delete(2)
        self.store.add('d', 'x', ['work'])
        self.assertEqual(search(self.store, 'tag:work'), [1, 3, 4])

    def test_search_invalid_quote_raises_value_error(self):
        '''search raises ValueError for a query with an unterminated double quote.'''
        self.store.add('a', 'x', [])
        with self.assertRaises(ValueError):
            search(self.store, '"open phrase')

    def test_search_no_match_returns_empty_list(self):
        '''A query that no note matches returns an empty list.'''
        self.store.add('a', 'x', [])
        self.assertEqual(search(self.store, 'zzz'), [])
