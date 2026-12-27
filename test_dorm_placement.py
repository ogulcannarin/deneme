import unittest
from dorm_placement import Student, Dormitory


def st(sid, smokes=False, sleep='early', prefs=()):
    return Student(sid, set(prefs), smokes, sleep)


class KapasiteTests(unittest.TestCase):
    def test_kapasite_bir_kabul(self):
        'Kapasite 1 olan odaya bir öğrenci yerleşir; ikinci uyumlu öğrenci None alır, beklemeye geçer ve room_of None döner.'
        d = Dormitory()
        d.add_room('A', 1)
        self.assertEqual(d.request_placement(st('x')), 'A')
        self.assertIsNone(d.request_placement(st('y')))
        self.assertIsNone(d.room_of('y'))

    def test_kapasite_dolunca_bekler(self):
        'Kapasite 2 odaya tam 2 uyumlu öğrenci yerleşir; üçüncü uyumlu öğrenci None alır ve bekler.'
        d = Dormitory()
        d.add_room('A', 2)
        self.assertEqual(d.request_placement(st('x')), 'A')
        self.assertEqual(d.request_placement(st('y')), 'A')
        self.assertIsNone(d.request_placement(st('z')))
        self.assertIsNone(d.room_of('z'))

    def test_kapasite_sifir_hata(self):
        'Kapasite 0 ile oda eklemek ValueError fırlatır.'
        d = Dormitory()
        with self.assertRaises(ValueError):
            d.add_room('A', 0)

    def test_kapasite_negatif_hata(self):
        'Kapasite -1 ile oda eklemek ValueError fırlatır.'
        d = Dormitory()
        with self.assertRaises(ValueError):
            d.add_room('A', -1)

    def test_kapasite_tam_sayi_degil_hata(self):
        'Kapasite 2.5 gibi tam sayı olmayan değer ValueError fırlatır.'
        d = Dormitory()
        with self.assertRaises(ValueError):
            d.add_room('A', 2.5)

    def test_ayni_oda_hata(self):
        'Zaten kayıtlı bir oda numarasıyla ikinci kez oda eklemek ValueError fırlatır.'
        d = Dormitory()
        d.add_room('A', 1)
        with self.assertRaises(ValueError):
            d.add_room('A', 2)


class UyumlulukTests(unittest.TestCase):
    def test_sigara_uyusmazligi_yerlesmez(self):
        'Sigara içen öğrenci, sigara içmeyen öğrencinin bulunduğu odaya yerleşmez; boş yer olsa bile None döner.'
        d = Dormitory()
        d.add_room('A', 2)
        self.assertEqual(d.request_placement(st('x', smokes=False)), 'A')
        self.assertIsNone(d.request_placement(st('y', smokes=True)))
        self.assertIsNone(d.room_of('y'))

    def test_ayni_sigara_aliskanligi_yerlesir(self):
        'Sigara içen öğrenci, sigara içen öğrencinin bulunduğu odaya yerleşir ve oda numarasını alır.'
        d = Dormitory()
        d.add_room('A', 2)
        d.request_placement(st('x', smokes=True))
        self.assertEqual(d.request_placement(st('y', smokes=True)), 'A')

    def test_uyku_uyusmazligi_yerlesmez(self):
        'Farklı uyku alışkanlığına sahip öğrenci, boş yer olsa bile odaya yerleşmez; None döner.'
        d = Dormitory()
        d.add_room('A', 2)
        d.request_placement(st('x', sleep='early'))
        self.assertIsNone(d.request_placement(st('y', sleep='late')))

    def test_uyku_uyumu_yerlesir(self):
        'Aynı uyku alışkanlığına sahip öğrenci odaya yerleşir ve oda numarasını alır.'
        d = Dormitory()
        d.add_room('A', 2)
        d.request_placement(st('x', sleep='late'))
        self.assertEqual(d.request_placement(st('y', sleep='late')), 'A')

    def test_uyumsuz_ogrenci_uyumlu_odaya_gider(self):
        'Sigara alışkanlığı uymayan öğrenci, uyumlu boş odaya yerleşir ve room_of onu o odada gösterir.'
        d = Dormitory()
        d.add_room('A', 1)
        d.request_placement(st('x', smokes=False))
        d.add_room('B', 1)
        self.assertEqual(d.request_placement(st('y', smokes=True)), 'B')
        self.assertEqual(d.room_of('y'), 'B')

    def test_bos_oda_her_ogrenciyi_kabul_eder(self):
        'Boş bir oda, sigara ve uyku alışkanlığı ne olursa olsun ilk gelen öğrenciyi kabul eder.'
        d = Dormitory()
        d.add_room('A', 1)
        self.assertEqual(d.request_placement(st('x', smokes=True, sleep='late')), 'A')


