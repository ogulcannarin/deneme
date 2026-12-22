import unittest
from datetime import date, timedelta
from itertools import islice
from tekrar_kural import Kural
from tekrar_uret import tarihler, sonraki
from tekrar_metin import anlat


def ilk(n, uret):
    return list(islice(uret, n))


class KuralTests(unittest.TestCase):
    def test_ozellikler_okunur(self):
        'Kural tur, aralik, gunler, bitis ve adet değerlerini aynı adlı öznitelikler olarak verir.'
        k = Kural('gun', 2, bitis=date(2027, 5, 1))
        self.assertEqual(k.tur, 'gun')
        self.assertEqual(k.aralik, 2)
        self.assertEqual(k.gunler, ())
        self.assertEqual(k.bitis, date(2027, 5, 1))
        self.assertIsNone(k.adet)
        k2 = Kural('hafta', gunler=(1,), adet=4)
        self.assertEqual(k2.gunler, (1,))
        self.assertEqual(k2.adet, 4)
        self.assertIsNone(k2.bitis)

    def test_varsayilanlar(self):
        'Kural(tur) için aralik 1, gunler boş demet, bitis None ve adet None olur.'
        k = Kural('ay')
        self.assertEqual(k.aralik, 1)
        self.assertEqual(k.gunler, ())
        self.assertIsNone(k.bitis)
        self.assertIsNone(k.adet)

    def test_gecersiz_tur_valueerror(self):
        'tur tam olarak gun, hafta ya da ay dışında olursa ValueError fırlatılır.'
        for tur in ('haftalik', 'Gun', '', 'yil'):
            with self.assertRaises(ValueError):
                Kural(tur)

    def test_gecerli_turler_kabul(self):
        'gun, hafta ve ay türleri hata vermeden kabul edilir.'
        for tur in ('gun', 'hafta', 'ay'):
            self.assertEqual(Kural(tur).tur, tur)

    def test_aralik_sinir_sifir_hata(self):
        'aralik 0 ise ValueError fırlatılır.'
        with self.assertRaises(ValueError):
            Kural('gun', 0)

    def test_aralik_negatif_hata(self):
        'aralik -1 ise ValueError fırlatılır.'
        with self.assertRaises(ValueError):
            Kural('gun', -1)

    def test_aralik_bir_kabul(self):
        'aralik tam olarak 1 kabul edilir ve değer olarak 1 saklanır.'
        self.assertEqual(Kural('gun', 1).aralik, 1)

    def test_aralik_iki_ve_buyuk_kabul(self):
        'aralik 2 ve 365 gibi büyük tam sayılar kabul edilir.'
        self.assertEqual(Kural('gun', 2).aralik, 2)
        self.assertEqual(Kural('gun', 365).aralik, 365)

    def test_aralik_tam_sayi_degil_hata(self):
        'aralik tam sayı değilse (metin) ValueError fırlatılır.'
        with self.assertRaises(ValueError):
            Kural('gun', '2')

    def test_gunler_yalniz_haftada(self):
        'gunler boş değilse ve tur hafta değilse ValueError fırlatılır.'
        with self.assertRaises(ValueError):
            Kural('gun', gunler=(0,))
        with self.assertRaises(ValueError):
            Kural('ay', gunler=(1,))

    def test_gunler_bos_her_turde_kabul(self):
        'gunler verilmezse her tür için kabul edilir ve boş demet olur.'
        self.assertEqual(Kural('gun').gunler, ())
        self.assertEqual(Kural('ay').gunler, ())
        self.assertEqual(Kural('hafta').gunler, ())

    def test_gunler_aralik_siniri(self):
        'gunler değerleri 0 (pazartesi) ve 6 (pazar) kabul edilir; 7 ve -1 ValueError fırlatır.'
        self.assertEqual(Kural('hafta', gunler=(0,)).gunler, (0,))
        self.assertEqual(Kural('hafta', gunler=(6,)).gunler, (6,))
        with self.assertRaises(ValueError):
            Kural('hafta', gunler=(7,))
        with self.assertRaises(ValueError):
            Kural('hafta', gunler=(-1,))

    def test_gunler_siralama_ve_tekrar_kaldirma(self):
        'gunler (4, 0, 2, 0) verildiğinde tekrarlar silinir ve küçükten büyüğe (0, 2, 4) saklanır.'
        self.assertEqual(Kural('hafta', gunler=(4, 0, 2, 0)).gunler, (0, 2, 4))

    def test_bitis_tarih_degil_hata(self):
        'bitis bir datetime.date değilse ValueError fırlatılır.'
        with self.assertRaises(ValueError):
            Kural('gun', bitis='2027-05-01')

    def test_bitis_none_kabul(self):
        'bitis None olarak verilebilir ve None saklanır.'
        self.assertIsNone(Kural('gun', bitis=None).bitis)

    def test_adet_sinir(self):
        'adet 0 ise ValueError; adet 1 kabul edilir ve değer olarak 1 saklanır.'
        with self.assertRaises(ValueError):
            Kural('gun', adet=0)
        self.assertEqual(Kural('gun', adet=1).adet, 1)

    def test_adet_negatif_hata(self):
        'adet -1 ise ValueError fırlatılır.'
        with self.assertRaises(ValueError):
            Kural('gun', adet=-1)

    def test_bitis_ve_adet_birlikte_hata(self):
        'bitis ve adet birlikte verilirse ValueError fırlatılır.'
        with self.assertRaises(ValueError):
            Kural('gun', bitis=date(2027, 5, 1), adet=3)


