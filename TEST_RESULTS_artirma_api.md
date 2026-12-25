# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_artirma_api.py`, the acceptance suite the task owner approved before any code was written (tsaaa1b0e4dfc4).
- Run: docker sandbox, `python -m unittest -v test_artirma_api.py`.
- Result: 54 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_auction_stays_open_until_closed_by_hand | passed |
| test_bid_201_returns_updated_auction | passed |
| test_bid_amount_negative_422 | passed |
| test_bid_amount_one_accepted | passed |
| test_bid_amount_zero_422 | passed |
| test_bid_count_increments | passed |
| test_bid_on_closed_auction_409 | passed |
| test_bid_unknown_auction_404 | passed |
| test_bids_list_empty | passed |
| test_bids_list_in_acceptance_order | passed |
| test_bids_unknown_404 | passed |
| test_close_already_closed_409 | passed |
| test_close_makes_status_closed | passed |
| test_close_unknown_404 | passed |
| test_close_with_bids_returns_winner_and_price | passed |
| test_close_without_bids_returns_nulls | passed |
| test_create_app_returns_fastapi_application | passed |
| test_create_app_returns_new_instance_each_call | passed |
| test_create_auction_has_all_fields_and_initial_values | passed |
| test_create_default_min_step_is_one | passed |
| test_create_empty_title_422 | passed |
| test_create_ids_start_at_one_and_increase | passed |
| test_create_min_step_one_accepted | passed |
| test_create_min_step_zero_422 | passed |
| test_create_returns_201_with_auction | passed |
| test_create_start_price_negative_422 | passed |
| test_create_start_price_one_accepted | passed |
| test_create_start_price_zero_422 | passed |
| test_create_whitespace_title_422 | passed |
| test_default_min_step_applies_to_bids | passed |
| test_delete_closed_with_bid_409 | passed |
| test_delete_unknown_404 | passed |
| test_delete_with_bid_409_keeps_auction | passed |
| test_delete_without_bids_204_and_removed | passed |
| test_deleted_id_not_reused | passed |
| test_each_app_starts_with_empty_store | passed |
| test_empty_bidder_422 | passed |
| test_first_bid_at_start_price_accepted | passed |
| test_first_bid_below_start_price_409 | passed |
| test_get_auction_returns_200 | passed |
| test_get_unknown_404 | passed |
| test_highest_bidder_cannot_bid_again_409 | passed |
| test_list_empty_returns_empty_list | passed |
| test_list_invalid_status_422 | passed |
| test_list_returns_id_order | passed |
| test_list_status_filter_closed | passed |
| test_list_status_filter_open | passed |
| test_module_level_app_serves_get_auctions | passed |
| test_module_level_app_starts_empty | passed |
| test_next_bid_needs_min_step | passed |
| test_rejected_bid_changes_nothing | passed |
| test_unknown_auction_404_on_all_endpoints | passed |
| test_validation_before_closed_409 | passed |
| test_validation_before_unknown_404 | passed |

Run them locally from this folder: `python -m unittest -v test_artirma_api.py`.
