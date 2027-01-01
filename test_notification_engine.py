import unittest
from datetime import datetime, timedelta

from notification_engine import NotificationEngine


class FakeClock:
    def __init__(self, start):
        self.now = start

    def __call__(self):
        return self.now

    def advance(self, delta):
        self.now = self.now + delta


T0 = datetime(2026, 6, 1, 12, 0)


class NotificationEngineTest(unittest.TestCase):
    def setUp(self):
        self.clock = FakeClock(T0)
        self.engine = NotificationEngine(self.clock)

    def go_online(self, phone='phone-1'):
        self.engine.set_phone_online(phone, True)

    def test_submit_returns_int_id_with_queued_status(self):
        "submit('phone-1', 'Merhaba', expires_at) bir int id döndürür; status(id) hemen 'queued' olur. expires_at mutlak datetime'dır."
        nid = self.engine.submit('phone-1', 'Merhaba', T0 + timedelta(hours=1))
        self.assertIsInstance(nid, int)
        self.assertEqual(self.engine.status(nid), 'queued')

    def test_due_hands_out_message_of_online_phone(self):
        "Çevrimiçi 'phone-1' için due() tam olarak [(id, 'phone-1', 'Merhaba')] listesi döndürür; her öğe (int id, telefon id, mesaj) üçlüsüdür."
        self.go_online()
        nid = self.engine.submit('phone-1', 'Merhaba', T0 + timedelta(hours=1))
        self.assertEqual(self.engine.due(), [(nid, 'phone-1', 'Merhaba')])

    def test_status_sent_after_due(self):
        "'phone-1' çevrimiçiyken submit edilen bildirim due() ile verilince status(id) 'sent' olur. Telefon için set_phone_online('phone-1', True) kullanılır."
        self.go_online()
        nid = self.engine.submit('phone-1', 'a', T0 + timedelta(hours=1))
        self.engine.due()
        self.assertEqual(self.engine.status(nid), 'sent')

    def test_status_delivered_after_acknowledge(self):
        "due() sonrası acknowledge(id) çağrılınca status(id) 'delivered' döner ve zaman ilerletilince de 'delivered' kalır. Telefon 'phone-1'."
        self.go_online()
        nid = self.engine.submit('phone-1', 'a', T0 + timedelta(hours=1))
        self.engine.due()
        self.engine.acknowledge(nid)
        self.assertEqual(self.engine.status(nid), 'delivered')
        self.clock.advance(timedelta(minutes=5))
        self.assertEqual(self.engine.status(nid), 'delivered')

    def test_status_names_are_the_four_words(self):
        "Durum değerleri yalnızca 'queued', 'sent', 'delivered', 'expired' dizgileridir; sırasıyla queued, sent, delivered ve süresi dolmuş bildirim expired görülmelidir. Telefon 'phone-1'."
        self.go_online()
        nid = self.engine.submit('phone-1', 'a', T0 + timedelta(hours=1))
        seen = [self.engine.status(nid)]
        self.engine.due()
        seen.append(self.engine.status(nid))
        self.engine.acknowledge(nid)
        seen.append(self.engine.status(nid))
        nid2 = self.engine.submit('phone-1', 'b', T0 + timedelta(minutes=10))
        self.clock.advance(timedelta(minutes=11))
        seen.append(self.engine.status(nid2))
        self.assertEqual(seen, ['queued', 'sent', 'delivered', 'expired'])

    def test_offline_phone_not_handed_out(self):
        "set_phone_online('phone-1', False) ile kapalı telefonun bildirimi due() listesinde yer almaz (boş liste []) ve status(id) 'queued' kalır."
        self.engine.set_phone_online('phone-1', False)
        nid = self.engine.submit('phone-1', 'a', T0 + timedelta(hours=1))
        self.assertEqual(self.engine.due(), [])
        self.assertEqual(self.engine.status(nid), 'queued')

    def test_held_notification_delivered_when_phone_comes_online(self):
        "Kapalı 'phone-1'e gönderilen bildirim due() ile verilmez; set_phone_online('phone-1', True) sonrası due() [(id, 'phone-1', mesaj)] döndürür."
        self.engine.set_phone_online('phone-1', False)
        nid = self.engine.submit('phone-1', 'a', T0 + timedelta(hours=1))
        self.assertEqual(self.engine.due(), [])
        self.go_online()
        self.assertEqual(self.engine.due(), [(nid, 'phone-1', 'a')])

    def test_going_offline_stops_delivery(self):
        "set_phone_online('phone-1', False) çağrıldıktan sonra yeni submit edilen bildirimler due() listesinde görünmez; due() boş liste [] döner."
        self.go_online()
        self.engine.set_phone_online('phone-1', False)
        self.engine.submit('phone-1', 'a', T0 + timedelta(hours=1))
        self.assertEqual(self.engine.due(), [])

    def test_only_online_phones_listed(self):
        "Çevrimiçi 'phone-1' ve kapalı 'phone-2' için yalnızca phone-1'in bildirimi due() listesinde [(id, 'phone-1', mesaj)] olarak yer alır; phone-2 yoktur."
        self.go_online('phone-1')
        self.engine.set_phone_online('phone-2', False)
        a = self.engine.submit('phone-1', 'a', T0 + timedelta(hours=1))
        self.engine.submit('phone-2', 'b', T0 + timedelta(hours=1))
        self.assertEqual(self.engine.due(), [(a, 'phone-1', 'a')])

    def test_same_phone_handed_out_in_submission_order(self):
        "'phone-1'e önce submit edilen bildirim, sonra gönderilenden önce due() ile [(id, 'phone-1', mesaj)] olarak verilir; mesajlar 'a' ve 'b' ile ayrılır."
        self.go_online()
        first = self.engine.submit('phone-1', 'a', T0 + timedelta(hours=1))
        self.engine.submit('phone-1', 'b', T0 + timedelta(hours=1))
        self.assertEqual(self.engine.due(), [(first, 'phone-1', 'a')])

    def test_at_most_one_per_phone(self):
        "'phone-1'e iki bildirim submit edilip due() çağrılınca dönen liste uzunluğu en fazla 1 olur; her öğe (id, telefon, mesaj) üçlüsüdür."
        self.go_online()
        self.engine.submit('phone-1', 'a', T0 + timedelta(hours=1))
        self.engine.submit('phone-1', 'b', T0 + timedelta(hours=1))
        self.assertEqual(len(self.engine.due()), 1)

    def test_later_not_handed_until_earlier_acknowledged(self):
        "'phone-1'e önce ve sonra gönderilen bildirimlerde, ilki acknowledge(id) edilmeden ikinci due() ile verilmez; onaylanınca [(id, 'phone-1', 'b')] döner."
        self.go_online()
        first = self.engine.submit('phone-1', 'a', T0 + timedelta(hours=1))
        second = self.engine.submit('phone-1', 'b', T0 + timedelta(hours=1))
        self.engine.due()
        self.assertEqual(self.engine.due(), [(first, 'phone-1', 'a')])
        self.engine.acknowledge(first)
        self.assertEqual(self.engine.due(), [(second, 'phone-1', 'b')])

    def test_phones_are_independent(self):
        """Bir telefondaki onaylanmamış bildirim diğer telefonun bildirimini engellemez."""
        self.go_online('phone-1')
        self.go_online('phone-2')
        a = self.engine.submit('phone-1', 'a', T0 + timedelta(hours=1))
        b = self.engine.submit('phone-2', 'b', T0 + timedelta(hours=1))
        self.engine.due()
        self.assertCountEqual([(a, 'phone-1', 'a'), (b, 'phone-2', 'b')], self.engine.due())

    def test_unacknowledged_sent_is_handed_out_again(self):
        """Onaylanmayan 'sent' bildirim sonraki due() çağrısında yeniden verilir."""
        self.go_online()
        nid = self.engine.submit('phone-1', 'a', T0 + timedelta(hours=1))
        self.assertEqual(self.engine.due(), [(nid, 'phone-1', 'a')])
        self.assertEqual(self.engine.due(), [(nid, 'phone-1', 'a')])

    def test_report_failure_returns_to_queued(self):
        """report_failure durumu 'queued' yapar ve bildirim due() ile yeniden verilir."""
        self.go_online()
        nid = self.engine.submit('phone-1', 'a', T0 + timedelta(hours=1))
        self.engine.due()
        self.engine.report_failure(nid)
        self.assertEqual(self.engine.status(nid), 'queued')
        self.assertEqual(self.engine.due(), [(nid, 'phone-1', 'a')])

    def test_retry_without_limit(self):
        """Başarısız denemelerin sayısı ne olursa olsun, onaylanmamış bildirim verilmeye devam eder."""
        self.go_online()
        nid = self.engine.submit('phone-1', 'a', T0 + timedelta(hours=1))
        for _ in range(20):
            self.assertEqual(self.engine.due(), [(nid, 'phone-1', 'a')])
            self.engine.report_failure(nid)
        self.assertEqual(self.engine.due(), [(nid, 'phone-1', 'a')])

    def test_acknowledged_never_handed_out_again(self):
        """Onaylanan bildirim bir daha due() listesinde görünmez."""
        self.go_online()
        nid = self.engine.submit('phone-1', 'a', T0 + timedelta(hours=1))
        self.engine.due()
        self.engine.acknowledge(nid)
        self.assertEqual(self.engine.due(), [])

    def test_expiry_boundary_still_deliverable_at_expiry_time(self):
        """Son geçerlilik anının tam kendisinde bildirim hâlâ verilebilir; bir an sonra süresi geçmiş sayılır."""
        self.go_online()
        expires = T0 + timedelta(hours=1)
        nid = self.engine.submit('phone-1', 'a', expires)
        self.clock.now = expires
        self.assertEqual(self.engine.due(), [(nid, 'phone-1', 'a')])
        self.engine.report_failure(nid)
        self.clock.now = expires + timedelta(seconds=1)
        self.assertEqual(self.engine.due(), [])

    def test_expired_not_handed_out(self):
        """Süresi geçen bildirim due() ile verilmez ve durumu 'expired' olur."""
        self.go_online()
        nid = self.engine.submit('phone-1', 'a', T0 + timedelta(minutes=10))
        self.clock.advance(timedelta(minutes=11))
        self.assertEqual(self.engine.due(), [])
        self.assertEqual(self.engine.status(nid), 'expired')

    def test_expired_status_visible_without_due(self):
        """Süre geçtikten sonra durum sorgusu due() çağrılmadan da 'expired' döndürür."""
        nid = self.engine.submit('phone-1', 'a', T0 + timedelta(minutes=10))
        self.clock.advance(timedelta(minutes=11))
        self.assertEqual(self.engine.status(nid), 'expired')

    def test_expired_while_phone_closed_never_handed_out(self):
        """Kapalıyken süresi geçen bildirim, telefon açılınca da verilmez."""
        self.engine.set_phone_online('phone-1', False)
        nid = self.engine.submit('phone-1', 'a', T0 + timedelta(minutes=10))
        self.clock.advance(timedelta(minutes=11))
        self.go_online()
        self.assertEqual(self.engine.due(), [])
        self.assertEqual(self.engine.status(nid), 'expired')

    def test_expired_earlier_releases_later(self):
        """Önceki bildirim süresi geçince aynı telefonun sonraki bildirimi verilir."""
        self.go_online()
        self.engine.submit('phone-1', 'a', T0 + timedelta(minutes=10))
        second = self.engine.submit('phone-1', 'b', T0 + timedelta(hours=2))
        self.clock.advance(timedelta(minutes=11))
        self.assertEqual(self.engine.due(), [(second, 'phone-1', 'b')])

    def test_each_notification_has_own_expiry(self):
        """Her bildirimin kendi son geçerlilik zamanı vardır; biri geçince diğeri etkilenmez."""
        self.go_online()
        first = self.engine.submit('phone-1', 'a', T0 + timedelta(minutes=10))
        self.assertEqual(self.engine.due(), [(first, 'phone-1', 'a')])
        self.engine.acknowledge(first)
        second = self.engine.submit('phone-1', 'b', T0 + timedelta(hours=5))
        self.clock.advance(timedelta(hours=1))
        self.assertEqual(self.engine.due(), [(second, 'phone-1', 'b')])
        self.assertEqual(self.engine.status(first), 'delivered')

    def test_no_expiry_never_expires(self):
        """Son geçerlilik zamanı verilmeyen bildirim hiç süresi dolmaz."""
        self.go_online()
        nid = self.engine.submit('phone-1', 'a')
        self.clock.advance(timedelta(days=365 * 5))
        self.assertEqual(self.engine.due(), [(nid, 'phone-1', 'a')])
        self.assertEqual(self.engine.status(nid), 'sent')
