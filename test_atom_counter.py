import unittest
from atom_counter import count_atoms


class CountAtomsTests(unittest.TestCase):
    def test_returns_dict_of_symbol_to_count(self):
        """count_atoms bir dict dondurur; anahtarlar element sembolleri, degerler int sayilardir."""
        result = count_atoms('H2O')
        self.assertIsInstance(result, dict)
        self.assertEqual(result, {'H': 2, 'O': 1})

    def test_simple_formula_water(self):
        """H2O icin {'H': 2, 'O': 1} dondurulur."""
        self.assertEqual(count_atoms('H2O'), {'H': 2, 'O': 1})

    def test_example_ca_oh2(self):
        """Ca(OH)2 icin {'Ca': 1, 'O': 2, 'H': 2} dondurulur."""
        self.assertEqual(count_atoms('Ca(OH)2'), {'Ca': 1, 'O': 2, 'H': 2})

    def test_element_without_number_counts_one(self):
        """Sayisi yazilmayan element 1 sayilir: NaCl icin {'Na': 1, 'Cl': 1}."""
        self.assertEqual(count_atoms('NaCl'), {'Na': 1, 'Cl': 1})

    def test_single_element_without_number(self):
        """Tek element, sayisi yoksa 1 sayilir: 'Ca' icin {'Ca': 1}."""
        self.assertEqual(count_atoms('Ca'), {'Ca': 1})

    def test_two_letter_symbol_is_one_element(self):
        """Buyuk harf + kucuk harf tek elementtir: 'Co' icin {'Co': 1}, 'CO' icin {'C': 1, 'O': 1}."""
        self.assertEqual(count_atoms('Co'), {'Co': 1})
        self.assertEqual(count_atoms('CO'), {'C': 1, 'O': 1})

    def test_uppercase_only_starts_new_element(self):
        """Her buyuk harf yeni bir element baslatir: 'CaCl2' icin {'Ca': 1, 'Cl': 2}."""
        self.assertEqual(count_atoms('CaCl2'), {'Ca': 1, 'Cl': 2})

    def test_explicit_count_one(self):
        """Acik yazilan 1 sayisi 1 olarak alinir: 'H1' icin {'H': 1}."""
        self.assertEqual(count_atoms('H1'), {'H': 1})

    def test_multi_digit_count(self):
        """Birden fazla basamakli sayi: 'H12' icin {'H': 12}."""
        self.assertEqual(count_atoms('H12'), {'H': 12})

    def test_multi_digit_count_large(self):
        """Uc basamakli sayi: 'H100' icin {'H': 100}."""
        self.assertEqual(count_atoms('H100'), {'H': 100})

    def test_multi_digit_count_in_formula(self):
        """Formul icinde cok basamakli sayilar: 'C10H22' icin {'C': 10, 'H': 22}."""
        self.assertEqual(count_atoms('C10H22'), {'C': 10, 'H': 22})

    def test_repeated_element_counts_are_combined(self):
        """Ayni element tekrar ederse sayilar toplanir: 'CH3COOCH2CH3' icin {'C': 4, 'H': 8, 'O': 2}."""
        self.assertEqual(count_atoms('CH3COOCH2CH3'), {'C': 4, 'H': 8, 'O': 2})

    def test_group_multiplier_applies_to_all_atoms(self):
        """Parantez grubunun sayisi, gruptaki her atomu carpar: 'Mg(OH)2' icin {'Mg': 1, 'O': 2, 'H': 2}."""
        self.assertEqual(count_atoms('Mg(OH)2'), {'Mg': 1, 'O': 2, 'H': 2})

    def test_group_multiplier_one(self):
        """Parantez sonrasi sayi 1 ise sayim degismez: '(H2O)1' icin {'H': 2, 'O': 1}."""
        self.assertEqual(count_atoms('(H2O)1'), {'H': 2, 'O': 1})

    def test_group_multiplier_multi_digit(self):
        """Parantez sayisi birden fazla basamakli olabilir: '(H2O)12' icin {'H': 24, 'O': 12}."""
        self.assertEqual(count_atoms('(H2O)12'), {'H': 24, 'O': 12})

    def test_group_with_element_merges_with_outside(self):
        """Grup disindaki ayni element grup sayilariyla toplanir: 'K4(Fe(CN)6)' icin {'K': 4, 'Fe': 1, 'C': 6, 'N': 6}."""
        self.assertEqual(count_atoms('K4(Fe(CN)6)'), {'K': 4, 'Fe': 1, 'C': 6, 'N': 6})

    def test_nested_groups_multiply_through(self):
        """Ic ice parantezlerde sayilar her kapsayan grupla carpilir: 'Ca(Mg(OH)2)3' icin {'Ca': 1, 'Mg': 3, 'O': 6, 'H': 6}."""
        self.assertEqual(count_atoms('Ca(Mg(OH)2)3'), {'Ca': 1, 'Mg': 3, 'O': 6, 'H': 6})

    def test_nested_group_with_one_multiplier(self):
        """Ic ice grup, dis grubun sayisi 1 iken de dogru sayilir: 'X(Y(Z2))1' icin {'X': 1, 'Y': 1, 'Z': 2}."""
        self.assertEqual(count_atoms('X(Y(Z2))1'), {'X': 1, 'Y': 1, 'Z': 2})

    def test_deeply_nested_groups(self):
        """Uc seviye ic ice grup: '((A2B)2C)3' icin {'A': 12, 'B': 6, 'C': 3}."""
        self.assertEqual(count_atoms('((A2B)2C)3'), {'A': 12, 'B': 6, 'C': 3})


if __name__ == '__main__':
    unittest.main()
