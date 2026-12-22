import json
import unittest

from course_record import Course
from course_repo import CourseRepo
from course_service import CourseService


def _item(code='MAT101', title='Calculus', seats=30, students=None):
    if students is None:
        students = []
    return {'code': code, 'title': title, 'seats': seats, 'students': students}


def _text(items):
    return json.dumps({'courses': items}, sort_keys=True)


class CourseRecordTests(unittest.TestCase):
    def test_course_fields_are_attributes(self):
        'Course(code, title, seats) degerlerini ayni adli ozniteliklerde saklar.'
        c = Course('MAT101', 'Calculus', 30)
        self.assertEqual(c.code, 'MAT101')
        self.assertEqual(c.title, 'Calculus')
        self.assertEqual(c.seats, 30)

    def test_courses_with_equal_fields_are_equal(self):
        'Alanlari esit iki Course esittir; herhangi bir alan farkliysa esit degildir.'
        self.assertEqual(Course('MAT101', 'Calculus', 30), Course('MAT101', 'Calculus', 30))
        self.assertNotEqual(Course('MAT101', 'Calculus', 30), Course('MAT101', 'Algebra', 30))
        self.assertNotEqual(Course('MAT101', 'Calculus', 30), Course('MAT101', 'Calculus', 25))
        self.assertNotEqual(Course('MAT101', 'Calculus', 30), Course('MAT102', 'Calculus', 30))

    def test_code_accepts_digit_boundaries(self):
        "Course(code, title, seats) accepts codes made of three uppercase letters then three digits, including 'MAT000' and 'ZZZ999', and stores the code unchanged in the .code attribute."
        self.assertEqual(Course('MAT000', 'T', 1).code, 'MAT000')
        self.assertEqual(Course('ZZZ999', 'T', 1).code, 'ZZZ999')

    def test_code_rejects_wrong_format(self):
        'Kod uc buyuk harf ve uc rakam degilse ValueError verilir.'
        bad_codes = ['mat101', 'MA1010', 'MAT10', 'MAT1011', '1AT101', 'MAT10A', 'MAT-101', 'MAT 101', '', 'AT101X']
        for code in bad_codes:
            with self.subTest(code=code):
                with self.assertRaises(ValueError):
                    Course(code, 'T', 1)

    def test_title_must_not_be_empty(self):
        'Bos baslik ValueError verir.'
        with self.assertRaises(ValueError):
            Course('MAT101', '', 30)

    def test_one_char_title_accepted(self):
        'Tek karakterli baslik kabul edilir ve saklanir.'
        self.assertEqual(Course('MAT101', 'A', 30).title, 'A')

    def test_seats_one_is_accepted(self):
        'seats tam olarak 1 ise kabul edilir.'
        self.assertEqual(Course('MAT101', 'Calculus', 1).seats, 1)

    def test_seats_zero_rejected(self):
        'seats 0 ise ValueError verilir.'
        with self.assertRaises(ValueError):
            Course('MAT101', 'Calculus', 0)

    def test_negative_seats_rejected(self):
        'seats -1 ise ValueError verilir.'
        with self.assertRaises(ValueError):
            Course('MAT101', 'Calculus', -1)


