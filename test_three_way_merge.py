import unittest
from three_way_merge import merge3, resolve


def L(*lines):
    return ''.join(line + '\n' for line in lines)


class MergeTests(unittest.TestCase):
    def test_no_change_returns_base(self):
        """Üç metin de aynıysa birleşim metni taban metne eşit olur ve çakışma listesi boş olur."""
        r = merge3(L('a', 'b'), L('a', 'b'), L('a', 'b'))
        self.assertEqual(r.text, L('a', 'b'))
        self.assertEqual(r.conflicts, [])

    def test_returns_text_and_conflicts(self):
        """merge3 bir text (str) ve conflicts (liste) özelliği olan bir sonuç döndürür; yalnız ours değişince metin ours olur."""
        ours = L('A', 'b')
        r = merge3(L('a', 'b'), ours, L('a', 'b'))
        self.assertIsInstance(r.text, str)
        self.assertIsInstance(r.conflicts, list)
        self.assertEqual(r.text, ours)
        self.assertEqual(r.conflicts, [])

    def test_non_overlapping_changes_merge(self):
        """Farklı satırlardaki iki kişinin değişikliği tek metinde birleşir ve çakışma oluşmaz."""
        r = merge3(L('a', 'b', 'c'), L('A', 'b', 'c'), L('a', 'b', 'C'))
        self.assertEqual(r.text, L('A', 'b', 'C'))
        self.assertEqual(r.conflicts, [])

    def test_deletion_and_edit_merge(self):
        """Bir kişinin satır silmesi ile diğerinin uzak bir satırı değiştirmesi birleşir."""
        r = merge3(L('a', 'b', 'c', 'd'), L('a', 'c', 'd'), L('a', 'b', 'c', 'D'))
        self.assertEqual(r.text, L('a', 'c', 'D'))
        self.assertEqual(r.conflicts, [])

    def test_adjacent_changes_merge(self):
        """Birbirinin hemen yanındaki (ortak satır paylaşmayan) iki değişiklik çakışma sayılmaz, birlikte birleşir."""
        r = merge3(L('a', 'b', 'c'), L('A', 'b', 'c'), L('a', 'B', 'c'))
        self.assertEqual(r.text, L('A', 'B', 'c'))
        self.assertEqual(r.conflicts, [])

    def test_insertions_at_different_places_merge(self):
        """Biri ortaya, diğeri sona satır eklerse iki ekleme de sonuçta yer alır."""
        r = merge3(L('a', 'b'), L('a', 'x', 'b'), L('a', 'b', 'y'))
        self.assertEqual(r.text, L('a', 'x', 'b', 'y'))
        self.assertEqual(r.conflicts, [])

    def test_unchanged_part_stays(self):
        """Hiçbir kişinin değiştirmediği taban parçası sonuçta olduğu gibi kalır."""
        r = merge3(L('p', 'q', 'r'), L('P', 'q', 'r'), L('p', 'q', 'R'))
        self.assertEqual(r.text, L('P', 'q', 'R'))
        self.assertEqual(r.conflicts, [])

    def test_same_change_appears_once(self):
        """İki kişi aynı satırı aynı şekilde değiştirirse bu çakışma sayılmaz, sonuçta bir kez yer alır."""
        r = merge3(L('a', 'b', 'c'), L('a', 'B', 'c'), L('a', 'B', 'c'))
        self.assertEqual(r.text, L('a', 'B', 'c'))
        self.assertEqual(r.conflicts, [])

    def test_same_line_different_change_conflict(self):
        """Aynı satırda farklı kelime değişiklikleri (satır bazlı birleşim) çakışma olarak işaretlenir."""
        r = merge3(L('one two three'), L('one 2 three'), L('one two 3'))
        self.assertEqual(r.text, L('<<<<<<< ours', 'one 2 three', '=======', 'one two 3', '>>>>>>> theirs'))
        self.assertEqual(len(r.conflicts), 1)

    def test_conflict_markers_exact(self):
        """Çakışma, '<<<<<<< ours', '=======', '>>>>>>> theirs' satırlarıyla ve iki sürümle birlikte metne yazılır."""
        r = merge3(L('a', 'b', 'c'), L('a', 'B', 'c'), L('a', 'X', 'c'))
        self.assertEqual(r.text, L('a', '<<<<<<< ours', 'B', '=======', 'X', '>>>>>>> theirs', 'c'))

    def test_conflict_fields(self):
        "merge3(base, ours, theirs) returns conflicts; each conflict has attributes id (0-based int), base, ours, theirs = its line texts each ending in \\n, e.g. base 'b\\n'. Python."
        r = merge3(L('a', 'b', 'c'), L('a', 'B', 'c'), L('a', 'X', 'c'))
        self.assertEqual(len(r.conflicts), 1)
        c = r.conflicts[0]
        self.assertEqual(c.id, 0)
        self.assertEqual(c.base, 'b\n')
        self.assertEqual(c.ours, 'B\n')
        self.assertEqual(c.theirs, 'X\n')

    def test_multiline_conflict_block(self):
        "merge3 groups adjacent conflicting lines into one conflict whose base, ours, theirs fields are the joined line texts each line ending in \\n (e.g. 'b\\nc\\n'). Python."
        r = merge3(L('a', 'b', 'c', 'd'), L('a', 'B', 'C', 'd'), L('a', 'b', 'Z', 'd'))
        self.assertEqual(len(r.conflicts), 1)
        c = r.conflicts[0]
        self.assertEqual(c.base, 'b\nc\n')
        self.assertEqual(c.ours, 'B\nC\n')
        self.assertEqual(c.theirs, 'b\nZ\n')

    def test_deletion_vs_edit_conflict(self):
        """Bir kişinin satırı silmesi ile diğerinin o satırı değiştirmesi çakışma olur; silinen taraf boş metin olarak işaretlenir."""
        r = merge3(L('a', 'b', 'c'), L('a', 'c'), L('a', 'B', 'c'))
        self.assertEqual(r.text, L('a', '<<<<<<< ours', '=======', 'B', '>>>>>>> theirs', 'c'))
        self.assertEqual(len(r.conflicts), 1)

    def test_numbering_from_zero_in_order(self):
        """Çakışmalar metindeki sırayla 0'dan başlayarak numaralanır."""
        r = merge3(L('a', 'b', 'c', 'd', 'e'), L('a', 'B', 'c', 'D', 'e'), L('a', 'X', 'c', 'Y', 'e'))
        self.assertEqual([c.id for c in r.conflicts], [0, 1])
        self.assertEqual([c.base for c in r.conflicts], ['b\n', 'd\n'])

    def test_resolve_ours(self):
        """resolve bir str döndürür; 'ours' seçilen çakışmalar ours satırlarıyla değişir ve işaretçi satırları kalkar."""
        r = merge3(L('a', 'b', 'c', 'd', 'e'), L('a', 'B', 'c', 'D', 'e'), L('a', 'X', 'c', 'Y', 'e'))
        out = resolve(r, {0: 'ours', 1: 'ours'})
        self.assertEqual(out, L('a', 'B', 'c', 'D', 'e'))

    def test_resolve_theirs(self):
        """resolve bir str döndürür; 'theirs' seçilen çakışma theirs satırlarıyla, 'ours' seçilen diğer çakışma ours satırlarıyla değişir."""
        r = merge3(L('a', 'b', 'c', 'd', 'e'), L('a', 'B', 'c', 'D', 'e'), L('a', 'X', 'c', 'Y', 'e'))
        out = resolve(r, {0: 'theirs', 1: 'ours'})
        self.assertEqual(out, L('a', 'X', 'c', 'D', 'e'))

    def test_partial_resolve_keeps_markers(self):
        """resolve bir str döndürür; {0: 'ours'} ile 0 değişir, seçilmeyen 1 numaralı çakışma '<<<<<<< ours', '=======', '>>>>>>> theirs' işaretleriyle kalır."""
        r = merge3(L('a', 'b', 'c', 'd', 'e'), L('a', 'B', 'c', 'D', 'e'), L('a', 'X', 'c', 'Y', 'e'))
        out = resolve(r, {0: 'ours'})
        self.assertEqual(out, L('a', 'B', 'c', '<<<<<<< ours', 'D', '=======', 'Y', '>>>>>>> theirs', 'e'))

    def test_resolve_without_choice_keeps_markers(self):
        """Boş seçim sözlüğü ile resolve, MergeResult.text ile eşit bir str döndürür (çakışma işaretleri dahil)."""
        r = merge3(L('a', 'b', 'c'), L('a', 'B', 'c'), L('a', 'X', 'c'))
        self.assertEqual(resolve(r, {}), r.text)

    def test_unknown_conflict_id_keyerror(self):
        """Var olmayan bir çakışma numarası için resolve KeyError fırlatır."""
        r = merge3(L('a', 'b', 'c'), L('a', 'B', 'c'), L('a', 'X', 'c'))
        with self.assertRaises(KeyError):
            resolve(r, {5: 'ours'})

    def test_invalid_choice_valueerror(self):
        """resolve(result, {id: choice}) raises ValueError when a choice is not 'ours' or 'theirs', e.g. rejected_values: 'mine'; allowed choices are only 'ours' and 'theirs'."""
        r = merge3(L('a', 'b', 'c'), L('a', 'B', 'c'), L('a', 'X', 'c'))
        with self.assertRaises(ValueError):
            resolve(r, {0: 'mine'})

    def test_fixed_numbers_after_other_resolved(self):
        """resolve bir str döndürür; aynı MergeResult üzerinde seçimleri biriktirir: önce {0:'ours'}, sonra {1:'theirs'} çağrılınca ikinci sonuç a,B,c,Y,e olur (0 seçimi korunur, çakışma numaraları değişmez)."""
        r = merge3(L('a', 'b', 'c', 'd', 'e'), L('a', 'B', 'c', 'D', 'e'), L('a', 'X', 'c', 'Y', 'e'))
        resolve(r, {0: 'ours'})
        out = resolve(r, {1: 'theirs'})
        self.assertEqual(out, L('a', 'B', 'c', 'Y', 'e'))

    def test_resolve_again_replaces_choice(self):
        """resolve bir str döndürür; çözülmüş bir çakışma için ikinci resolve önceki seçimi değiştirir ve metin yeni tarafla yeniden kurulur."""
        r = merge3(L('a', 'b', 'c', 'd', 'e'), L('a', 'B', 'c', 'D', 'e'), L('a', 'X', 'c', 'Y', 'e'))
        resolve(r, {0: 'ours'})
        out = resolve(r, {0: 'theirs'})
        self.assertEqual(out, L('a', 'X', 'c', '<<<<<<< ours', 'D', '=======', 'Y', '>>>>>>> theirs', 'e'))