class TercihTests(unittest.TestCase):
    def test_tercih_engellemez(self):
        'Tercih kümesindeki etiket odada karşılık bulmasa bile uyumlu tek boş oda kabul edilir.'
        d = Dormitory()
        d.add_room('A', 1, ('sosyal',))
        self.assertEqual(d.request_placement(st('x', prefs=('sessiz',))), 'A')

    def test_tercih_odayi_siralar(self):
        'İki uyumlu boş odadan, öğrencinin tercihleriyle daha çok ortak etiketi olan oda seçilir.'
        d = Dormitory()
        d.add_room('A', 1, ('sosyal',))
        d.add_room('B', 1, ('sessiz',))
        self.assertEqual(d.request_placement(st('x', prefs=('sessiz',))), 'B')

    def test_uyumluluk_tercihten_once_gelir(self):
        'Tercihi uyan ama sigara alışkanlığı uymayan oda seçilmez; uyumlu oda tercih etiketi olmasa bile seçilir.'
        d = Dormitory()
        d.add_room('A', 1, ('sessiz',))
        d.request_placement(st('x', smokes=False))
        d.add_room('B', 1)
        self.assertEqual(d.request_placement(st('y', smokes=True, prefs=('sessiz',))), 'B')


class YerlestirmeTests(unittest.TestCase):
    def test_zaten_yerlesmis_hata(self):
        'Zaten bir odaya yerleşmiş öğrenci için yeniden yerleştirme ValueError fırlatır.'
        d = Dormitory()
        d.add_room('A', 2)
        d.request_placement(st('x'))
        with self.assertRaises(ValueError):
            d.request_placement(st('x'))

    def test_zaten_bekleyen_hata(self):
        'Bekleme listesinde olan öğrenci için yeniden yerleştirme ValueError fırlatır.'
        d = Dormitory()
        d.add_room('A', 1)
        d.request_placement(st('x'))
        self.assertIsNone(d.request_placement(st('y')))
        with self.assertRaises(ValueError):
            d.request_placement(st('y'))

    def test_room_of_yerlesmis_ve_bekleyen(self):
        'room_of yerleşmiş öğrenci için oda numarasını, bekleyen öğrenci için None döndürür.'
        d = Dormitory()
        d.add_room('A', 1)
        d.request_placement(st('x'))
        d.request_placement(st('y'))
        self.assertEqual(d.room_of('x'), 'A')
        self.assertIsNone(d.room_of('y'))

    def test_room_of_bilinmeyen_hata(self):
        'Hiç kaydedilmemiş öğrenci için room_of KeyError fırlatır.'
        d = Dormitory()
        with self.assertRaises(KeyError):
            d.room_of('yok')


