import unittest
from subscription import Subscription


def make(trial=14, start=10, price=999):
    return Subscription(price, start, trial)


class CreationTests(unittest.TestCase):
    def test_price_must_be_positive_int(self):
        'price 0, -1, 9.5 or the string 999 raises ValueError; price 1 is accepted and charged at creation.'
        for bad in (0, -1, 9.5, '999'):
            with self.assertRaises(ValueError):
                Subscription(bad, 10)
        self.assertEqual(Subscription(1, 10).charges(), [(10, 1)])

    def test_trial_days_must_be_non_negative_int(self):
        'trial_days -1 or 1.5 raises ValueError; trial_days 0 is accepted.'
        for bad in (-1, 1.5):
            with self.assertRaises(ValueError):
                Subscription(999, 10, bad)
        self.assertEqual(Subscription(999, 10, 0).status, 'active')

    def test_status_trialing_with_trial(self):
        'With trial_days 14 the initial status is trialing.'
        self.assertEqual(make(trial=14).status, 'trialing')

    def test_status_active_without_trial(self):
        'With trial_days 0 the initial status is active.'
        self.assertEqual(make(trial=0).status, 'active')

    def test_no_trial_charges_start_day_at_creation(self):
        'Without trial, creating Subscription(999, 10) records charge (10, 999) and next billing day is 40.'
        sub = make(trial=0, start=10, price=999)
        self.assertEqual(sub.charges(), [(10, 999)])
        self.assertEqual(sub.next_billing_day(), 40)

    def test_trial_creation_has_no_charge(self):
        'With trial 14 and start 10, creation records no charge and next billing day is 24.'
        sub = make(trial=14, start=10)
        self.assertEqual(sub.charges(), [])
        self.assertEqual(sub.next_billing_day(), 24)

    def test_no_day_processed_without_advance(self):
        'Creating a trial subscription processes only start_day: status stays trialing and no charge is recorded.'
        sub = make(trial=14, start=10)
        self.assertEqual(sub.status, 'trialing')
        self.assertEqual(sub.charges(), [])


class BillingTests(unittest.TestCase):
    def test_example_charges_24_54_84(self):
        'Price 999, start 10, trial 14: advance_to(84) gives charges (24,999), (54,999), (84,999).'
        sub = make(trial=14, start=10, price=999)
        sub.advance_to(84)
        self.assertEqual(sub.charges(), [(24, 999), (54, 999), (84, 999)])
        self.assertEqual(sub.status, 'active')

    def test_status_trialing_until_first_billing_day(self):
        'Status stays trialing through day 23 and becomes active on the first billing day 24.'
        sub = make(trial=14, start=10)
        sub.advance_to(23)
        self.assertEqual(sub.status, 'trialing')
        sub.advance_to(24)
        self.assertEqual(sub.status, 'active')

    def test_next_billing_day_moves_30_days(self):
        'next_billing_day is 24, then 54 after the charge on 24, then 84 after the charge on 54.'
        sub = make(trial=14, start=10)
        self.assertEqual(sub.next_billing_day(), 24)
        sub.advance_to(24)
        self.assertEqual(sub.next_billing_day(), 54)
        sub.advance_to(54)
        self.assertEqual(sub.next_billing_day(), 84)

    def test_advance_to_same_day_is_noop(self):
        'After advance_to(30), calling advance_to(30) again changes neither charges nor status.'
        sub = make(trial=14, start=10)
        sub.advance_to(30)
        sub.advance_to(30)
        self.assertEqual(sub.charges(), [(24, 999)])
        self.assertEqual(sub.status, 'active')

    def test_advance_to_earlier_day_raises(self):
        'advance_to(29) after advance_to(30) raises ValueError and leaves charges unchanged.'
        sub = make(trial=14, start=10)
        sub.advance_to(30)
        with self.assertRaises(ValueError):
            sub.advance_to(29)
        self.assertEqual(sub.charges(), [(24, 999)])


