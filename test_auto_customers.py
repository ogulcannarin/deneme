import datetime
import unittest
import uuid

from auto_database import connect
from auto_customers import add_customer
from auto_vehicles import add_vehicle
from auto_mechanics import add_mechanic
from auto_workorders import open_work_order, assign_mechanic, finish_work_order, get_work_order
from auto_stock import add_part, use_part, list_stock
from auto_invoices import issue_invoice, get_invoice
from auto_reports import monthly_report
from program_runner import run_program


def new_db():
    return connect(':memory:')


def open_order(conn):
    cid = add_customer(conn, 'Ali Yılmaz', '05551234567')
    vid = add_vehicle(conn, cid, '34ABC123', 'Fiat Egea')
    return open_work_order(conn, vid, 'brakes squeal')


def finished_order(conn):
    oid = open_order(conn)
    finish_work_order(conn, oid)
    return oid


def this_month():
    today = datetime.date.today()
    return today.year, today.month


class CustomerTests(unittest.TestCase):
    def test_add_customer_returns_new_id(self):
        '''add_customer bir int id döndürür; ikinci müşteri farklı id alır ve id ile araç kaydedilebilir.'''
        conn = new_db()
        a = add_customer(conn, 'Ali Yılmaz', '05551234567')
        b = add_customer(conn, 'Ayşe Demir', '05321112233')
        self.assertIsInstance(a, int)
        self.assertNotEqual(a, b)
        add_vehicle(conn, a, '34ABC123', 'Fiat Egea')

    def test_customer_needs_name_and_phone(self):
        '''Ad veya telefon boşsa add_customer ValueError verir.'''
        conn = new_db()
        with self.assertRaises(ValueError):
            add_customer(conn, '', '05551234567')
        with self.assertRaises(ValueError):
            add_customer(conn, 'Ali Yılmaz', '')


class VehicleTests(unittest.TestCase):
    def test_vehicle_registered_for_customer_is_usable_on_order(self):
        '''add_vehicle int id döndürür; bu id ile açılan iş emrinin vehicle_id değeri aynı id olur.'''
        conn = new_db()
        cid = add_customer(conn, 'Ali Yılmaz', '05551234567')
        vid = add_vehicle(conn, cid, '34ABC123', 'Fiat Egea')
        self.assertIsInstance(vid, int)
        oid = open_work_order(conn, vid, 'brakes squeal')
        self.assertEqual(get_work_order(conn, oid)['vehicle_id'], vid)

    def test_vehicle_needs_plate_and_model(self):
        '''Plaka veya model boşsa add_vehicle ValueError verir.'''
        conn = new_db()
        cid = add_customer(conn, 'Ali Yılmaz', '05551234567')
        with self.assertRaises(ValueError):
            add_vehicle(conn, cid, '', 'Fiat Egea')
        with self.assertRaises(ValueError):
            add_vehicle(conn, cid, '34ABC123', '')

    def test_vehicle_needs_existing_customer(self):
        '''Var olmayan müşteri id ile add_vehicle ValueError verir.'''
        conn = new_db()
        with self.assertRaises(ValueError):
            add_vehicle(conn, 999, '34ABC123', 'Fiat Egea')


class MechanicTests(unittest.TestCase):
    def test_add_mechanic_returns_id_usable_for_assignment(self):
        '''add_mechanic bir int id döndürür ve bu id iş emrine atanabilir.'''
        conn = new_db()
        mid = add_mechanic(conn, 'Mehmet Usta')
        self.assertIsInstance(mid, int)
        oid = open_order(conn)
        assign_mechanic(conn, oid, mid)