class AyrilmaTests(unittest.TestCase):
    def test_ayrilan_yere_bekleyen_ilk_gelen_girer(self):
        "Dormitory: ayrılan yere en erken bekleyen uyumlu 'ahmet' girer; remove_student('x') 'ahmet'i döndürür, room_of('ahmet') oda adını verir, 'deniz' bekler (room_of None)."
        d = Dormitory()
        d.add_room('A', 1)
        d.request_placement(st('x'))
        self.assertIsNone(d.request_placement(st('ahmet')))
        self.assertIsNone(d.request_placement(st('deniz')))
        self.assertEqual(d.remove_student('x'), 'ahmet')
        self.assertEqual(d.room_of('ahmet'), 'A')
        self.assertIsNone(d.room_of('deniz'))

    def test_ayrilan_yere_uyumsuz_bekleyen_atlanir(self):
        "smokes=True olan uyumsuz 'ahmet' atlanır; remove_student('x') uyumlu 'deniz'in kimliğini döndürür, room_of('deniz') oda adı, room_of('ahmet') None."
        d = Dormitory()
        d.add_room('A', 2)
        d.request_placement(st('x'))
        d.request_placement(st('y'))
        self.assertIsNone(d.request_placement(st('ahmet', smokes=True)))
        self.assertIsNone(d.request_placement(st('deniz')))
        self.assertEqual(d.remove_student('x'), 'deniz')
        self.assertEqual(d.room_of('deniz'), 'A')
        self.assertIsNone(d.room_of('ahmet'))

    def test_ayrilan_yere_uyumsuz_bekleyen_gelmez(self):
        'Ayrılan yere sadece uyumsuz bekleyen varsa hiçbiri yerleşmez; remove_student None döner ve bekleyen bekler.'
        d = Dormitory()
        d.add_room('A', 2)
        d.request_placement(st('x'))
        d.request_placement(st('y'))
        self.assertIsNone(d.request_placement(st('ahmet', smokes=True)))
        self.assertIsNone(d.remove_student('x'))
        self.assertIsNone(d.room_of('ahmet'))

    def test_bekleyen_yoksa_yer_bos_kalir(self):
        'Bekleyen olmadığında remove_student None döndürür ve sonraki uyumlu öğrenci o boş yere yerleşir.'
        d = Dormitory()
        d.add_room('A', 1)
        d.request_placement(st('x'))
        self.assertIsNone(d.remove_student('x'))
        self.assertEqual(d.request_placement(st('y')), 'A')

    def test_ayrilan_yer_zincirle_dolar(self):
        "remove_student('x') 'ahmet'i, sonra remove_student('ahmet') 'deniz'i döndürür; 'deniz' aynı oda 'A'da olur (room_of('deniz') == 'A')."
        d = Dormitory()
        d.add_room('A', 1)
        d.request_placement(st('x'))
        d.request_placement(st('ahmet'))
        d.request_placement(st('deniz'))
        self.assertEqual(d.remove_student('x'), 'ahmet')
        self.assertEqual(d.remove_student('ahmet'), 'deniz')
        self.assertEqual(d.room_of('deniz'), 'A')

    def test_ayrilan_bilinmeyen_ogrenci_hata(self):
        'Hiç kaydedilmemiş öğrenci için remove_student KeyError fırlatır.'
        d = Dormitory()
        d.add_room('A', 1)
        with self.assertRaises(KeyError):
            d.remove_student('yok')

    def test_ayrilan_bekleyen_ogrenci_hata(self):
        'Bir odada yerleşmemiş (bekleyen) öğrenci için remove_student KeyError fırlatır.'
        d = Dormitory()
        d.add_room('A', 1)
        d.request_placement(st('x'))
        d.request_placement(st('y'))
        with self.assertRaises(KeyError):
            d.remove_student('y')


