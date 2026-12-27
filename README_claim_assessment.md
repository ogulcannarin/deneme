# Claim Assessment

Pure-Python module `claim_assessment.py` for evaluating insurance claims against a policy.

## Types

- `Policy(policy_id, covered_causes, start_date, end_date, deductible, annual_limit, paid_this_year=0)`: covered causes are a collection of cause names. Start and end dates are inclusive.
- `Claim(claim_id, policy_id, loss_date, cause, amount, suspicious=False)`: the caller sets `suspicious` to route a claim to review.
- `Assessment(claim_id, status, payable, reserved)`: status is `approved`, `rejected` or `review`.

## Functions

- `assess_claim(policy, claim)` evaluates one claim without changing the policy. A claim is rejected when its cause is not covered or its loss date is outside the validity window. Otherwise the payable amount is `amount - deductible` (never below zero), capped at the remaining annual limit. Suspicious claims get status `review` with payable 0.
- `process_claims(policy, claims)` processes claims in input order. Approved payouts and review reservations are added to `policy.paid_this_year`. Decisions are stored on the policy, so a repeated `claim_id` returns its earlier result without a new payment.

## Money

Amounts use `decimal.Decimal`. Float inputs are converted through their repr to avoid binary rounding drift.