class WorkOrderTests(unittest.TestCase):
    def test_open_order_status_open_with_complaint(self):
        "open_work_order(conn, vehicle_id, complaint) returns an id; get_work_order returns a dict with keys 'status' (= 'open'), 'complaint' (the given text, e.g. 'brakes squeal') and 'vehicle_id'."
        conn = new_db()
        cid = add_customer(conn, 'Ali Yılmaz', '05551234567')
        vid = add_vehicle(conn, cid, '34ABC123', 'Fiat Egea')
        oid = open_work_order(conn, vid, 'brakes squeal')
        order = get_work_order(conn, oid)
        self.assertEqual(order['status'], 'open')
        self.assertEqual(order['complaint'], 'brakes squeal')
        self.assertEqual(order['vehicle_id'], vid)

    def test_open_order_needs_existing_vehicle(self):
        '''Var olmayan araç id ile iş emri açılırsa ValueError verilir.'''
        conn = new_db()
        with self.assertRaises(ValueError):
            open_work_order(conn, 999, 'brakes squeal')

    def test_assign_mechanic_stored_on_order(self):
        '''assign_mechanic ustayı iş emrine kaydeder; get_work_order mechanic_id değerini bu usta id'si olarak verir.'''
        conn = new_db()
        mid = add_mechanic(conn, 'Mehmet Usta')
        oid = open_order(conn)
        assign_mechanic(conn, oid, mid)
        self.assertEqual(get_work_order(conn, oid)['mechanic_id'], mid)

    def test_finish_sets_status_finished(self):
        '''finish_work_order sonrası iş emrinin status değeri 'finished' olur.'''
        conn = new_db()
        oid = open_order(conn)
        finish_work_order(conn, oid)
        self.assertEqual(get_work_order(conn, oid)['status'], 'finished')


class InventoryTests(unittest.TestCase):
    def test_add_part_listed_with_code_name_price_quantity(self):
        '''add_part sonrası list_stock içinde ('F01', 'Oil filter', 150.0, 4) satırı bulunur.'''
        conn = new_db()
        add_part(conn, 'F01', 'Oil filter', 150.0, 4)
        self.assertIn(('F01', 'Oil filter', 150.0, 4), list_stock(conn))

    def test_use_part_returns_remaining_quantity(self):
        '''use_part kalan adedi döndürür: 4 adetten 2 kullanılınca 2 kalır ve list_stock adedi 2 gösterir.'''
        conn = new_db()
        add_part(conn, 'F01', 'Oil filter', 150.0, 4)
        oid = open_order(conn)
        self.assertEqual(use_part(conn, oid, 'F01', 2), 2)
        self.assertIn(('F01', 'Oil filter', 150.0, 2), list_stock(conn))

    def test_use_part_may_use_whole_stock(self):
        '''Stok adedinin tamamı kullanılabilir: 4 adetten 4 kullanılınca kalan 0 olur.'''
        conn = new_db()
        add_part(conn, 'F01', 'Oil filter', 150.0, 4)
        oid = open_order(conn)
        self.assertEqual(use_part(conn, oid, 'F01', 4), 0)

    def test_use_part_more_than_stock_refused_stock_unchanged(self):
        '''Stoktan fazla parça kullanılırsa ValueError verilir ve stok 4 adet olarak kalır.'''
        conn = new_db()
        add_part(conn, 'F01', 'Oil filter', 150.0, 4)
        oid = open_order(conn)
        with self.assertRaises(ValueError):
            use_part(conn, oid, 'F01', 5)
        self.assertIn(('F01', 'Oil filter', 150.0, 4), list_stock(conn))

    def test_list_stock_lists_every_part(self):
        '''list_stock her parçayı kod, ad, birim fiyat ve adetiyle listeler.'''
        conn = new_db()
        add_part(conn, 'F01', 'Oil filter', 150.0, 4)
        add_part(conn, 'B02', 'Brake pad', 300.0, 2)
        stock = list_stock(conn)
        self.assertIn(('F01', 'Oil filter', 150.0, 4), stock)
        self.assertIn(('B02', 'Brake pad', 300.0, 2), stock)

    def test_stock_kept_after_reconnect(self):
        '''Stok dosyada tutulur: bağlantı kapatılıp yeniden açılınca parça hâlâ list_stock içinde bulunur.'''
        path = '/tmp/shop_' + uuid.uuid4().hex + '.db'
        conn = connect(path)
        add_part(conn, 'F01', 'Oil filter', 150.0, 4)
        conn.close()
        conn2 = connect(path)
        self.assertIn(('F01', 'Oil filter', 150.0, 4), list_stock(conn2))
        conn2.close()


