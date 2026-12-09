import unittest

from md_converter import markdown_to_html


class HeadingTests(unittest.TestCase):
    def test_heading_levels(self):
        "markdown_to_html: '# a', '## b', '### c' (boşluklu) sırasıyla '<h1>a</h1>', '<h2>b</h2>', '<h3>c</h3>' döndürmeli; içerik satırın geri kalanıdır."
        self.assertEqual(markdown_to_html('# a'), '<h1>a</h1>')
        self.assertEqual(markdown_to_html('## b'), '<h2>b</h2>')
        self.assertEqual(markdown_to_html('### c'), '<h3>c</h3>')

    def test_hash_without_space_is_paragraph(self):
        """'#' karakterinden sonra boşluk yoksa satır başlık değil paragraf olur: markdown_to_html('#Title') tam olarak '<p>#Title</p>' döndürür."""
        self.assertEqual(markdown_to_html('#Title'), '<p>#Title</p>')


class ParagraphTests(unittest.TestCase):
    def test_blank_line_separates_paragraphs(self):
        "markdown_to_html('one\\n\\ntwo') tam olarak '<p>one</p>\\n<p>two</p>' döndürmeli; iki paragraf tek '\\n' karakteriyle birleştirilmeli."
        self.assertEqual(markdown_to_html('one\n\ntwo'), '<p>one</p>\n<p>two</p>')

    def test_line_break_kept_inside_paragraph(self):
        "markdown_to_html('a\\nb') tam olarak '<p>a\\nb</p>' döndürmeli; aynı paragraftaki satır sonu '\\n' olarak korunmalı, boşlukla birleştirilmemeli."
        self.assertEqual(markdown_to_html('a\nb'), '<p>a\nb</p>')

    def test_empty_input_returns_empty_string(self):
        """Boş girdi ('') ve yalnızca boş satırlardan oluşan girdi ('\\n\\n') hata vermeden '' döndürür."""
        self.assertEqual(markdown_to_html(''), '')
        self.assertEqual(markdown_to_html('\n\n'), '')


class InlineTests(unittest.TestCase):
    def test_strong(self):
        """**metin** satır içinde <strong>metin</strong> olur: markdown_to_html('**x**') tam olarak '<p><strong>x</strong></p>' döndürür."""
        self.assertEqual(markdown_to_html('**x**'), '<p><strong>x</strong></p>')

    def test_em(self):
        """*metin* satır içinde <em>metin</em> olur: markdown_to_html('*x*') tam olarak '<p><em>x</em></p>' döndürür."""
        self.assertEqual(markdown_to_html('*x*'), '<p><em>x</em></p>')

    def test_inline_code(self):
        """`kod` satır içinde <code>kod</code> olur: markdown_to_html('`x`') tam olarak '<p><code>x</code></p>' döndürür."""
        self.assertEqual(markdown_to_html('`x`'), '<p><code>x</code></p>')

    def test_code_content_is_literal_but_escaped(self):
        """Kod içinde **, * ve <, > dönüştürülmez, yalnızca kaçışlanır: markdown_to_html('`**a** <b>`') tam olarak '<p><code>**a** &lt;b&gt;</code></p>' döndürür."""
        self.assertEqual(markdown_to_html('`**a** <b>`'), '<p><code>**a** &lt;b&gt;</code></p>')

    def test_link(self):
        """[metin](adres) <a href="adres">metin</a> olur: markdown_to_html('[t](http://e.com)') tam olarak '<p><a href="http://e.com">t</a></p>' döndürür."""
        self.assertEqual(markdown_to_html('[t](http://e.com)'), '<p><a href="http://e.com">t</a></p>')


class ListTests(unittest.TestCase):
    def test_consecutive_dash_lines_form_one_list(self):
        """Ardışık '- ' ile başlayan satırlar tek <ul> olur, her satır bir <li>: markdown_to_html('- a\\n- b') tam olarak '<ul><li>a</li><li>b</li></ul>' döndürür."""
        self.assertEqual(markdown_to_html('- a\n- b'), '<ul><li>a</li><li>b</li></ul>')


class EscapeTests(unittest.TestCase):
    def test_text_special_characters_escaped(self):
        """Düz metindeki <, > ve & karakterleri &lt;, &gt; ve &amp; olur: markdown_to_html('a < b & c > d') tam olarak '<p>a &lt; b &amp; c &gt; d</p>' döndürür."""
        self.assertEqual(markdown_to_html('a < b & c > d'), '<p>a &lt; b &amp; c &gt; d</p>')


if __name__ == '__main__':
    unittest.main()