class CourseRepoTests(unittest.TestCase):
    def setUp(self):
        self.repo = CourseRepo()
        self.calc = Course('MAT101', 'Calculus', 30)

    def test_add_then_get_returns_course(self):
        'add ile eklenen ders get ile ayni alanlarla geri alinir.'
        self.repo.add(self.calc)
        self.assertEqual(self.repo.get('MAT101'), self.calc)
        self.assertEqual(self.repo.get('MAT101').title, 'Calculus')

    def test_add_duplicate_code_rejected(self):
        'Ayni kodla ikinci ekleme ValueError verir ve ilk ders degismez.'
        self.repo.add(self.calc)
        with self.assertRaises(ValueError):
            self.repo.add(Course('MAT101', 'Other', 10))
        self.assertEqual(self.repo.get('MAT101').title, 'Calculus')

    def test_get_missing_code_raises_keyerror(self):
        'Olmayan kod icin get KeyError verir.'
        with self.assertRaises(KeyError):
            self.repo.get('XXX000')

    def test_codes_are_sorted(self):
        'codes kodlari sirali liste olarak dondurur.'
        self.repo.add(Course('MAT101', 'Calculus', 30))
        self.repo.add(Course('ABC123', 'Algebra', 20))
        self.repo.add(Course('ZZZ999', 'Zed', 5))
        self.assertEqual(self.repo.codes(), ['ABC123', 'MAT101', 'ZZZ999'])

    def test_students_start_empty(self):
        'Yeni eklenen dersin ogrenci listesi bostur.'
        self.repo.add(self.calc)
        self.assertEqual(self.repo.students('MAT101'), [])

    def test_students_are_returned_sorted(self):
        'students ogrencileri sirali dondurur.'
        self.repo.add(self.calc)
        self.repo.set_students('MAT101', ['Zeynep', 'Ali'])
        self.assertEqual(self.repo.students('MAT101'), ['Ali', 'Zeynep'])

    def test_students_missing_course_keyerror(self):
        'Olmayan ders icin students KeyError verir.'
        with self.assertRaises(KeyError):
            self.repo.students('XXX000')

    def test_set_students_replaces_list(self):
        'set_students ogrenci listesini tamamen degistirir.'
        self.repo.add(self.calc)
        self.repo.set_students('MAT101', ['Ali', 'Zeynep'])
        self.repo.set_students('MAT101', ['Mert'])
        self.assertEqual(self.repo.students('MAT101'), ['Mert'])

    def test_set_students_missing_course_keyerror(self):
        'Olmayan ders icin set_students KeyError verir.'
        with self.assertRaises(KeyError):
            self.repo.set_students('XXX000', ['Ali'])

    def test_repo_does_not_enforce_seats(self):
        'Depo kontenjani denetlemez: seats 1 olan derse 3 ogrenci yazilabilir.'
        self.repo.add(Course('MAT101', 'Calculus', 1))
        self.repo.set_students('MAT101', ['A', 'B', 'C'])
        self.assertEqual(self.repo.students('MAT101'), ['A', 'B', 'C'])

    def test_snapshot_exact_text(self):
        'snapshot json.dumps({courses: [...]}, sort_keys=True) ciktisini aynen dondurur.'
        self.repo.add(self.calc)
        self.repo.set_students('MAT101', ['Zeynep', 'Ali'])
        expected = json.dumps({'courses': [{'code': 'MAT101', 'title': 'Calculus', 'seats': 30, 'students': ['Ali', 'Zeynep']}]}, sort_keys=True)
        self.assertEqual(self.repo.snapshot(), expected)

    def test_snapshot_orders_courses_and_students(self):
        'snapshot dersleri koda gore, ogrencileri sirali yazar.'
        self.repo.add(Course('ZZZ999', 'Zed', 5))
        self.repo.add(Course('ABC123', 'Algebra', 20))
        self.repo.set_students('ZZZ999', ['B', 'A'])
        parsed = json.loads(self.repo.snapshot())
        self.assertEqual([c['code'] for c in parsed['courses']], ['ABC123', 'ZZZ999'])
        self.assertEqual(parsed['courses'][1]['students'], ['A', 'B'])

    def test_snapshot_of_empty_repo(self):
        'Bos depo icin snapshot bos ders listesi icerir.'
        self.assertEqual(self.repo.snapshot(), json.dumps({'courses': []}, sort_keys=True))

    def test_restore_round_trip(self):
        'restore, snapshot ciktisini geri okuyup ayni snapshot metnini uretir.'
        self.repo.add(self.calc)
        self.repo.add(Course('ABC123', 'Algebra', 20))
        self.repo.set_students('MAT101', ['Zeynep', 'Ali'])
        text = self.repo.snapshot()
        restored = CourseRepo.restore(text)
        self.assertEqual(restored.snapshot(), text)
        self.assertEqual(restored.get('MAT101'), self.calc)
        self.assertEqual(restored.students('MAT101'), ['Ali', 'Zeynep'])

    def test_restore_empty_snapshot(self):
        'Bos ders listesi iceren metin bos depo olarak geri yuklenir.'
        restored = CourseRepo.restore(json.dumps({'courses': []}, sort_keys=True))
        self.assertEqual(restored.codes(), [])

    def test_restore_rejects_non_json(self):
        'JSON olmayan metin ValueError verir.'
        for text in ['not json', '{', '']:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    CourseRepo.restore(text)

    def test_restore_rejects_wrong_structure(self):
        'Yanlis yapi ValueError verir: ust nesne tam olarak courses anahtarini icermeli; ders ogesi nesne ve tam olarak code,title,seats,students; seats tam sayi; students metin listesi.'
        cases = [
            '[]',
            json.dumps({}),
            json.dumps({'courses': {}}),
            json.dumps({'courses': [], 'extra': 1}),
            json.dumps({'courses': [dict(_item(), extra=1)]}),
            json.dumps({'courses': [{'code': 'MAT101', 'seats': 30, 'students': []}]}),
            json.dumps({'courses': [_item(students='Ali')]}),
            json.dumps({'courses': [_item(students=[1])]}),
            json.dumps({'courses': [_item(seats='30')]}),
            json.dumps({'courses': ['MAT101']}),
        ]
        for text in cases:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    CourseRepo.restore(text)

    def test_restore_rejects_invalid_course(self):
        'Gecersiz ders iceren metin ValueError verir.'
        cases = [
            _text([_item(code='mat101')]),
            _text([_item(title='')]),
            _text([_item(seats=0)]),
            _text([_item(code='MAT10')]),
        ]
        for text in cases:
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    CourseRepo.restore(text)

    def test_restore_rejects_repeated_code(self):
        'Tekrarlanan kod iceren metin ValueError verir.'
        with self.assertRaises(ValueError):
            CourseRepo.restore(_text([_item(), _item(title='Other')]))