class InvoiceTests(unittest.TestCase):
    def test_invoice_lists_parts_labour_and_total(self):
        '''Fatura parts [('F01', 2, 150.0)], labour 400.0 (2.0 saat x 200.0), total 700.0 (parça + işçilik) ve int number verir.'''
        conn = new_db()
        add_part(conn, 'F01', 'Oil filter', 150.0, 4)
        oid = finished_order(conn)
        use_part(conn, oid, 'F01', 2)
        inv = issue_invoice(conn, oid, 2.0, 200.0)
        self.assertIsInstance(inv['number'], int)
        self.assertEqual(inv['parts'], [('F01', 2, 150.0)])
        self.assertEqual(inv['labour'], 400.0)
        self.assertEqual(inv['total'], 700.0)

    def test_labour_is_hours_times_hourly_rate(self):
        '''İşçilik saat x saat ücreti: 2.5 x 120.0 = 300.0; parça yoksa total yalnız işçiliğe eşittir.'''
        conn = new_db()
        oid = finished_order(conn)
        inv = issue_invoice(conn, oid, 2.5, 120.0)
        self.assertEqual(inv['labour'], 300.0)
        self.assertEqual(inv['total'], 300.0)
        self.assertEqual(inv['parts'], [])

    def test_invoice_refused_for_unfinished_order(self):
        '''Bitmemiş iş emri için fatura kesilirse ValueError verilir.'''
        conn = new_db()
        oid = open_order(conn)
        with self.assertRaises(ValueError):
            issue_invoice(conn, oid, 1.0, 100.0)

    def test_second_invoice_refused_nothing_changed(self):
        "A second issue_invoice for the same work order raises ValueError; monthly_report(conn, year, month) returns a dict with key 'invoice_count' (1) and 'total' (700.0) unchanged."
        conn = new_db()
        add_part(conn, 'F01', 'Oil filter', 150.0, 4)
        oid = finished_order(conn)
        use_part(conn, oid, 'F01', 2)
        issue_invoice(conn, oid, 2.0, 200.0)
        with self.assertRaises(ValueError):
            issue_invoice(conn, oid, 1.0, 100.0)
        year, month = this_month()
        report = monthly_report(conn, year, month)
        self.assertEqual(report['invoice_count'], 1)
        self.assertEqual(report['total'], 700.0)

    def test_invoice_numbers_differ(self):
        '''Her fatura kendi numarasını alır: iki iş emrinin faturaları farklı numaralıdır.'''
        conn = new_db()
        add_part(conn, 'F01', 'Oil filter', 150.0, 4)
        o1 = finished_order(conn)
        o2 = finished_order(conn)
        n1 = issue_invoice(conn, o1, 1.0, 100.0)['number']
        n2 = issue_invoice(conn, o2, 1.0, 100.0)['number']
        self.assertNotEqual(n1, n2)

    def test_invoice_shown_again_same(self):
        '''get_invoice aynı fatura numarası için aynı numara, parçalar, işçilik ve toplamı döndürür.'''
        conn = new_db()
        add_part(conn, 'F01', 'Oil filter', 150.0, 4)
        oid = finished_order(conn)
        use_part(conn, oid, 'F01', 2)
        inv = issue_invoice(conn, oid, 2.0, 200.0)
        self.assertEqual(get_invoice(conn, inv['number']), inv)


