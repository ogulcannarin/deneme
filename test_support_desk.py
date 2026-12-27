import unittest
from datetime import datetime, timedelta, timezone, time
from support_desk import SupportDesk, BusinessCalendar

TZ = timezone(timedelta(hours=3))
HOURS = {d: (time(9, 0), time(17, 0)) for d in range(5)}
LIMITS = {1: 480, 2: 240, 3: 120}


def at(day, hour, minute):
    # January 2024: day 1 is a Monday, day 6 Saturday, day 7 Sunday.
    return datetime(2024, 1, day, hour, minute, tzinfo=TZ)


def make_desk(hours=None):
    cal = BusinessCalendar(HOURS if hours is None else hours, TZ)
    return SupportDesk(cal, LIMITS)


class SupportDeskTest(unittest.TestCase):

    def test_ordered_tickets_highest_priority_first(self):
        'add_ticket ile eklenen biletler ordered_tickets ile onem derecesine gore yuksekten dusuge id listesi olarak doner (r1).'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_ticket('a', 1, at(1, 10, 0))
        d.add_ticket('b', 3, at(1, 10, 1))
        d.add_ticket('c', 2, at(1, 10, 2))
        self.assertEqual(d.ordered_tickets(), ['b', 'c', 'a'])

    def test_new_ticket_goes_to_lowest_tier_agent(self):
        'add_agent(id, kademe) ile kayitli a1 (kademe 1) ve a2 (kademe 2) icin add_ticket en dusuk kademedeki a1 yi secer; assigned_agent(ticket_id) id string doner (r2).'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_agent('a2', 2)
        d.add_ticket('t', 1, at(1, 10, 0))
        self.assertEqual(d.assigned_agent('t'), 'a1')

    def test_tie_goes_to_first_registered_agent(self):
        'Ayni kademe ve esit acik bilet sayisinda add_ticket ilk kaydedilen a1 i secer; assigned_agent(ticket_id) a1 string doner (r2, q4).'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_agent('a2', 1)
        d.add_ticket('t1', 1, at(1, 10, 0))
        self.assertEqual(d.assigned_agent('t1'), 'a1')

    def test_new_ticket_goes_to_agent_with_fewest_open_tickets(self):
        'Ayni kademede a1 ve a2 varken add_ticket uc bileti sirayla a1, a2, a1 e atar; assigned_agent string doner (r2, q4).'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_agent('a2', 1)
        d.add_ticket('t1', 1, at(1, 10, 0))
        d.add_ticket('t2', 1, at(1, 10, 1))
        d.add_ticket('t3', 1, at(1, 10, 2))
        self.assertEqual(d.assigned_agent('t1'), 'a1')
        self.assertEqual(d.assigned_agent('t2'), 'a2')
        self.assertEqual(d.assigned_agent('t3'), 'a1')

    def test_answered_ticket_frees_agent_load(self):
        'respond(ticket_id, zaman) bileti kapatir ve temsilcinin acik sayisini azaltir; sonraki add_ticket en az acik biletli a1 e atar (r2, q4).'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_agent('a2', 1)
        d.add_ticket('t1', 1, at(1, 10, 0))
        d.add_ticket('t2', 1, at(1, 10, 1))
        d.add_ticket('t3', 1, at(1, 10, 2))
        d.respond('t1', at(1, 10, 5))
        d.respond('t3', at(1, 10, 6))
        d.add_ticket('t4', 1, at(1, 10, 7))
        self.assertEqual(d.assigned_agent('t4'), 'a1')

    def test_time_outside_business_hours_not_counted(self):
        'Mesai disi sure sayilmaz (r3, q7): oncelik 3 limit 120 dk, Pazartesi 16:00 acilis; find_overdue Sali 10:00 da [] , 10:01 de [t] doner.'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_ticket('t', 3, at(1, 16, 0))
        self.assertEqual(d.find_overdue(at(2, 10, 0)), [])
        self.assertEqual(d.find_overdue(at(2, 10, 1)), ['t'])

    def test_weekend_time_not_counted(self):
        'Hafta sonu suresi sayilmaz (r3, q7): oncelik 3 limit 120 dk, Cuma 16:00 acilis; find_overdue Pazartesi 10:00 da [] , 10:01 de [t] doner.'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_ticket('t', 3, at(5, 16, 0))
        self.assertEqual(d.find_overdue(at(8, 9, 0)), [])
        self.assertEqual(d.find_overdue(at(8, 10, 0)), [])
        self.assertEqual(d.find_overdue(at(8, 10, 1)), ['t'])

    def test_calendar_time_zone_is_used(self):
        'Takvimin saat dilimi kullanilir (q1, r3): BusinessCalendar tz UTC+3; UTC 13:00 acilan oncelik 3 bilet, Sali 07:01 UTC de find_overdue [t] doner.'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_ticket('t', 3, datetime(2024, 1, 1, 13, 0, tzinfo=timezone.utc))
        self.assertEqual(d.find_overdue(datetime(2024, 1, 2, 7, 1, tzinfo=timezone.utc)), ['t'])

    def test_calendar_supplied_by_caller_sets_open_hours(self):
        'Mesai takvimi cagiran tarafindan verilir (q1, r3): BusinessCalendar hours anahtari 0=Pazartesi, eksik gun kapali; Pazartesi kapaliyken Sali 11:00 de [] , 11:01 de [t].'
        hours = {d: (time(9, 0), time(17, 0)) for d in range(1, 7)}
        d = make_desk(hours)
        d.add_agent('a1', 1)
        d.add_ticket('t', 3, at(1, 10, 0))
        self.assertEqual(d.find_overdue(at(2, 11, 0)), [])
        self.assertEqual(d.find_overdue(at(2, 11, 1)), ['t'])

    def test_closed_weekday_not_counted(self):
        'Takvimde kapali gun sayilmaz (q1, r3): hours da Pazartesi yoksa, oncelik 3 bilet Pazartesi 16:00 da acilir; Sali 11:00 de [] , 11:01 de [t].'
        hours = {d: (time(9, 0), time(17, 0)) for d in range(1, 7)}
        d = make_desk(hours)
        d.add_agent('a1', 1)
        d.add_ticket('t', 3, at(1, 16, 0))
        self.assertEqual(d.find_overdue(at(2, 11, 0)), [])
        self.assertEqual(d.find_overdue(at(2, 11, 1)), ['t'])

    def test_ticket_over_limit_detected(self):
        'Limiti asan bilet tespit edilir (r4): oncelik 3 limit 120 dk, 10:00 acilis; find_overdue 12:01 de [t] doner.'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_ticket('t', 3, at(1, 10, 0))
        self.assertEqual(d.find_overdue(at(1, 12, 1)), ['t'])

    def test_ticket_exactly_at_limit_not_overdue(self):
        'Tam limitte (120 dk) bilet asilmis sayilmaz (r4): oncelik 3, 10:00 acilis; find_overdue 12:00 de [] doner.'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_ticket('t', 3, at(1, 10, 0))
        self.assertEqual(d.find_overdue(at(1, 12, 0)), [])

    def test_answered_ticket_not_overdue(self):
        'respond ile yanitlanan bilet find_overdue listesinde yer almaz (r4): oncelik 3 limit 120 dk, 10:00 acilis, 10:30 yanit; 15:00 de [] doner.'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_ticket('t', 3, at(1, 10, 0))
        d.respond('t', at(1, 10, 30))
        self.assertEqual(d.find_overdue(at(1, 15, 0)), [])

    def test_limit_depends_on_priority(self):
        'Her oncelik kendi limitine sahip (q2): limitler 1=480, 2=240, 3=120 dk; 10:00 acilan uc bilet, 13:20 de find_overdue yalniz [t3] doner.'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_ticket('t1', 1, at(1, 10, 0))
        d.add_ticket('t2', 2, at(1, 10, 0))
        d.add_ticket('t3', 3, at(1, 10, 0))
        self.assertEqual(d.find_overdue(at(1, 13, 20)), ['t3'])

    def test_overdue_ticket_escalated_to_next_tier(self):
        'escalate_overdue(now) asan biletlerin id listesini doner ve bileti ust kademedeki a2 (kademe 2) ye aktarir; assigned_agent a2 doner (r5, q3).'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_agent('a2', 2)
        d.add_ticket('t', 3, at(1, 10, 0))
        self.assertEqual(d.escalate_overdue(at(1, 12, 30)), ['t'])
        self.assertEqual(d.assigned_agent('t'), 'a2')

    def test_ticket_not_overdue_not_escalated(self):
        'Sinir asilmayan bilet icin escalate_overdue(now) [] doner ve bilet a1 de kalir; assigned_agent a1 doner (r5, q3).'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_agent('a2', 2)
        d.add_ticket('t', 3, at(1, 10, 0))
        self.assertEqual(d.escalate_overdue(at(1, 11, 0)), [])
        self.assertEqual(d.assigned_agent('t'), 'a1')

    def test_escalation_picks_least_loaded_next_tier_agent(self):
        'Aktarimda ust kademenin en az yuklu temsilcisi secilir (q3, r5): a2 ve a3 kademe 2; iki asan bilet a2 ve a3 e ayri gider; escalate_overdue ikisini de doner.'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_agent('a2', 2)
        d.add_agent('a3', 2)
        d.add_ticket('t0', 3, at(1, 10, 0))
        d.add_ticket('t1', 3, at(1, 10, 0))
        moved = d.escalate_overdue(at(1, 12, 30))
        self.assertCountEqual(moved, ['t0', 't1'])
        self.assertEqual({d.assigned_agent('t0'), d.assigned_agent('t1')}, {'a2', 'a3'})

    def test_escalation_keeps_clock_running(self):
        'Aktarimda sure sayaci sifirlanmaz (q8, r5): oncelik 3 bilet 10:00 acilir, 12:30 da escalate_overdue ile aktarilir; 12:31 de find_overdue [t] doner.'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_agent('a2', 2)
        d.add_ticket('t', 3, at(1, 10, 0))
        self.assertEqual(d.escalate_overdue(at(1, 12, 30)), ['t'])
        self.assertEqual(d.find_overdue(at(1, 12, 31)), ['t'])

    def test_report_handled_and_on_time_ratio(self):
        'agent_report() {temsilci_id: {handled: int, on_time_ratio: float}} doner (q5, r6): a1 de 3 bilet, 2 si yanitli (10:30 zamanli, 13:00 gecikmis, limit 120 dk); handled 2, on_time_ratio 0.5.'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_ticket('t1', 3, at(1, 10, 0))
        d.add_ticket('t2', 3, at(1, 10, 0))
        d.add_ticket('t3', 3, at(1, 10, 0))
        d.respond('t1', at(1, 10, 30))
        d.respond('t2', at(1, 13, 0))
        report = d.agent_report()
        self.assertEqual(report['a1']['handled'], 2)
        self.assertAlmostEqual(report['a1']['on_time_ratio'], 0.5)

    def test_report_on_time_boundary_counts_on_time(self):
        'agent_report: tam limitte (120 dk) yanitlanan bilet zamaninda sayilir; a1 icin on_time_ratio 1.0 (r6, q5).'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_ticket('t', 3, at(1, 10, 0))
        d.respond('t', at(1, 12, 0))
        report = d.agent_report()
        self.assertAlmostEqual(report['a1']['on_time_ratio'], 1.0)

    def test_report_just_late_not_on_time(self):
        'agent_report: limiti 1 dk asarak yanitlanan bilet zamaninda sayilmaz; a1 icin on_time_ratio 0.0 (r6, q5).'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_ticket('t', 3, at(1, 10, 0))
        d.respond('t', at(1, 12, 1))
        report = d.agent_report()
        self.assertAlmostEqual(report['a1']['on_time_ratio'], 0.0)

    def test_report_credits_agent_who_answered(self):
        'agent_report: kademe aktarimindan sonra yanitlayan a2 anahtarinda handled 1 olarak sayilir (r6, r5, q3).'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_agent('a2', 2)
        d.add_ticket('t', 3, at(1, 10, 0))
        d.escalate_overdue(at(1, 12, 30))
        d.respond('t', at(1, 12, 40))
        report = d.agent_report()
        self.assertEqual(report['a2']['handled'], 1)

    def test_report_ratio_is_fraction(self):
        "Desk.agent_report() returns {agent_id: {'handled': int, 'on_time_ratio': float}}; on_time_ratio is a fraction of handled tickets answered on time (e.g. 0.5), not a percentage."
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_ticket('t1', 3, at(1, 10, 0))
        d.add_ticket('t2', 3, at(1, 10, 0))
        d.add_ticket('t3', 3, at(1, 10, 0))
        d.respond('t1', at(1, 10, 10))
        d.respond('t2', at(1, 11, 0))
        d.respond('t3', at(1, 14, 0))
        report = d.agent_report()
        self.assertEqual(report['a1']['handled'], 3)
        self.assertAlmostEqual(report['a1']['on_time_ratio'], 2 / 3)

    def test_report_uses_business_hours(self):
        'agent_report: a1 icin handled ve on_time_ratio anahtarlari; yanit suresi mesai saatine gore: Cuma 16:00 acilis, Pazartesi 09:30 yanit (90 dk, limit 120) on_time_ratio 1.0 (r3, r6, q7).'
        d = make_desk()
        d.add_agent('a1', 1)
        d.add_ticket('t', 3, at(5, 16, 0))
        d.respond('t', at(8, 9, 30))
        report = d.agent_report()
        self.assertAlmostEqual(report['a1']['on_time_ratio'], 1.0)


if __name__ == '__main__':
    unittest.main()