class GunTests(unittest.TestCase):
    def test_gun_her_aralik_gunde_bir(self):
        'tur gun iken ilk tarih başlangıçtır, sonra her aralik günde bir tarih üretilir.'
        self.assertEqual(ilk(4, tarihler(date(2027, 1, 1), Kural('gun', 3))),
                         [date(2027, 1, 1), date(2027, 1, 4), date(2027, 1, 7), date(2027, 1, 10)])

    def test_gun_aralik_bir(self):
        'tur gun ve aralik 1 iken her gün üretilir.'
        self.assertEqual(ilk(3, tarihler(date(2027, 2, 27), Kural('gun'))),
                         [date(2027, 2, 27), date(2027, 2, 28), date(2027, 3, 1)])

    def test_bitis_dahil(self):
        'bitis tarihinin kendisi dahil edilir, sonrası üretilmez.'
        self.assertEqual(list(tarihler(date(2027, 1, 1), Kural('gun', bitis=date(2027, 1, 3)))),
                         [date(2027, 1, 1), date(2027, 1, 2), date(2027, 1, 3)])

    def test_baslangic_bitisten_sonra_bos(self):
        'başlangıç bitis tarihinden sonraysa hiç tarih üretilmez.'
        self.assertEqual(list(tarihler(date(2027, 1, 5), Kural('gun', bitis=date(2027, 1, 3)))), [])

    def test_adet_bir(self):
        'adet 1 iken yalnızca başlangıç tarihi üretilir.'
        self.assertEqual(list(tarihler(date(2027, 1, 1), Kural('gun', adet=1))), [date(2027, 1, 1)])

    def test_adet_uc_gun(self):
        'adet 3 iken tam üç tarih üretilir.'
        self.assertEqual(list(tarihler(date(2027, 1, 1), Kural('gun', adet=3))),
                         [date(2027, 1, 1), date(2027, 1, 2), date(2027, 1, 3)])

    def test_sinirsiz_uretici_liste_degil(self):
        'sınırsız kural bir üreteç döndürür ve liste oluşturmadan sonsuz tarih verir.'
        g = tarihler(date(2027, 1, 1), Kural('gun'))
        self.assertIs(iter(g), g)
        self.assertEqual(len(ilk(1000, g)), 1000)

    def test_adet_atlananlari_sayar(self):
        'adet atlanan tarihler de sayılarak uygulanır: adet 3 ve bir tarih atlanınca iki tarih çıkar.'
        self.assertEqual(list(tarihler(date(2027, 1, 1), Kural('gun', adet=3),
                                       atla=(date(2027, 1, 2),))),
                         [date(2027, 1, 1), date(2027, 1, 3)])

    def test_atla_tarihleri_verilmez(self):
        'atla içindeki tarihler üretilmez, diğer tarihler sırayla üretilir.'
        self.assertEqual(list(tarihler(date(2027, 1, 1), Kural('gun', bitis=date(2027, 1, 5)),
                                       atla=(date(2027, 1, 2), date(2027, 1, 4)))),
                         [date(2027, 1, 1), date(2027, 1, 3), date(2027, 1, 5)])