class OdaDegisikligiTests(unittest.TestCase):
    def test_oda_degisikligi_uyumlu_bos_odaya_verilir(self):
        "Uyumlu ve boş 'R3' hedefinde request_room_change('mehmet','R3') True döndürür ve room_of('mehmet') 'R3' olur; odalar add_room(ad, kapasite) ile eklenir."
        d = Dormitory()
        d.add_room('R1', 1)
        d.add_room('R3', 1)
        d.request_placement(st('mehmet'))
        self.assertTrue(d.request_room_change('mehmet', 'R3'))
        self.assertEqual(d.room_of('mehmet'), 'R3')

    def test_oda_degisikligi_dolu_odada_reddedilir(self):
        "Dolu 'R2' hedefinde request_room_change('mehmet','R2') False döndürür; room_of('mehmet') eski oda 'R1' olarak kalır."
        d = Dormitory()
        d.add_room('R1', 1)
        d.add_room('R2', 1)
        d.request_placement(st('mehmet'))
        d.request_placement(st('bora'))
        self.assertFalse(d.request_room_change('mehmet', 'R2'))
        self.assertEqual(d.room_of('mehmet'), 'R1')

    def test_oda_degisikligi_sigara_uyusmazliginda_reddedilir(self):
        "Hedef 'R2'de smokes=True öğrenci 'bora' varken, boş yer olsa da request_room_change('mehmet','R2') False döndürür; 'mehmet' 'R1'de kalır."
        d = Dormitory()
        d.add_room('R1', 1)
        d.add_room('R2', 2)
        d.request_placement(st('mehmet', smokes=False))
        d.request_placement(st('bora', smokes=True))
        self.assertFalse(d.request_room_change('mehmet', 'R2'))
        self.assertEqual(d.room_of('mehmet'), 'R1')

    def test_oda_degisikligi_uyku_uyusmazliginda_reddedilir(self):
        "Hedef 'R2'de sleep='late' öğrenci 'bora' varken ('mehmet' sleep='early'), boş yer olsa da request_room_change('mehmet','R2') False; 'mehmet' 'R1'de kalır."
        d = Dormitory()
        d.add_room('R1', 1)
        d.add_room('R2', 2)
        d.request_placement(st('mehmet', sleep='early'))
        d.request_placement(st('bora', sleep='late'))
        self.assertFalse(d.request_room_change('mehmet', 'R2'))
        self.assertEqual(d.room_of('mehmet'), 'R1')

    def test_oda_degisikligi_bilinmeyen_ogrenci_hata(self):
        'Bilinmeyen öğrenci için oda değişikliği KeyError fırlatır.'
        d = Dormitory()
        d.add_room('R1', 1)
        with self.assertRaises(KeyError):
            d.request_room_change('yok', 'R1')

    def test_oda_degisikligi_bilinmeyen_oda_hata(self):
        'Bilinmeyen hedef oda için oda değişikliği KeyError fırlatır.'
        d = Dormitory()
        d.add_room('R1', 1)
        d.request_placement(st('mehmet'))
        with self.assertRaises(KeyError):
            d.request_room_change('mehmet', 'NOPE')

    def test_oda_degisikligi_bekleyen_ogrenci_hata(self):
        'Hiçbir odaya yerleşmemiş (bekleyen) öğrenci oda değiştiremez: ValueError fırlatır.'
        d = Dormitory()
        d.add_room('R1', 1)
        d.request_placement(st('x'))
        self.assertIsNone(d.request_placement(st('bekleyen')))
        with self.assertRaises(ValueError):
            d.request_room_change('bekleyen', 'R1')

    def test_degisiklik_sonrasi_eski_oda_bekleyenle_dolar(self):
        "request_room_change('mehmet','R3') True döndürür; boşalan 'R1'e bekleyen 'zeynep' girer (room_of('zeynep') 'R1'), room_of('mehmet') 'R3'; 'R3' add_room ile eklenir."
        d = Dormitory()
        d.add_room('R1', 1)
        d.add_room('R2', 1)
        d.request_placement(st('mehmet'))
        d.request_placement(st('bora'))
        self.assertIsNone(d.request_placement(st('zeynep')))
        d.add_room('R3', 1)
        self.assertTrue(d.request_room_change('mehmet', 'R3'))
        self.assertEqual(d.room_of('zeynep'), 'R1')
        self.assertEqual(d.room_of('mehmet'), 'R3')

    def test_reddedilen_degisiklik_beklemez(self):
        "request_room_change('mehmet','R2') False ise; sonra remove_student('bora') None döndürür ve 'mehmet' kendiliğinden taşınmaz: room_of('mehmet') 'R1' kalır."
        d = Dormitory()
        d.add_room('R1', 1)
        d.add_room('R2', 1)
        d.request_placement(st('mehmet'))
        d.request_placement(st('bora'))
        self.assertFalse(d.request_room_change('mehmet', 'R2'))
        self.assertIsNone(d.remove_student('bora'))
        self.assertEqual(d.room_of('mehmet'), 'R1')

    def test_bekleyen_ogrenci_yerini_once_alir(self):
        'B-101 dolu iken Mehmet değişikliği reddedilir; yer boşalınca bekleyen Ayşe alır ve remove_student onun kimliğini döndürür; Mehmet B-203de kalır.'
        d = Dormitory()
        d.add_room('B-101', 1)
        d.add_room('B-203', 1)
        d.request_placement(st('x'))
        self.assertEqual(d.request_placement(st('mehmet')), 'B-203')
        self.assertIsNone(d.request_placement(st('ayse')))
        self.assertFalse(d.request_room_change('mehmet', 'B-101'))
        self.assertEqual(d.remove_student('x'), 'ayse')
        self.assertEqual(d.room_of('ayse'), 'B-101')
        self.assertEqual(d.room_of('mehmet'), 'B-203')


if __name__ == '__main__':
    unittest.main()