class CourseServiceTests(unittest.TestCase):
    def setUp(self):
        self.repo = CourseRepo()
        self.svc = CourseService(self.repo)
        self.svc.open_course('MAT101', 'Calculus', 30)

    def test_service_exposes_repo(self):
        'CourseService depoyu repo ozniteligi ile sunar.'
        self.assertIs(self.svc.repo, self.repo)

    def test_open_course_returns_and_stores(self):
        'open_course dersi olusturup depoya ekler ve geri dondurur.'
        c = self.svc.open_course('ABC123', 'Algebra', 20)
        self.assertEqual(c, Course('ABC123', 'Algebra', 20))
        self.assertEqual(self.repo.get('ABC123'), c)

    def test_open_course_invalid_stores_nothing(self):
        'Gecersiz kodla open_course ValueError verir ve depoya bir sey eklenmez.'
        with self.assertRaises(ValueError):
            self.svc.open_course('bad', 'Algebra', 20)
        self.assertEqual(self.repo.codes(), ['MAT101'])

    def test_open_course_duplicate_rejected(self):
        'Ayni kodla open_course ValueError verir ve mevcut ders degismez.'
        with self.assertRaises(ValueError):
            self.svc.open_course('MAT101', 'Other', 5)
        self.assertEqual(self.repo.get('MAT101').title, 'Calculus')

    def test_enroll_adds_student(self):
        'enroll ogrenciyi dersin ogrenci listesine ekler.'
        self.svc.enroll('MAT101', 'Ali')
        self.assertEqual(self.repo.students('MAT101'), ['Ali'])

    def test_enroll_missing_course_keyerror(self):
        'Olmayan ders icin enroll KeyError verir.'
        with self.assertRaises(KeyError):
            self.svc.enroll('XXX000', 'Ali')

    def test_enroll_empty_student_rejected(self):
        'Bos ogrenci adi ile enroll ValueError verir ve liste degismez.'
        with self.assertRaises(ValueError):
            self.svc.enroll('MAT101', '')
        self.assertEqual(self.repo.students('MAT101'), [])

    def test_enroll_twice_rejected(self):
        'Ogrenci ayni derse ikinci kez yazilamaz; ValueError verilir ve liste degismez.'
        self.svc.enroll('MAT101', 'Ali')
        with self.assertRaises(ValueError):
            self.svc.enroll('MAT101', 'Ali')
        self.assertEqual(self.repo.students('MAT101'), ['Ali'])

    def test_enroll_full_course_rejected(self):
        'Dolu ders icin enroll ValueError verir.'
        self.svc.open_course('ABC123', 'Algebra', 2)
        self.svc.enroll('ABC123', 'Ali')
        self.svc.enroll('ABC123', 'Zeynep')
        with self.assertRaises(ValueError):
            self.svc.enroll('ABC123', 'Mert')
        self.assertEqual(self.repo.students('ABC123'), ['Ali', 'Zeynep'])

    def test_enroll_fills_exact_capacity(self):
        'Kontenjan tam dolana kadar (seats kadar ogrenci) enroll kabul edilir.'
        self.svc.open_course('ABC123', 'Algebra', 2)
        self.svc.enroll('ABC123', 'Ali')
        self.svc.enroll('ABC123', 'Zeynep')
        self.assertEqual(len(self.repo.students('ABC123')), 2)

    def test_enroll_third_course_accepted(self):
        'Ogrenci uc derse kadar yazilabilir.'
        for code in ['AAA001', 'AAA002']:
            self.svc.open_course(code, 'Course', 30)
            self.svc.enroll(code, 'Ali')
        self.svc.open_course('AAA003', 'Course', 30)
        self.svc.enroll('AAA003', 'Ali')
        self.assertEqual(len(self.svc.schedule('Ali')), 3)

    def test_enroll_rejects_fourth_course(self):
        'Ogrenci zaten 3 dersteyse dorduncu derse yazilamaz (ValueError).'
        for code in ['AAA001', 'AAA002', 'AAA003', 'AAA004']:
            self.svc.open_course(code, 'Course', 30)
        for code in ['AAA001', 'AAA002', 'AAA003']:
            self.svc.enroll(code, 'Ali')
        with self.assertRaises(ValueError):
            self.svc.enroll('AAA004', 'Ali')
        self.assertEqual(self.repo.students('AAA004'), [])
        self.assertEqual(self.svc.schedule('Ali'), ['AAA001', 'AAA002', 'AAA003'])

    def test_drop_removes_student(self):
        'drop ogrenciyi dersten cikarir; bos koltuk sayisi artar.'
        self.svc.enroll('MAT101', 'Ali')
        self.svc.enroll('MAT101', 'Zeynep')
        self.svc.drop('MAT101', 'Ali')
        self.assertEqual(self.repo.students('MAT101'), ['Zeynep'])
        self.assertEqual(self.svc.free_seats('MAT101'), 29)

    def test_drop_missing_course_keyerror(self):
        'Olmayan ders icin drop KeyError verir.'
        with self.assertRaises(KeyError):
            self.svc.drop('XXX000', 'Ali')

    def test_drop_not_enrolled_rejected(self):
        'Kayitli olmayan ogrenci icin drop ValueError verir ve liste degismez.'
        self.svc.enroll('MAT101', 'Zeynep')
        with self.assertRaises(ValueError):
            self.svc.drop('MAT101', 'Ali')
        self.assertEqual(self.repo.students('MAT101'), ['Zeynep'])

    def test_drop_frees_slot_for_fourth_course(self):
        'Bir dersi birakan ogrenci dorduncu derse yazilabilir.'
        for code in ['AAA001', 'AAA002', 'AAA003', 'AAA004']:
            self.svc.open_course(code, 'Course', 30)
        for code in ['AAA001', 'AAA002', 'AAA003']:
            self.svc.enroll(code, 'Ali')
        self.svc.drop('AAA001', 'Ali')
        self.svc.enroll('AAA004', 'Ali')
        self.assertEqual(self.svc.schedule('Ali'), ['AAA002', 'AAA003', 'AAA004'])

    def test_schedule_sorted(self):
        'schedule ogrencinin ders kodlarini sirali dondurur.'
        self.svc.open_course('ABC123', 'Algebra', 20)
        self.svc.open_course('ZZZ999', 'Zed', 20)
        self.svc.enroll('ZZZ999', 'Ali')
        self.svc.enroll('MAT101', 'Ali')
        self.svc.enroll('ABC123', 'Ali')
        self.assertEqual(self.svc.schedule('Ali'), ['ABC123', 'MAT101', 'ZZZ999'])

    def test_schedule_empty_without_courses(self):
        'Hic dersi olmayan ogrenci icin schedule bos liste dondurur.'
        self.svc.enroll('MAT101', 'Zeynep')
        self.assertEqual(self.svc.schedule('Ali'), [])

    def test_free_seats_counts_unused(self):
        'free_seats kontenjan eksi kayitli ogrenci sayisini dondurur.'
        self.svc.enroll('MAT101', 'Ali')
        self.svc.enroll('MAT101', 'Zeynep')
        self.assertEqual(self.svc.free_seats('MAT101'), 28)

    def test_free_seats_zero_when_full(self):
        'Dolu dersin bos koltuk sayisi 0dir.'
        self.svc.open_course('ABC123', 'Algebra', 1)
        self.svc.enroll('ABC123', 'Ali')
        self.assertEqual(self.svc.free_seats('ABC123'), 0)

    def test_free_seats_new_course_equals_seats(self):
        'Yeni acilan dersin bos koltuk sayisi seats degerine esittir.'
        self.assertEqual(self.svc.free_seats('MAT101'), 30)

    def test_free_seats_missing_keyerror(self):
        'Olmayan ders icin free_seats KeyError verir.'
        with self.assertRaises(KeyError):
            self.svc.free_seats('XXX000')

    def test_transfer_moves_student(self):
        'transfer ogrenciyi from_code dersinden cikarir ve to_code dersine ekler.'
        self.svc.open_course('ABC123', 'Algebra', 30)
        self.svc.enroll('MAT101', 'Ali')
        self.svc.transfer('Ali', 'MAT101', 'ABC123')
        self.assertEqual(self.repo.students('MAT101'), [])
        self.assertEqual(self.repo.students('ABC123'), ['Ali'])

    def test_transfer_returns_none(self):
        'transfer basarili olursa None dondurur.'
        self.svc.open_course('ABC123', 'Algebra', 30)
        self.svc.enroll('MAT101', 'Ali')
        self.assertIsNone(self.svc.transfer('Ali', 'MAT101', 'ABC123'))

    def test_transfer_missing_from_code_keyerror(self):
        'from_code dersi yoksa transfer KeyError verir.'
        self.svc.open_course('ABC123', 'Algebra', 30)
        with self.assertRaises(KeyError):
            self.svc.transfer('Ali', 'XXX000', 'ABC123')

    def test_transfer_missing_to_code_keyerror(self):
        'to_code dersi yoksa transfer KeyError verir ve from_code kaydi degismez.'
        self.svc.enroll('MAT101', 'Ali')
        with self.assertRaises(KeyError):
            self.svc.transfer('Ali', 'MAT101', 'XXX000')
        self.assertEqual(self.repo.students('MAT101'), ['Ali'])

    def test_transfer_unknown_code_checked_first(self):
        'Ders kodu yoksa, ogrenci from_code dersinde olmasa bile transfer KeyError verir.'
        self.svc.enroll('MAT101', 'Zeynep')
        with self.assertRaises(KeyError):
            self.svc.transfer('Ali', 'MAT101', 'XXX000')
        self.assertEqual(self.repo.students('MAT101'), ['Zeynep'])

    def test_transfer_student_not_enrolled_valueerror(self):
        'Ogrenci from_code dersinde degilse transfer ValueError verir ve iki ders degismez.'
        self.svc.open_course('ABC123', 'Algebra', 30)
        self.svc.enroll('MAT101', 'Zeynep')
        with self.assertRaises(ValueError):
            self.svc.transfer('Ali', 'MAT101', 'ABC123')
        self.assertEqual(self.repo.students('MAT101'), ['Zeynep'])
        self.assertEqual(self.repo.students('ABC123'), [])

    def test_transfer_already_in_target_valueerror(self):
        'Ogrenci zaten to_code dersindeyse transfer ValueError verir ve iki ders degismez.'
        self.svc.open_course('ABC123', 'Algebra', 30)
        self.svc.enroll('MAT101', 'Ali')
        self.svc.enroll('ABC123', 'Ali')
        with self.assertRaises(ValueError):
            self.svc.transfer('Ali', 'MAT101', 'ABC123')
        self.assertEqual(self.repo.students('MAT101'), ['Ali'])
        self.assertEqual(self.repo.students('ABC123'), ['Ali'])

    def test_transfer_same_code_valueerror(self):
        'from_code ve to_code ayni ise transfer ValueError verir ve kayit degismez.'
        self.svc.enroll('MAT101', 'Ali')
        with self.assertRaises(ValueError):
            self.svc.transfer('Ali', 'MAT101', 'MAT101')
        self.assertEqual(self.repo.students('MAT101'), ['Ali'])

    def test_transfer_full_target_valueerror(self):
        'to_code dolu ise transfer ValueError verir ve iki ders degismez.'
        self.svc.open_course('ABC123', 'Algebra', 1)
        self.svc.enroll('ABC123', 'Zeynep')
        self.svc.enroll('MAT101', 'Ali')
        with self.assertRaises(ValueError):
            self.svc.transfer('Ali', 'MAT101', 'ABC123')
        self.assertEqual(self.repo.students('MAT101'), ['Ali'])
        self.assertEqual(self.repo.students('ABC123'), ['Zeynep'])

    def test_transfer_fills_last_seat(self):
        'to_code dersinde tam bir bos koltuk varsa transfer kabul edilir ve kontenjan dolar.'
        self.svc.open_course('ABC123', 'Algebra', 2)
        self.svc.enroll('ABC123', 'Zeynep')
        self.svc.enroll('MAT101', 'Ali')
        self.svc.transfer('Ali', 'MAT101', 'ABC123')
        self.assertEqual(self.repo.students('ABC123'), ['Ali', 'Zeynep'])
        self.assertEqual(self.svc.free_seats('ABC123'), 0)

    def test_transfer_ignores_course_limit(self):
        'Ogrenci zaten 3 dersteyken transfer yapabilir; ders sayisi 3 kalir.'
        for code in ['AAA001', 'AAA002', 'AAA003', 'AAA004']:
            self.svc.open_course(code, 'Course', 30)
        for code in ['AAA001', 'AAA002', 'AAA003']:
            self.svc.enroll(code, 'Ali')
        self.svc.transfer('Ali', 'AAA001', 'AAA004')
        self.assertEqual(self.svc.schedule('Ali'), ['AAA002', 'AAA003', 'AAA004'])
        self.assertEqual(len(self.svc.schedule('Ali')), 3)

    def test_transfer_leaves_other_courses_unchanged(self):
        'transfer, from_code ve to_code disindaki derslerin ogrenci listelerini degistirmez.'
        self.svc.open_course('ABC123', 'Algebra', 30)
        self.svc.open_course('AAA001', 'Course', 30)
        self.svc.enroll('AAA001', 'Mert')
        self.svc.enroll('MAT101', 'Ali')
        self.svc.transfer('Ali', 'MAT101', 'ABC123')
        self.assertEqual(self.repo.students('AAA001'), ['Mert'])


