# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_auto_customers.py`, the acceptance suite the task owner approved before any code was written (ts93f730ad74c1).
- Run: docker sandbox, `python -m unittest -v test_auto_customers.py`.
- Result: 34 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python shop.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_add_customer_returns_new_id | passed |
| test_add_mechanic_returns_id_usable_for_assignment | passed |
| test_add_part_listed_with_code_name_price_quantity | passed |
| test_assign_mechanic_stored_on_order | passed |
| test_customer_and_vehicle_show_ids_and_owner | passed |
| test_customer_needs_name_and_phone | passed |
| test_duplicate_invoice_refused | passed |
| test_finish_sets_status_finished | passed |
| test_invoice_and_report_flow | passed |
| test_invoice_lists_parts_labour_and_total | passed |
| test_invoice_numbers_differ | passed |
| test_invoice_refused_for_unfinished_order | passed |
| test_invoice_refused_for_unfinished_order | passed |
| test_invoice_shown_again_same | passed |
| test_job_flow_shows_mechanic_status_and_stock | passed |
| test_labour_is_hours_times_hourly_rate | passed |
| test_list_stock_lists_every_part | passed |
| test_open_order_needs_existing_vehicle | passed |
| test_open_order_status_open_with_complaint | passed |
| test_report_counts_invoices_of_month_total_and_parts | passed |
| test_report_excludes_parts_of_uninvoiced_order | passed |
| test_report_other_month_is_empty | passed |
| test_report_sums_invoices_and_parts | passed |
| test_second_invoice_refused_nothing_changed | passed |
| test_show_invoice_repeats_total | passed |
| test_stock_kept_after_reconnect | passed |
| test_stock_kept_after_restart_and_listed | passed |
| test_stock_shortage_refused_stock_unchanged | passed |
| test_use_part_may_use_whole_stock | passed |
| test_use_part_more_than_stock_refused_stock_unchanged | passed |
| test_use_part_returns_remaining_quantity | passed |
| test_vehicle_needs_existing_customer | passed |
| test_vehicle_needs_plate_and_model | passed |
| test_vehicle_registered_for_customer_is_usable_on_order | passed |

Run them locally from this folder: `python -m unittest -v test_auto_customers.py`.
