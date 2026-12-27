# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_support_desk.py`, the acceptance suite the task owner approved before any code was written (ts8365dce72cd6).
- Run: docker sandbox, `python -m unittest -v test_support_desk.py`.
- Result: 24 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_answered_ticket_frees_agent_load | passed |
| test_answered_ticket_not_overdue | passed |
| test_calendar_supplied_by_caller_sets_open_hours | passed |
| test_calendar_time_zone_is_used | passed |
| test_closed_weekday_not_counted | passed |
| test_escalation_keeps_clock_running | passed |
| test_escalation_picks_least_loaded_next_tier_agent | passed |
| test_limit_depends_on_priority | passed |
| test_new_ticket_goes_to_agent_with_fewest_open_tickets | passed |
| test_new_ticket_goes_to_lowest_tier_agent | passed |
| test_ordered_tickets_highest_priority_first | passed |
| test_overdue_ticket_escalated_to_next_tier | passed |
| test_report_credits_agent_who_answered | passed |
| test_report_handled_and_on_time_ratio | passed |
| test_report_just_late_not_on_time | passed |
| test_report_on_time_boundary_counts_on_time | passed |
| test_report_ratio_is_fraction | passed |
| test_report_uses_business_hours | passed |
| test_ticket_exactly_at_limit_not_overdue | passed |
| test_ticket_not_overdue_not_escalated | passed |
| test_ticket_over_limit_detected | passed |
| test_tie_goes_to_first_registered_agent | passed |
| test_time_outside_business_hours_not_counted | passed |
| test_weekend_time_not_counted | passed |

Run them locally from this folder: `python -m unittest -v test_support_desk.py`.