class CourseWaitlistTests(unittest.TestCase):
    def setUp(self):
        self.repo = CourseRepo()
        self.svc = CourseService(self.repo)
        self.svc.open_course('MAT101', 'Calculus', 30)
        self.svc.open_course('ABC123', 'Algebra', 1)
        self.svc.enroll('ABC123', 'Ali')

    def _open_fillers(self):
        for code in ['AAA001', 'AAA002', 'AAA003']:
            self.svc.open_course(code, 'Course', 30)

    def test_join_waitlist_returns_position_from_one(self):
        'join_waitlist ogrenciyi listenin sonuna ekler ve 1 tabanli sirasini dondurur (1, 2).'
        first = self.svc.join_waitlist('ABC123', 'Zeynep')
        second = self.svc.join_waitlist('ABC123', 'Mert')
        self.assertEqual(first, 1)
        self.assertEqual(second, 2)

    def test_join_waitlist_allowed_with_two_courses(self):
        'Iki dersi olan ogrenci bekleme listesine katilabilir; sira 1 olur.'
        self.svc.open_course('AAA001', 'Course', 30)
        self.svc.open_course('AAA002', 'Course', 30)
        self.svc.enroll('AAA001', 'Zeynep')
        self.svc.enroll('AAA002', 'Zeynep')
        self.assertEqual(self.svc.join_waitlist('ABC123', 'Zeynep'), 1)

    def test_join_waitlist_unknown_course_keyerror(self):
        'Olmayan ders kodu icin join_waitlist KeyError verir.'
        with self.assertRaises(KeyError):
            self.svc.join_waitlist('XXX000', 'Zeynep')

    def test_join_waitlist_empty_name_valueerror(self):
        'Bos ogrenci adi ile join_waitlist ValueError verir ve liste bos kalir.'
        with self.assertRaises(ValueError):
            self.svc.join_waitlist('ABC123', '')
        self.assertEqual(self.svc.waitlist('ABC123'), [])

    def test_join_waitlist_enrolled_student_valueerror(self):
        'Derse zaten kayitli ogrenci join_waitlist ile ValueError alir ve liste bos kalir.'
        with self.assertRaises(ValueError):
            self.svc.join_waitlist('ABC123', 'Ali')
        self.assertEqual(self.svc.waitlist('ABC123'), [])

    def test_join_waitlist_twice_valueerror(self):
        'Listede zaten olan ogrenci ikinci kez katilamaz; ValueError verilir ve liste degismez.'
        self.svc.join_waitlist('ABC123', 'Zeynep')
        with self.assertRaises(ValueError):
            self.svc.join_waitlist('ABC123', 'Zeynep')
        self.assertEqual(self.svc.waitlist('ABC123'), ['Zeynep'])

    def test_join_waitlist_free_seat_valueerror(self):
        'Bos yeri olan derse join_waitlist ValueError verir ve bekleme listesi bos kalir.'
        with self.assertRaises(ValueError):
            self.svc.join_waitlist('MAT101', 'Zeynep')
        self.assertEqual(self.svc.waitlist('MAT101'), [])

    def test_join_waitlist_one_free_seat_valueerror(self):
        'Kontenjanin bir yeri bile bossa join_waitlist ValueError verir.'
        self.svc.open_course('DEF456', 'Design', 2)
        self.svc.enroll('DEF456', 'Ali')
        with self.assertRaises(ValueError):
            self.svc.join_waitlist('DEF456', 'Zeynep')
        self.assertEqual(self.svc.waitlist('DEF456'), [])

    def test_join_waitlist_refused_at_three_courses(self):
        'Uc dersi olan ogrenci dolu dersin listesine katilamaz (ValueError) ve liste bos kalir.'
        self._open_fillers()
        for code in ['AAA001', 'AAA002', 'AAA003']:
            self.svc.enroll(code, 'Zeynep')
        with self.assertRaises(ValueError):
            self.svc.join_waitlist('ABC123', 'Zeynep')
        self.assertEqual(self.svc.waitlist('ABC123'), [])

    def test_join_waitlist_does_not_enroll(self):
        'join_waitlist ogrenciyi derse kaydetmez; ogrenci listesi degismez.'
        self.svc.join_waitlist('ABC123', 'Zeynep')
        self.assertEqual(self.repo.students('ABC123'), ['Ali'])

    def test_waitlist_in_join_order(self):
        'waitlist bekleyenleri katilma sirasiyla dondurur.'
        for name in ['Zeynep', 'Mert', 'Ayse']:
            self.svc.join_waitlist('ABC123', name)
        self.assertEqual(self.svc.waitlist('ABC123'), ['Zeynep', 'Mert', 'Ayse'])

    def test_waitlist_empty_for_new_course(self):
        'Bekleyeni olmayan ders icin waitlist bos liste dondurur.'
        self.assertEqual(self.svc.waitlist('MAT101'), [])

    def test_waitlist_unknown_course_keyerror(self):
        'Olmayan ders kodu icin waitlist KeyError verir.'
        with self.assertRaises(KeyError):
            self.svc.waitlist('XXX000')

    def test_leave_waitlist_removes_student(self):
        'leave_waitlist ogrenciyi bekleme listesinden cikarir ve None dondurur.'
        self.svc.join_waitlist('ABC123', 'Zeynep')
        self.svc.join_waitlist('ABC123', 'Mert')
        self.assertIsNone(self.svc.leave_waitlist('ABC123', 'Zeynep'))
        self.assertEqual(self.svc.waitlist('ABC123'), ['Mert'])

    def test_leave_waitlist_not_on_list_valueerror(self):
        'Listede olmayan ogrenci icin leave_waitlist ValueError verir.'
        with self.assertRaises(ValueError):
            self.svc.leave_waitlist('ABC123', 'Zeynep')

    def test_leave_waitlist_unknown_course_keyerror(self):
        'Olmayan ders kodu icin leave_waitlist KeyError verir.'
        with self.assertRaises(KeyError):
            self.svc.leave_waitlist('XXX000', 'Zeynep')

    def test_drop_places_first_waiting_student(self):
        'drop ile bosalan yere bekleme listesinin ilk ogrencisi kaydedilir ve listeden cikar.'
        self.svc.join_waitlist('ABC123', 'Zeynep')
        self.svc.join_waitlist('ABC123', 'Mert')
        self.svc.drop('ABC123', 'Ali')
        self.assertEqual(self.repo.students('ABC123'), ['Zeynep'])
        self.assertEqual(self.svc.waitlist('ABC123'), ['Mert'])

    def test_drop_returns_none_with_waitlist(self):
        'Bekleme listesi varken drop yine None dondurur.'
        self.svc.join_waitlist('ABC123', 'Zeynep')
        self.assertIsNone(self.svc.drop('ABC123', 'Ali'))

    def test_placement_skips_student_with_three_courses_keeps_position(self):
        'Uc dersi olan bekleyen atlanir ama listedeki yerini korur; sonraki uygun ogrenci yerlesir.'
        self.svc.join_waitlist('ABC123', 'Zeynep')
        self.svc.join_waitlist('ABC123', 'Mert')
        self.svc.join_waitlist('ABC123', 'Ayse')
        self._open_fillers()
        for code in ['AAA001', 'AAA002', 'AAA003']:
            self.svc.enroll(code, 'Zeynep')
        self.svc.drop('ABC123', 'Ali')
        self.assertEqual(self.repo.students('ABC123'), ['Mert'])
        self.assertEqual(self.svc.waitlist('ABC123'), ['Zeynep', 'Ayse'])

    def test_placement_no_eligible_leaves_seat_empty(self):
        'Uygun bekleyen yoksa bosalan yer bos kalir ve bekleyen listede kalir.'
        self.svc.join_waitlist('ABC123', 'Zeynep')
        self._open_fillers()
        for code in ['AAA001', 'AAA002', 'AAA003']:
            self.svc.enroll(code, 'Zeynep')
        self.svc.drop('ABC123', 'Ali')
        self.assertEqual(self.repo.students('ABC123'), [])
        self.assertEqual(self.svc.free_seats('ABC123'), 1)
        self.assertEqual(self.svc.waitlist('ABC123'), ['Zeynep'])

    def test_placement_places_at_most_one_student(self):
        'Bosalan her yere en fazla bir ogrenci yerlesir; kalan bekleyen listede kalir.'
        self.svc.open_course('DEF456', 'Design', 2)
        self.svc.enroll('DEF456', 'Ali')
        self.svc.enroll('DEF456', 'Zeynep')
        self.svc.join_waitlist('DEF456', 'Mert')
        self.svc.join_waitlist('DEF456', 'Ayse')
        self.svc.drop('DEF456', 'Ali')
        self.assertEqual(self.repo.students('DEF456'), ['Mert', 'Zeynep'])
        self.assertEqual(self.svc.waitlist('DEF456'), ['Ayse'])
        self.assertEqual(self.svc.free_seats('DEF456'), 0)

    def test_transfer_places_first_waiting_in_from_code(self):
        'transfer from_code dersinde bosalan yere o dersin ilk uygun bekleyenini yerlestirir; transfer None dondurur.'
        self.svc.join_waitlist('ABC123', 'Zeynep')
        self.svc.join_waitlist('ABC123', 'Mert')
        self.assertIsNone(self.svc.transfer('Ali', 'ABC123', 'MAT101'))
        self.assertEqual(self.repo.students('ABC123'), ['Zeynep'])
        self.assertEqual(self.repo.students('MAT101'), ['Ali'])
        self.assertEqual(self.svc.waitlist('ABC123'), ['Mert'])

    def test_transfer_into_code_does_not_place(self):
        'transfer to_code dersine yer acmaz; to_code bekleme listesi, uygun olmayan bekleyen varken degismez.'
        self.svc.join_waitlist('ABC123', 'Zeynep')
        self._open_fillers()
        for code in ['AAA001', 'AAA002', 'AAA003']:
            self.svc.enroll(code, 'Zeynep')
        self.svc.transfer('Ali', 'ABC123', 'MAT101')
        self.assertEqual(self.repo.students('ABC123'), [])
        self.assertEqual(self.svc.waitlist('ABC123'), ['Zeynep'])
        self.svc.transfer('Ali', 'MAT101', 'ABC123')
        self.assertEqual(self.repo.students('ABC123'), ['Ali'])
        self.assertEqual(self.svc.waitlist('ABC123'), ['Zeynep'])

    def test_stale_enrolled_waitlist_entry_skipped_and_removed(self):
        'Listede olup derse sonradan yazilmis ogrenci yerlestirmede atlanir ve listeden silinir.'
        self.svc.open_course('DEF456', 'Design', 2)
        self.svc.enroll('DEF456', 'Ali')
        self.svc.enroll('DEF456', 'Mert')
        self.svc.join_waitlist('DEF456', 'Zeynep')
        self._open_fillers()
        for code in ['AAA001', 'AAA002', 'AAA003']:
            self.svc.enroll(code, 'Zeynep')
        self.svc.drop('DEF456', 'Ali')
        self.assertEqual(self.repo.students('DEF456'), ['Mert'])
        self.assertEqual(self.svc.waitlist('DEF456'), ['Zeynep'])
        self.svc.drop('AAA001', 'Zeynep')
        self.svc.enroll('DEF456', 'Zeynep')
        self.assertEqual(self.svc.join_waitlist('DEF456', 'Ayse'), 2)
        self.svc.drop('DEF456', 'Mert')
        self.assertEqual(self.repo.students('DEF456'), ['Ayse', 'Zeynep'])
        self.assertEqual(self.svc.waitlist('DEF456'), [])

    def test_enroll_ignores_waitlist(self):
        'Bos yer varken enroll bekleme listesini yok sayar; bekleyen listede kalir.'
        self.svc.join_waitlist('ABC123', 'Zeynep')
        self._open_fillers()
        for code in ['AAA001', 'AAA002', 'AAA003']:
            self.svc.enroll(code, 'Zeynep')
        self.svc.drop('ABC123', 'Ali')
        self.svc.enroll('ABC123', 'Mert')
        self.assertEqual(self.repo.students('ABC123'), ['Mert'])
        self.assertEqual(self.svc.waitlist('ABC123'), ['Zeynep'])

    def test_snapshot_excludes_waitlist(self):
        'Bekleme listesi snapshot metnine girmez; snapshot yalnizca ders ve kayitli ogrencileri yazar.'
        self.svc.join_waitlist('ABC123', 'Zeynep')
        expected = json.dumps({'courses': [
            {'code': 'ABC123', 'title': 'Algebra', 'seats': 1, 'students': ['Ali']},
            {'code': 'MAT101', 'title': 'Calculus', 'seats': 30, 'students': []},
        ]}, sort_keys=True)
        self.assertEqual(self.repo.snapshot(), expected)

    def test_restore_loses_waitlist(self):
        'Depo geri yuklenip yeni CourseService kurulunca bekleme listesi bos olur.'
        self.svc.join_waitlist('ABC123', 'Zeynep')
        restored = CourseRepo.restore(self.repo.snapshot())
        new_service = CourseService(restored)
        self.assertEqual(new_service.waitlist('ABC123'), [])
