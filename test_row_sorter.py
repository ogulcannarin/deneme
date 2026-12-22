import uuid
from unittest import TestCase, main

from row_sorter import sort_rows
from program_runner import run_program


def _path(tag):
    return "/tmp/rowsort_" + uuid.uuid4().hex + "_" + tag + ".txt"


def _make_input(text):
    p = _path("in")
    with open(p, "w", newline="", encoding="utf-8") as f:
        f.write(text)
    return p


def _read_lines(p):
    with open(p, newline="", encoding="utf-8") as f:
        return f.read().splitlines()


class SortRowsTests(TestCase):
    def test_rows_ordered_ascending_by_named_column(self):
        """Veri satirlari secilen sutunun metin degerine gore A'dan Z'ye (kucukten buyuge) siralanir: apple, banana, cherry."""
        i = _make_input("name,qty\nbanana,2\ncherry,3\napple,1\n")
        o = _path("out")
        result = sort_rows(i, o, "name")
        self.assertEqual(result, ["name,qty", "apple,1", "banana,2", "cherry,3"])

    def test_header_row_stays_first(self):
        """Ilk satir baslik olarak en ustte kalir; 'qty' sutununa gore veri satirlari apple,1 sonra banana,2 gelir."""
        i = _make_input("name,qty\nbanana,2\napple,1\n")
        o = _path("out")
        result = sort_rows(i, o, "qty")
        self.assertEqual(result, ["name,qty", "apple,1", "banana,2"])
        self.assertEqual(_read_lines(o), ["name,qty", "apple,1", "banana,2"])

    def test_column_chosen_by_name_not_position(self):
        """Sutun adi basliktan secilir: 'qty' ikinci sutun oldugu icin satirlar qty degerine (1, 2, 3) gore siralanir."""
        i = _make_input("name,qty\nb,3\na,1\nc,2\n")
        o = _path("out")
        result = sort_rows(i, o, "qty")
        self.assertEqual(result, ["name,qty", "a,1", "c,2", "b,3"])

    def test_plain_text_comparison_puts_10_before_9(self):
        """Karsilastirma duz metindir: '10' degeri '9' degerinden once, '2' ise ikisinden sonra gelir (sira 10, 2, 9)."""
        i = _make_input("item,n\nx,9\ny,10\nz,2\n")
        o = _path("out")
        result = sort_rows(i, o, "n")
        self.assertEqual(result, ["item,n", "y,10", "z,2", "x,9"])

    def test_any_column_can_be_chosen(self):
        """Uc sutunlu dosyada ucuncu sutun (city) secilebilir ve o sutuna gore Ankara, Izmir, Zonguldak sirasinda siralanir."""
        i = _make_input("name,qty,city\na,1,Zonguldak\nb,2,Ankara\nc,3,Izmir\n")
        o = _path("out")
        result = sort_rows(i, o, "city")
        self.assertEqual(result, ["name,qty,city", "b,2,Ankara", "c,3,Izmir", "a,1,Zonguldak"])

    def test_multi_word_values_kept(self):
        """Birden fazla kelimeden olusan deger (New York) bozulmadan yazilir ve Boston'dan sonra gelir."""
        i = _make_input("place,code\nNew York,2\nBoston,1\n")
        o = _path("out")
        result = sort_rows(i, o, "place")
        self.assertEqual(result, ["place,code", "Boston,1", "New York,2"])

    def test_column_name_with_spaces(self):
        """Bosluk iceren sutun adi (full name) secilebilir ve Anna Lee, Ben Ko sirasinda siralanir."""
        i = _make_input("full name,qty\nBen Ko,1\nAnna Lee,2\n")
        o = _path("out")
        result = sort_rows(i, o, "full name")
        self.assertEqual(result, ["full name,qty", "Anna Lee,2", "Ben Ko,1"])

    def test_all_data_rows_kept(self):
        """Siralama hicbir veri satirini atmaz: dort veri satirinin tamami siralanmis olarak ciktida bulunur."""
        i = _make_input("name,qty\nd,4\nb,2\na,1\nc,3\n")
        o = _path("out")
        result = sort_rows(i, o, "name")
        self.assertEqual(result, ["name,qty", "a,1", "b,2", "c,3", "d,4"])

    def test_input_file_unchanged(self):
        """Girdi dosyasi degismez: siralama sonrasi girdi icerigi aynen 'name,qty' ve sirasiz satirlar olarak kalir."""
        text = "name,qty\nbanana,2\napple,1\n"
        i = _make_input(text)
        o = _path("out")
        result = sort_rows(i, o, "name")
        self.assertEqual(result, ["name,qty", "apple,1", "banana,2"])
        self.assertEqual(_read_lines(i), ["name,qty", "banana,2", "apple,1"])

    def test_result_written_to_new_file(self):
        """Sonuc yeni cikti dosyasina yazilir: cikti dosyasi tam olarak baslik ve sirali satirlari icerir."""
        i = _make_input("name,qty\nbanana,2\napple,1\n")
        o = _path("out")
        result = sort_rows(i, o, "name")
        self.assertEqual(result, ["name,qty", "apple,1", "banana,2"])
        self.assertEqual(_read_lines(o), ["name,qty", "apple,1", "banana,2"])


class ProgramTests(TestCase):
    def test_program_writes_sorted_file_with_args(self):
        """Program girdi yolu, sutun adi ve cikti yolu argumanlariyla calisir ve sirali sorted.txt dosyasini yazar."""
        run_program(self, "sort_cli.py", args=["data.txt", "name", "sorted.txt"], files={"data.txt": "name,qty\nbanana,2\napple,1\n"}, creates={"sorted.txt": ["name,qty", "apple,1"]})

    def test_program_sorts_by_chosen_column(self):
        """Program secilen sutun (n) icin sorted.txt dosyasinda baslik, sonra y,10 z,2 x,9 sirasini yazar (duz metin)."""
        run_program(self, "sort_cli.py", args=["data.txt", "n", "sorted.txt"], files={"data.txt": "item,n\nx,9\ny,10\nz,2\n"}, creates={"sorted.txt": ["item,n", "y,10", "z,2", "x,9"]})

    def test_program_column_name_with_spaces(self):
        """Bosluklu sutun adi (full name) program argumani olarak tek parca gelir ve sorted.txt dogru olusur."""
        run_program(self, "sort_cli.py", args=["data.txt", "full name", "sorted.txt"], files={"data.txt": "full name,qty\nBen Ko,1\nAnna Lee,2\n"}, creates={"sorted.txt": ["Anna Lee,2"]})

    def test_program_shows_output_path(self):
        """Program basarili calismada cikti dosyasinin yolunu (sorted.txt) ekranda gosterir."""
        run_program(self, "sort_cli.py", args=["data.txt", "name", "sorted.txt"], files={"data.txt": "name,qty\nbanana,2\napple,1\n"}, shows=["sorted.txt"])

    def test_program_input_file_unchanged(self):
        """Program girdi dosyasini degistirmez: data.txt ozgun haliyle kalir ve ayni anda sorted.txt sirali yazilir."""
        run_program(self, "sort_cli.py", args=["data.txt", "name", "sorted.txt"], files={"data.txt": "name,qty\nbanana,2\napple,1\n"}, creates={"data.txt": ["name,qty", "banana,2", "apple,1"], "sorted.txt": ["apple,1", "banana,2"]})


if __name__ == "__main__":
    main()