class HaftaTests(unittest.TestCase):
    def test_hafta_bos_gunler_baslangic_gunu(self):
        'gunler boşken tur hafta etkinlik günü başlangıcın haftalık günüdür (2027-01-06 çarşamba).'
        self.assertEqual(ilk(3, tarihler(date(2027, 1, 6), Kural('hafta'))),
                         [date(2027, 1, 6), date(2027, 1, 13), date(2027, 1, 20)])

    def test_hafta_gunler_baslangic_oncesi_sayilmaz(self):
        'gunler (0, 2, 4) iken başlangıçtan önceki gün (aynı haftanın pazartesisi) üretilmez.'
        self.assertEqual(ilk(5, tarihler(date(2027, 1, 6), Kural('hafta', gunler=(0, 2, 4)))),
                         [date(2027, 1, 6), date(2027, 1, 8), date(2027, 1, 11),
                          date(2027, 1, 13), date(2027, 1, 15)])

    def test_hafta_baslangic_gun_listede_degilse_etkinlik_degil(self):
        'başlangıç günü gunler içinde değilse başlangıç üretilmez, sonraki listeli günler üretilir.'
        self.assertEqual(ilk(3, tarihler(date(2027, 1, 6), Kural('hafta', gunler=(0, 4)))),
                         [date(2027, 1, 8), date(2027, 1, 11), date(2027, 1, 15)])

    def test_hafta_aralik_hafta_atlar(self):
        'aralik 2 iken seçilen günler iki haftada bir üretilir (1/6, 1/20, 2/3).'
        self.assertEqual(ilk(3, tarihler(date(2027, 1, 6), Kural('hafta', 2, gunler=(2,)))),
                         [date(2027, 1, 6), date(2027, 1, 20), date(2027, 2, 3)])

    def test_hafta_pazartesi_baslar(self):
        'haftalar pazartesi başlar: pazar başlangıçlı kuralda pazartesi o haftanın günü sayılır.'
        self.assertEqual(ilk(3, tarihler(date(2027, 1, 3), Kural('hafta', gunler=(6, 0)))),
                         [date(2027, 1, 3), date(2027, 1, 4), date(2027, 1, 10)])

    def test_hafta_bitis_dahil(self):
        'hafta türünde bitis tarihi dahildir ve sonrası üretilmez.'
        self.assertEqual(list(tarihler(date(2027, 1, 6), Kural('hafta', gunler=(2,), bitis=date(2027, 1, 20)))),
                         [date(2027, 1, 6), date(2027, 1, 13), date(2027, 1, 20)])

    def test_hafta_adet_atla(self):
        'hafta türünde adet atlananları da sayar.'
        self.assertEqual(list(tarihler(date(2027, 1, 6), Kural('hafta', gunler=(2, 4), adet=3),
                                       atla=(date(2027, 1, 6),))),
                         [date(2027, 1, 8), date(2027, 1, 13)])


class AyTests(unittest.TestCase):
    def test_ay_son_gun_kullanilir(self):
        'ay gününün olmadığı ayda ayın son günü kullanılır ve sonraki aylar özgün günü korur (31 Oca -> 28 Şub -> 31 Mar).'
        self.assertEqual(ilk(5, tarihler(date(2027, 1, 31), Kural('ay'))),
                         [date(2027, 1, 31), date(2027, 2, 28), date(2027, 3, 31),
                          date(2027, 4, 30), date(2027, 5, 31)])

    def test_ay_aralik_uc(self):
        'aralik 3 iken her üç ayda bir, başlangıcın ay günüyle üretilir.'
        self.assertEqual(ilk(3, tarihler(date(2027, 1, 15), Kural('ay', 3))),
                         [date(2027, 1, 15), date(2027, 4, 15), date(2027, 7, 15)])

    def test_ay_yil_siniri(self):
        'ay hesabı yıl sınırını geçer: 2026-11-30 ile aralik 3 -> 2027-02-28 ve 2027-05-30.'
        self.assertEqual(ilk(3, tarihler(date(2026, 11, 30), Kural('ay', 3))),
                         [date(2026, 11, 30), date(2027, 2, 28), date(2027, 5, 30)])

    def test_ay_adet_atla(self):
        'ay türünde atlanan tarih adet sayımına girer.'
        self.assertEqual(list(tarihler(date(2027, 1, 31), Kural('ay', adet=2),
                                       atla=(date(2027, 1, 31),))),
                         [date(2027, 2, 28)])


class SonrakiTests(unittest.TestCase):
    def test_sonraki_gun_tam_gun_haric(self):
        'sonraki verilen gün hariç ilk etkinlik tarihini döndürür.'
        self.assertEqual(sonraki(date(2027, 1, 1), Kural('gun', 7), date(2027, 1, 8)), date(2027, 1, 15))

    def test_sonraki_baslangic_oncesi_gun(self):
        'verilen gün başlangıçtan önceyse başlangıç tarihi döner.'
        self.assertEqual(sonraki(date(2027, 1, 5), Kural('gun'), date(2027, 1, 1)), date(2027, 1, 5))

    def test_sonraki_yok_ise_none(self):
        'sonraki etkinlik yoksa None döner.'
        self.assertIsNone(sonraki(date(2027, 1, 1), Kural('gun', adet=2), date(2027, 1, 2)))

    def test_sonraki_bitis_sonrasi_none(self):
        'bitis tarihinden sonra etkinlik yoksa None döner.'
        self.assertIsNone(sonraki(date(2027, 1, 1), Kural('gun', bitis=date(2027, 1, 10)), date(2027, 1, 10)))

    def test_sonraki_atla_uygulanir(self):
        'sonraki atla listesindeki tarihleri atlar.'
        self.assertEqual(sonraki(date(2027, 1, 1), Kural('gun'), date(2027, 1, 1), atla=(date(2027, 1, 2),)),
                         date(2027, 1, 3))

    def test_sonraki_hafta(self):
        'sonraki hafta kuralında seçilen günler arasında doğru sonraki günü bulur.'
        self.assertEqual(sonraki(date(2027, 1, 6), Kural('hafta', gunler=(0, 4)), date(2027, 1, 8)),
                         date(2027, 1, 11))

    def test_sonraki_ay_son_gun(self):
        'sonraki ay kuralında ayın son gününe düşen etkinliği bulur.'
        self.assertEqual(sonraki(date(2027, 1, 31), Kural('ay'), date(2027, 2, 28)), date(2027, 3, 31))


