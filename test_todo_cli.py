import unittest
from unittest import mock
import uuid

from todo_cli import main


class Buf:
    def __init__(self):
        self.parts = []

    def write(self, s):
        self.parts.append(s)

    def flush(self):
        pass


class TodoCliTest(unittest.TestCase):
    def setUp(self):
        self.path = '/tmp/todo_%s.json' % uuid.uuid4().hex

    def call(self, argv):
        out = Buf()
        err = Buf()
        with mock.patch('sys.stdout', out), mock.patch('sys.stderr', err):
            code = main(argv)
        return code, ''.join(out.parts), ''.join(err.parts)

    def cmd(self, *args):
        return self.call(['--file', self.path] + list(args))

    def lines(self, *args):
        code, out, _ = self.cmd(*args)
        self.assertEqual(code, 0)
        return out.splitlines()

    def test_add_prints_first_id(self):
        'add ilk isi 1 verir, stdout tam olarak Added 1 olur ve cikis kodu 0 doner.'
        code, out, _ = self.cmd('add', 'buy')
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), 'Added 1')

    def test_add_ids_increase(self):
        'Ikinci add artan tamsayi id verir: stdout Added 2 olur.'
        self.cmd('add', 'a')
        code, out, _ = self.cmd('add', 'b')
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), 'Added 2')

    def test_add_joins_words_with_single_space(self):
        'add metni kalan tum argumanlarin tek bosluklarla birlestirilmesidir: add buy milk metni buy milk olur.'
        self.cmd('add', 'buy', 'milk')
        self.assertEqual(self.lines('list'), ['1 [ ] buy milk'])

    def test_list_empty_prints_no_tasks(self):
        'Is yokken list tam olarak No tasks yazdirir ve cikis kodu 0 doner.'
        self.assertEqual(self.lines('list'), ['No tasks'])

    def test_list_pending_and_done_in_id_order(self):
        'list isleri id sirasiyla 1 [ ] a formatinda, tamamlananlari 2 [x] b formatinda yazdirir.'
        self.cmd('add', 'a')
        self.cmd('add', 'b')
        self.cmd('add', 'c')
        self.cmd('done', '2')
        self.assertEqual(self.lines('list'), ['1 [ ] a', '2 [x] b', '3 [ ] c'])

    def test_done_marks_task_completed(self):
        'done <id> isi tamamlanmis yapar, cikis kodu 0 doner ve list isaretli [x] gosterir.'
        self.cmd('add', 'a')
        code, _, _ = self.cmd('done', '1')
        self.assertEqual(code, 0)
        self.assertEqual(self.lines('list'), ['1 [x] a'])

    def test_remove_deletes_task(self):
        'remove <id> ilgili isi siler; diger isler kalir ve cikis kodu 0 doner.'
        self.cmd('add', 'a')
        self.cmd('add', 'b')
        code, _, _ = self.cmd('remove', '1')
        self.assertEqual(code, 0)
        self.assertEqual(self.lines('list'), ['2 [ ] b'])

    def test_ids_never_reused_after_remove(self):
        'Silinen id tekrar kullanilmaz: 1 ve 2 eklenip 2 silinirse sonraki add Added 3 verir.'
        self.cmd('add', 'a')
        self.cmd('add', 'b')
        self.cmd('remove', '2')
        code, out, _ = self.cmd('add', 'c')
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), 'Added 3')

    def test_id_counter_persists_across_runs(self):
        'Id sayaci dosyada kalici tutulur: id 1 silindikten sonra yeni calistirmadaki add Added 2 verir.'
        self.cmd('add', 'a')
        self.cmd('remove', '1')
        code, out, _ = self.cmd('add', 'b')
        self.assertEqual(code, 0)
        self.assertEqual(out.strip(), 'Added 2')

    def test_tasks_persist_between_runs(self):
        '`--file <yol>` ile `add buy milk` ve `done 1` çalıştırılınca, sonraki `list` tam olarak `1 [x] buy milk` satırını yazdırmalı; işler JSON dosyasında saklanmalı.'
        self.cmd('add', 'buy milk')
        self.cmd('done', '1')
        self.assertEqual(self.lines('list'), ['1 [x] buy milk'])

    def test_missing_file_is_empty_list(self):
        'Dosya yoksa bos liste kabul edilir: list No tasks yazdirir ve cikis kodu 0 doner.'
        self.assertEqual(self.lines('list'), ['No tasks'])

    def test_file_option_is_required(self):
        '--file verilmezse cikis kodu 1 doner, hata stderr e yazilir ve stdout bos kalir.'
        code, out, err = self.call(['add', 'x'])
        self.assertEqual(code, 1)
        self.assertNotEqual(err, '')
        self.assertEqual(out, '')

    def test_unknown_command_is_error(self):
        'Bilinmeyen komut cikis kodu 1 dondurur, hata mesaji stderr e yazilir ve stdout bos kalir.'
        code, out, err = self.cmd('frobnicate')
        self.assertEqual(code, 1)
        self.assertNotEqual(err, '')
        self.assertEqual(out, '')

    def test_missing_argument_is_error(self):
        'add, done ve remove argumansiz verildiginde her biri cikis kodu 1 doner.'
        self.assertEqual(self.cmd('add')[0], 1)
        self.assertEqual(self.cmd('done')[0], 1)
        self.assertEqual(self.cmd('remove')[0], 1)

    def test_empty_or_blank_text_is_error(self):
        'Bos veya yalnizca bosluklardan olusan add metni cikis kodu 1 verir ve is eklenmez; list No tasks yazar.'
        self.assertEqual(self.cmd('add', '')[0], 1)
        self.assertEqual(self.cmd('add', '   ')[0], 1)
        self.assertEqual(self.lines('list'), ['No tasks'])

    def test_unknown_id_is_error(self):
        'Bilinmeyen id ile done ve remove cikis kodu 1 doner ve hata stderr e yazilir.'
        code, _, err = self.cmd('done', '9')
        self.assertEqual(code, 1)
        self.assertNotEqual(err, '')
        self.assertEqual(self.cmd('remove', '9')[0], 1)

    def test_non_integer_id_is_error(self):
        'Tamsayi olmayan id abc done icin cikis kodu 1 verir.'
        self.assertEqual(self.cmd('done', 'abc')[0], 1)

    def test_corrupt_file_is_error_and_untouched(self):
        '`--file <yol>` ile bozuk JSON (ör. `{broken`) içeren dosyada `list` çıkış kodu 1 dönmeli, stderr boş olmayan hata yazmalı ve dosyanın baytları değişmemeli.'
        with open(self.path, 'w', encoding='utf-8') as f:
            f.write('{broken')
        with open(self.path, 'rb') as f:
            before = f.read()
        code, _, err = self.cmd('list')
        self.assertEqual(code, 1)
        self.assertNotEqual(err, '')
        with open(self.path, 'rb') as f:
            after = f.read()
        self.assertEqual(before, after)
