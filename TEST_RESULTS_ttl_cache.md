# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_ttl_cache.py`, the acceptance suite the task owner approved before any code was written (ts3f3a33ee2bbc).
- Run: docker sandbox, `python -m unittest -v test_ttl_cache.py`.
- Result: 15 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_capacity_below_one_raises | passed |
| test_capacity_one_accepted | passed |
| test_expired_removed_before_lru | passed |
| test_get_at_ttl_raises_keyerror | passed |
| test_get_does_not_renew_write_time | passed |
| test_get_missing_key_raises_keyerror | passed |
| test_get_refreshes_recency | passed |
| test_get_within_ttl_returns_value | passed |
| test_new_key_evicts_lru | passed |
| test_overwrite_renews_expiry | passed |
| test_overwrite_when_full_does_not_evict | passed |
| test_put_then_get_returns_value | passed |
| test_ttl_below_one_raises | passed |
| test_ttl_one_accepted | passed |
| test_write_counts_as_use | passed |

Run them locally from this folder: `python -m unittest -v test_ttl_cache.py`.