class ReportTests(unittest.TestCase):
    def test_report_counts_invoices_of_month_total_and_parts(self):
        '''Bu ayın raporu invoice_count 1, total 700.0 ve parts_used {'F01': 2} verir.'''
        conn = new_db()
        add_part(conn, 'F01', 'Oil filter', 150.0, 4)
        oid = finished_order(conn)
        use_part(conn, oid, 'F01', 2)
        issue_invoice(conn, oid, 2.0, 200.0)
        year, month = this_month()
        report = monthly_report(conn, year, month)
        self.assertEqual(report['invoice_count'], 1)
        self.assertEqual(report['total'], 700.0)
        self.assertEqual(report['parts_used'], {'F01': 2})

    def test_report_other_month_is_empty(self):
        '''Faturası başka ayda kalan rapor: 2000 Ocak için invoice_count 0, total 0.0 ve parts_used boş sözlüktür.'''
        conn = new_db()
        add_part(conn, 'F01', 'Oil filter', 150.0, 4)
        oid = finished_order(conn)
        use_part(conn, oid, 'F01', 2)
        issue_invoice(conn, oid, 2.0, 200.0)
        report = monthly_report(conn, 2000, 1)
        self.assertEqual(report['invoice_count'], 0)
        self.assertEqual(report['total'], 0.0)
        self.assertEqual(report['parts_used'], {})

    def test_report_sums_invoices_and_parts(self):
        '''Ayın birden çok faturası toplanır: 2 fatura, toplam 950.0 ve F01 adedi 3 olur.'''
        conn = new_db()
        add_part(conn, 'F01', 'Oil filter', 150.0, 4)
        a = finished_order(conn)
        use_part(conn, a, 'F01', 2)
        issue_invoice(conn, a, 2.0, 200.0)
        b = finished_order(conn)
        use_part(conn, b, 'F01', 1)
        issue_invoice(conn, b, 1.0, 100.0)
        year, month = this_month()
        report = monthly_report(conn, year, month)
        self.assertEqual(report['invoice_count'], 2)
        self.assertEqual(report['total'], 950.0)
        self.assertEqual(report['parts_used'], {'F01': 3})

    def test_report_excludes_parts_of_uninvoiced_order(self):
        '''Faturası kesilmemiş iş emrinin parçaları rapora girmez: parts_used yalnız faturalı F01 adedi 1 gösterir.'''
        conn = new_db()
        add_part(conn, 'F01', 'Oil filter', 150.0, 4)
        a = finished_order(conn)
        use_part(conn, a, 'F01', 1)
        issue_invoice(conn, a, 1.0, 100.0)
        b = open_order(conn)
        use_part(conn, b, 'F01', 2)
        year, month = this_month()
        report = monthly_report(conn, year, month)
        self.assertEqual(report['parts_used'], {'F01': 1})


