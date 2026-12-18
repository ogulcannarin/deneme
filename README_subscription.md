# Subscription billing model

`subscription.py` provides the `Subscription` class, a standard-library-only model of one customer's monthly billing. Time is an integer day number and is advanced explicitly with `advance_to(day)`.

## Usage

```python
from subscription import Subscription

sub = Subscription(999, 10, trial_days=14)
sub.advance_to(84)
print(sub.charges())  # [(24, 999), (54, 999), (84, 999)]
```

## Behaviour

- `Subscription(price, start_day, trial_days=0)` validates `price` (positive int) and `trial_days` (non-negative int), raising `ValueError` otherwise.
- The first billing day is `start_day + trial_days`, then every 30 days.
- `set_card_valid(ok)` only sets the card flag. Each day is judged by the flag in force when `advance_to` processes it.
- A failed billing day moves the subscription to `past_due`. Retries happen on the next three days. A successful retry keeps billing anchored to the missed billing day. After the third failed retry the subscription is `cancelled`.
- `cancel()` cancels trialing and past_due subscriptions immediately. An active subscription is cancelled on its next billing day without a charge.
- `status` is read-only. `charges()` returns a copy of the charge list. `next_billing_day()` returns `None` once cancelled.
