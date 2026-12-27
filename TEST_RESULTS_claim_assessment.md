# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_claim_assessment.py`, the acceptance suite the task owner approved before any code was written (ts790ecb0b48de).
- Run: docker sandbox, `python -m unittest -v test_claim_assessment.py`.
- Result: 25 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_assess_does_not_change_paid | passed |
| test_cap_at_remaining_limit | passed |
| test_covered_cause_is_paid | passed |
| test_deductible_subtracted_before_limit | passed |
| test_duplicate_claim_in_one_call | passed |
| test_duplicate_claim_returns_earlier_result | passed |
| test_loss_below_deductible_approved_zero | passed |
| test_loss_day_after_end_rejected | passed |
| test_loss_day_before_start_rejected | passed |
| test_loss_equal_to_deductible_approved_zero | passed |
| test_loss_on_end_date_accepted | passed |
| test_loss_on_start_date_accepted | passed |
| test_loss_one_above_deductible_pays_one | passed |
| test_payable_capped_at_annual_limit | passed |
| test_payable_exactly_remaining_limit | passed |
| test_payable_is_amount_minus_deductible | passed |
| test_process_adds_approved_to_paid | passed |
| test_process_cumulative_total | passed |
| test_rejected_claim_adds_nothing | passed |
| test_result_order_and_fields | passed |
| test_review_reserves_limit | passed |
| test_suspicious_claim_goes_to_review | passed |
| test_suspicious_claim_not_paid_in_process | passed |
| test_suspicious_flag_default_false | passed |
| test_uncovered_cause_rejected | passed |

Run them locally from this folder: `python -m unittest -v test_claim_assessment.py`.
