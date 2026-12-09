import unittest
from template_engine import Template


def _run(source, context):
    return Template(source).render(context)


Q = chr(34)
A = chr(39)


class VariableTests(unittest.TestCase):
    def test_variable_replaced(self):
        'Merhaba {{ ad }}! ve {ad: Ali} icin cikti Merhaba Ali! olmali.'
        self.assertEqual(_run('Merhaba {{ ad }}!', {'ad': 'Ali'}), 'Merhaba Ali!')

    def test_dotted_lookup(self):
        '{{ kullanici.ad }} ifadesi ic ice sozlukten Ayse degerini okumali.'
        self.assertEqual(_run('{{ kullanici.ad }}', {'kullanici': {'ad': 'Ayse'}}), 'Ayse')

    def test_html_escape(self):
        'Degerdeki < > & " ve tek tirnak HTML varliklarina cevrilmeli; tek tirnak &#x27; olmali.'
        value = '<a href=' + Q + 'x' + Q + '>&' + A + '</a>'
        expected = '&lt;a href=&quot;x&quot;&gt;&amp;&#x27;&lt;/a&gt;'
        self.assertEqual(_run('{{ metin }}', {'metin': value}), expected)

    def test_raw_filter(self):
        '{{ metin|raw }} degeri HTML kacissiz yazmali.'
        self.assertEqual(_run('{{ metin|raw }}', {'metin': '<b>&</b>'}), '<b>&</b>')


class ConditionTests(unittest.TestCase):
    def test_if_true_branch(self):
        'Kosul degiskeni dogruysa if govdesi yazilmali, else yazilmamali.'
        self.assertEqual(_run('{% if k %}E{% else %}H{% endif %}', {'k': True}), 'E')

    def test_if_false_else(self):
        'Kosul yanlissa else govdesi yazilmali.'
        self.assertEqual(_run('{% if k %}E{% else %}H{% endif %}', {'k': False}), 'H')

    def test_if_without_else(self):
        'else kismi yoksa ve kosul yanlissa cikti bos olmali.'
        self.assertEqual(_run('a{% if k %}E{% endif %}b', {'k': False}), 'ab')

    def test_if_truthiness(self):
        'Bos liste dogruluk degeri yanlis oldugundan else dali secilmeli.'
        self.assertEqual(_run('{% if liste %}dolu{% else %}bos{% endif %}', {'liste': []}), 'bos')


class LoopTests(unittest.TestCase):
    def test_for_loop(self):
        '`{% for x in liste %}[{{ x }}]{% endfor %}` ile liste=[1,2,3] verilince çıktı tam olarak `[1][2][3]` olmalı; x her elemana bağlanmalı, gövde her eleman için bir kez yazılmalı.'
        self.assertEqual(_run('{% for x in liste %}[{{ x }}]{% endfor %}', {'liste': [1, 2, 3]}), '[1][2][3]')

    def test_for_empty_list(self):
        'Bos listede dongu govdesi hic yazilmamali.'
        self.assertEqual(_run('{% for x in liste %}[{{ x }}]{% endfor %}', {'liste': []}), '')

    def test_nested_if_in_for(self):
        '`{% for x in liste %}{% if x %}{{ x }}{% else %}-{% endif %}{% endfor %}` ile liste=[1,0,2] verilince çıktı tam olarak `1-2` olmalı; if her eleman için doğru dalı seçmeli.'
        template = '{% for x in liste %}{% if x %}{{ x }}{% else %}-{% endif %}{% endfor %}'
        self.assertEqual(_run(template, {'liste': [1, 0, 2]}), '1-2')

    def test_nested_for(self):
        'Ic ice donguler carpim sirasiyla yazilmali.'
        template = '{% for a in dis %}{% for b in liste %}{{ a }}{{ b }} {% endfor %}{% endfor %}'
        self.assertEqual(_run(template, {'dis': [1, 2], 'liste': ['x', 'y']}), '1x 1y 2x 2y ')


class ErrorTests(unittest.TestCase):
    def test_undefined_name_keyerror(self):
        'Baglamda olmayan bir degisken KeyError vermeli.'
        with self.assertRaises(KeyError):
            _run('{{ yok }}', {})

    def test_undefined_dotted_keyerror(self):
        'Noktali ifadenin eksik parcasi KeyError vermeli.'
        with self.assertRaises(KeyError):
            _run('{{ k.yok }}', {'k': {}})

    def test_undefined_loop_list_keyerror(self):
        'for dongusunun tanimsiz listesi KeyError vermeli.'
        with self.assertRaises(KeyError):
            _run('{% for x in yok %}{% endfor %}', {})

    def test_undefined_if_condition_keyerror(self):
        'if kosulunda tanimsiz bir degisken KeyError vermeli.'
        with self.assertRaises(KeyError):
            _run('{% if yok %}a{% endif %}', {})

    def test_unclosed_block_valueerror(self):
        'Kapanmamis if veya for blogu ValueError vermeli (kurma ve isleme birlikte).'
        with self.assertRaises(ValueError):
            _run('{% if x %}a', {'x': True})
        with self.assertRaises(ValueError):
            _run('{% for x in liste %}a', {'liste': []})

    def test_malformed_tag_valueerror(self):
        'Bilinmeyen etiket, kosulsuz if ve eslesmeyen endif ValueError vermeli.'
        with self.assertRaises(ValueError):
            _run('{% bilinmeyen %}', {})
        with self.assertRaises(ValueError):
            _run('{% if %}a{% endif %}', {})
        with self.assertRaises(ValueError):
            _run('a{% endif %}', {})
