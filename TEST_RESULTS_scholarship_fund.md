# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_scholarship_fund.py`, the acceptance suite the task owner approved before any code was written (ts8416cc638285).
- Run: docker sandbox, `python -m unittest -v test_scholarship_fund.py`.
- Result: 18 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_budget_exactly_covered_gives_all_payments | passed |
| test_budget_one_short_gives_eleven_payments | passed |
| test_cut_in_month_one_cancels_all_payments | passed |
| test_every_payment_uses_fixed_monthly_amount | passed |
| test_first_ranked_gets_all_twelve_months | passed |
| test_freed_money_goes_to_next_in_rank | passed |
| test_freed_money_without_waiting_applicant_stays_unspent | passed |
| test_gpa_breaks_tie_between_equal_income | passed |
| test_income_status_ranks_before_gpa | passed |
| test_left_school_stops_payments_from_month | passed |
| test_lost_eligibility_stops_payments_from_month | passed |
| test_only_freed_monthly_amount_is_passed_on | passed |
| test_partial_award_for_next_applicant | passed |
| test_rank_ignores_insertion_order | passed |
| test_report_lists_every_payment | passed |
| test_report_totals_after_cut | passed |
| test_second_ranked_gets_partial_year | passed |
| test_total_never_exceeds_budget | passed |

Run them locally from this folder: `python -m unittest -v test_scholarship_fund.py`.