class CardTests(unittest.TestCase):
    def test_set_card_valid_does_not_process_days(self):
        'set_card_valid(False) alone does not process day 24: status stays trialing and next billing stays 24.'
        sub = make(trial=14, start=10)
        sub.set_card_valid(False)
        self.assertEqual(sub.status, 'trialing')
        self.assertEqual(sub.next_billing_day(), 24)

    def test_invalid_card_on_billing_day_sets_past_due(self):
        'Card invalid on billing day 24: status becomes past_due and no charge is recorded.'
        sub = make(trial=14, start=10)
        sub.set_card_valid(False)
        sub.advance_to(24)
        self.assertEqual(sub.status, 'past_due')
        self.assertEqual(sub.charges(), [])

    def test_card_change_applies_to_unprocessed_days(self):
        'Card set invalid after creation but before advance_to(24) makes day 24 fail: status past_due.'
        sub = make(trial=14, start=10)
        sub.set_card_valid(False)
        sub.advance_to(24)
        self.assertEqual(sub.status, 'past_due')

    def test_retry_next_day_success_records_charge(self):
        'Invalid on 24, valid when day 25 is processed: charge (25, 999), status active, next billing 54.'
        sub = make(trial=14, start=10, price=999)
        sub.set_card_valid(False)
        sub.advance_to(24)
        sub.set_card_valid(True)
        sub.advance_to(25)
        self.assertEqual(sub.charges(), [(25, 999)])
        self.assertEqual(sub.status, 'active')
        self.assertEqual(sub.next_billing_day(), 54)

    def test_retry_third_day_success_keeps_anchor(self):
        'Invalid through day 26, valid on day 27 (third retry): charge (27, 999), status active, next billing 54.'
        sub = make(trial=14, start=10, price=999)
        sub.set_card_valid(False)
        sub.advance_to(26)
        self.assertEqual(sub.status, 'past_due')
        sub.set_card_valid(True)
        sub.advance_to(27)
        self.assertEqual(sub.charges(), [(27, 999)])
        self.assertEqual(sub.status, 'active')
        self.assertEqual(sub.next_billing_day(), 54)

    def test_retries_exhausted_cancels_on_day_27(self):
        'Card invalid on days 24 to 27: status is past_due on day 26 and cancelled on day 27, with no charges and next billing None.'
        sub = make(trial=14, start=10, price=999)
        sub.set_card_valid(False)
        sub.advance_to(26)
        self.assertEqual(sub.status, 'past_due')
        sub.advance_to(27)
        self.assertEqual(sub.status, 'cancelled')
        self.assertEqual(sub.charges(), [])
        self.assertIsNone(sub.next_billing_day())

    def test_cancelled_after_retries_stays_cancelled(self):
        'After retries are exhausted, a valid card on later days does not revive the subscription or add charges.'
        sub = make(trial=14, start=10, price=999)
        sub.set_card_valid(False)
        sub.advance_to(27)
        sub.set_card_valid(True)
        sub.advance_to(40)
        self.assertEqual(sub.status, 'cancelled')
        self.assertEqual(sub.charges(), [])


class CancelTests(unittest.TestCase):
    def test_status_is_read_only(self):
        'Assigning to status raises AttributeError.'
        sub = make()
        with self.assertRaises(AttributeError):
            sub.status = 'active'

    def test_cancel_trialing_is_immediate(self):
        'cancel() on a trialing subscription makes status cancelled at once, with next billing None and no charges.'
        sub = make(trial=14, start=10)
        sub.cancel()
        self.assertEqual(sub.status, 'cancelled')
        self.assertIsNone(sub.next_billing_day())
        self.assertEqual(sub.charges(), [])

    def test_cancel_past_due_is_immediate(self):
        'cancel() on a past_due subscription makes status cancelled at once; a later valid card on day 25 does not charge.'
        sub = make(trial=14, start=10)
        sub.set_card_valid(False)
        sub.advance_to(24)
        sub.cancel()
        self.assertEqual(sub.status, 'cancelled')
        sub.set_card_valid(True)
        sub.advance_to(25)
        self.assertEqual(sub.status, 'cancelled')
        self.assertEqual(sub.charges(), [])

    def test_cancel_active_stays_active_until_billing_day(self):
        'Active subscription with pending cancel: on day 39 status is active, charges unchanged, next_billing_day is 40 (the billing day, still returned while pending).'
        sub = make(trial=0, start=10, price=999)
        sub.cancel()
        sub.advance_to(39)
        self.assertEqual(sub.status, 'active')
        self.assertEqual(sub.charges(), [(10, 999)])
        self.assertEqual(sub.next_billing_day(), 40)

    def test_pending_cancel_applies_on_billing_day_without_charge(self):
        'Pending cancel on an active subscription: on billing day 40 status becomes cancelled, no charge is recorded, next billing None.'
        sub = make(trial=0, start=10, price=999)
        sub.cancel()
        sub.advance_to(40)
        self.assertEqual(sub.status, 'cancelled')
        self.assertEqual(sub.charges(), [(10, 999)])
        self.assertIsNone(sub.next_billing_day())

    def test_cancel_with_pending_cancellation_raises(self):
        'A second cancel() while a cancellation is pending raises ValueError.'
        sub = make(trial=0, start=10)
        sub.cancel()
        with self.assertRaises(ValueError):
            sub.cancel()

    def test_cancel_when_already_cancelled_raises(self):
        'cancel() on an already cancelled subscription raises ValueError.'
        sub = make(trial=14, start=10)
        sub.cancel()
        with self.assertRaises(ValueError):
            sub.cancel()


if __name__ == '__main__':
    unittest.main()
