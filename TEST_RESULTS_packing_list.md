# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_packing_list.py`, the acceptance suite the task owner approved before any code was written (ts9e2b53441a2c).
- Run: docker sandbox, `python -m unittest -v test_packing_list.py`.
- Result: 12 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python packing_app.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_added_item_missing | passed |
| test_all_packed_missing_empty | passed |
| test_missing_keeps_add_order | passed |
| test_multiword_name_single_item | passed |
| test_multiword_packed_single_item | passed |
| test_new_list_missing_empty | passed |
| test_packed_item_not_missing | passed |
| test_program_cok_kelimeli_ad | passed |
| test_program_ekle_liste_gosterir | passed |
| test_program_eksikler_paketlenmemisler | passed |
| test_program_isaretle_paketlendi | passed |
| test_program_paketlenen_eksiklerde_yok | passed |

Run them locally from this folder: `python -m unittest -v test_packing_list.py`.