class ProgramTests(unittest.TestCase):
    def test_customer_and_vehicle_show_ids_and_owner(self):
        '''Müşteri ekleme 'customer id: 1' gösterir; sonraki açılışta araç 'vehicle id: 1' ve 'owner: Ali Yılmaz' gösterir.'''
        run_program(self, 'shop.py', args=['add-customer', 'Ali Yılmaz', '05551234567'], shows=['customer id: 1'])
        run_program(self, 'shop.py', args=['add-vehicle', '1', '34ABC123', 'Fiat Egea'], shows=['vehicle id: 1', 'owner: Ali Yılmaz'])

    def test_stock_kept_after_restart_and_listed(self):
        '''Parça eklenir ('part added: F01'); sonraki açılışta list-stock 'F01 Oil filter 150.00 4' satırını gösterir.'''
        run_program(self, 'shop.py', args=['add-part', 'F01', 'Oil filter', '150', '4'], shows=['part added: F01'])
        run_program(self, 'shop.py', args=['list-stock'], shows=['F01 Oil filter 150.00 4'])

    def test_job_flow_shows_mechanic_status_and_stock(self):
        '''İş akışı: 'order 1 mechanic: Mehmet Usta', 'status: open', 'stock left: 2' ve bitişte 'status: finished' gösterilir.'''
        run_program(self, 'shop.py', args=['add-customer', 'Ayşe Demir Kaya', '05321112233'], shows=['customer id: 1'])
        run_program(self, 'shop.py', args=['add-vehicle', '1', '06XYZ99', 'Renault Clio'], shows=['owner: Ayşe Demir Kaya'])
        run_program(self, 'shop.py', args=['add-mechanic', 'Mehmet Usta'], shows=['mechanic id: 1'])
        run_program(self, 'shop.py', args=['open-order', '1', 'brakes squeal'], shows=['work order id: 1', 'status: open'])
        run_program(self, 'shop.py', args=['assign', '1', '1'], shows=['order 1 mechanic: Mehmet Usta'])
        run_program(self, 'shop.py', args=['add-part', 'F01', 'Oil filter', '150', '4'], shows=['part added: F01'])
        run_program(self, 'shop.py', args=['use-part', '1', 'F01', '2'], shows=['stock left: 2'])
        run_program(self, 'shop.py', args=['finish', '1'], shows=['status: finished'])

    def test_invoice_and_report_flow(self):
        '''Fatura 'invoice number: 1', 'labour: 400.00', 'total: 700.00' ve 'part F01 x2 @ 150.00' gösterir; 2000 Ocak raporu 'invoices: 0' gösterir.'''
        run_program(self, 'shop.py', args=['add-customer', 'Ali Yılmaz', '05551234567'], shows=['customer id: 1'])
        run_program(self, 'shop.py', args=['add-vehicle', '1', '34ABC123', 'Fiat Egea'], shows=['vehicle id: 1'])
        run_program(self, 'shop.py', args=['open-order', '1', 'brakes squeal'], shows=['work order id: 1'])
        run_program(self, 'shop.py', args=['add-part', 'F01', 'Oil filter', '150', '4'], shows=['part added: F01'])
        run_program(self, 'shop.py', args=['use-part', '1', 'F01', '2'], shows=['stock left: 2'])
        run_program(self, 'shop.py', args=['finish', '1'], shows=['status: finished'])
        run_program(self, 'shop.py', args=['invoice', '1', '2', '200'], shows=['invoice number: 1', 'labour: 400.00', 'total: 700.00', 'part F01 x2 @ 150.00'])
        run_program(self, 'shop.py', args=['report', '2000', '1'], shows=['invoices: 0'])

    def test_invoice_refused_for_unfinished_order(self):
        '''Bitmemiş iş emri için invoice komutu hata verir ve çıkış kodu 2 olur.'''
        run_program(self, 'shop.py', args=['add-customer', 'Ali Yılmaz', '05551234567'], shows=['customer id: 1'])
        run_program(self, 'shop.py', args=['add-vehicle', '1', '34ABC123', 'Fiat Egea'], shows=['vehicle id: 1'])
        run_program(self, 'shop.py', args=['open-order', '1', 'brakes squeal'], shows=['work order id: 1'])
        run_program(self, 'shop.py', args=['invoice', '1', '2', '200'], exit_code=2)

    def test_stock_shortage_refused_stock_unchanged(self):
        '''Stoktan fazla kullanım hata verir (çıkış kodu 2); sonra list-stock 'F01 Oil filter 150.00 1' satırını gösterir.'''
        run_program(self, 'shop.py', args=['add-customer', 'Ali Yılmaz', '05551234567'], shows=['customer id: 1'])
        run_program(self, 'shop.py', args=['add-vehicle', '1', '34ABC123', 'Fiat Egea'], shows=['vehicle id: 1'])
        run_program(self, 'shop.py', args=['open-order', '1', 'brakes squeal'], shows=['work order id: 1'])
        run_program(self, 'shop.py', args=['add-part', 'F01', 'Oil filter', '150', '1'], shows=['part added: F01'])
        run_program(self, 'shop.py', args=['use-part', '1', 'F01', '5'], exit_code=2)
        run_program(self, 'shop.py', args=['list-stock'], shows=['F01 Oil filter 150.00 1'])

    def test_duplicate_invoice_refused(self):
        '''İlk fatura 'total: 400.00' gösterir; aynı iş emri için ikinci invoice komutu hata verir ve çıkış kodu 2 olur.'''
        run_program(self, 'shop.py', args=['add-customer', 'Ali Yılmaz', '05551234567'], shows=['customer id: 1'])
        run_program(self, 'shop.py', args=['add-vehicle', '1', '34ABC123', 'Fiat Egea'], shows=['vehicle id: 1'])
        run_program(self, 'shop.py', args=['open-order', '1', 'brakes squeal'], shows=['work order id: 1'])
        run_program(self, 'shop.py', args=['finish', '1'], shows=['status: finished'])
        run_program(self, 'shop.py', args=['invoice', '1', '2', '200'], shows=['total: 400.00'])
        run_program(self, 'shop.py', args=['invoice', '1', '2', '200'], exit_code=2)

    def test_show_invoice_repeats_total(self):
        '''Kesilen fatura show-invoice ile aynı 'invoice number: 1' ve 'total: 400.00' değerleriyle tekrar gösterilir.'''
        run_program(self, 'shop.py', args=['add-customer', 'Ali Yılmaz', '05551234567'], shows=['customer id: 1'])
        run_program(self, 'shop.py', args=['add-vehicle', '1', '34ABC123', 'Fiat Egea'], shows=['vehicle id: 1'])
        run_program(self, 'shop.py', args=['open-order', '1', 'brakes squeal'], shows=['work order id: 1'])
        run_program(self, 'shop.py', args=['finish', '1'], shows=['status: finished'])
        run_program(self, 'shop.py', args=['invoice', '1', '2', '200'], shows=['invoice number: 1'])
        run_program(self, 'shop.py', args=['show-invoice', '1'], shows=['invoice number: 1', 'total: 400.00'])