class AnlatTests(unittest.TestCase):
    def test_anlat_her_gun(self):
        'aralik 1 ve tur gun iken açıklama str olarak "her gün" döner.'
        self.assertEqual(anlat(Kural('gun')), 'her gün')

    def test_anlat_gun_aralik(self):
        'tur gun ve aralik 3 iken açıklama "her 3 günde bir" olur.'
        self.assertEqual(anlat(Kural('gun', 3)), 'her 3 günde bir')

    def test_anlat_her_hafta(self):
        'aralik 1 ve tur hafta iken açıklama "her hafta" olur.'
        self.assertEqual(anlat(Kural('hafta')), 'her hafta')

    def test_anlat_hafta_aralik(self):
        'tur hafta ve aralik 2 iken açıklama "her 2 haftada bir" olur.'
        self.assertEqual(anlat(Kural('hafta', 2)), 'her 2 haftada bir')

    def test_anlat_her_ay(self):
        'aralik 1 ve tur ay iken açıklama "her ay" olur.'
        self.assertEqual(anlat(Kural('ay')), 'her ay')

    def test_anlat_ay_aralik(self):
        'tur ay ve aralik 6 iken açıklama "her 6 ayda bir" olur.'
        self.assertEqual(anlat(Kural('ay', 6)), 'her 6 ayda bir')

    def test_anlat_gunler(self):
        'gunler (2, 0) saklı sırayla yazılır: "her hafta: pazartesi, çarşamba".'
        self.assertEqual(anlat(Kural('hafta', gunler=(2, 0))), 'her hafta: pazartesi, çarşamba')

    def test_anlat_tum_gunler(self):
        'tüm yedi gün Türkçe adlarıyla sırayla yazılır.'
        self.assertEqual(anlat(Kural('hafta', gunler=range(7))),
                         'her hafta: pazartesi, salı, çarşamba, perşembe, cuma, cumartesi, pazar')

    def test_anlat_bitis(self):
        'bitis varsa ", 2027-05-01 tarihine kadar" eklenir.'
        self.assertEqual(anlat(Kural('gun', bitis=date(2027, 5, 1))), 'her gün, 2027-05-01 tarihine kadar')

    def test_anlat_adet(self):
        "anlat(Kural('gun', adet=10)) tam olarak 'her gün, 10 kez' döndürmeli; adet varsa metnin sonuna ', 10 kez' eklenir (Türkçe, tek satır)."
        self.assertEqual(anlat(Kural('gun', adet=10)), 'her gün, 10 kez')

    def test_anlat_birlesik(self):
        'gunler, bitis birlikte: "her 2 haftada bir: pazartesi, çarşamba, 2027-05-01 tarihine kadar".'
        self.assertEqual(anlat(Kural('hafta', 2, gunler=(0, 2), bitis=date(2027, 5, 1))),
                         'her 2 haftada bir: pazartesi, çarşamba, 2027-05-01 tarihine kadar')

    def test_anlat_ay_adet(self):
        'tur ay, aralik 6 ve adet 4 birlikte "her 6 ayda bir, 4 kez" üretir.'
        self.assertEqual(anlat(Kural('ay', 6, adet=4)), 'her 6 ayda bir, 4 kez')


class ModulTests(unittest.TestCase):
    def test_modul_adlari_ve_isimler(self):
        'tekrar_kural.Kural, tekrar_uret.tarihler/sonraki ve tekrar_metin.anlat import edilebilir ve çağrılabilir.'
        self.assertTrue(callable(Kural))
        self.assertTrue(callable(tarihler))
        self.assertTrue(callable(sonraki))
        self.assertTrue(callable(anlat))
        self.assertIsInstance(anlat(Kural('gun')), str)


if __name__ == '__main__':
    unittest.main()
