# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_three_way_merge.py`, the acceptance suite the task owner approved before any code was written (ts9ebf02ee6a54).
- Run: docker sandbox, `python -m unittest -v test_three_way_merge.py`.
- Result: 22 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_adjacent_changes_merge | passed |
| test_conflict_fields | passed |
| test_conflict_markers_exact | passed |
| test_deletion_and_edit_merge | passed |
| test_deletion_vs_edit_conflict | passed |
| test_fixed_numbers_after_other_resolved | passed |
| test_insertions_at_different_places_merge | passed |
| test_invalid_choice_valueerror | passed |
| test_multiline_conflict_block | passed |
| test_no_change_returns_base | passed |
| test_non_overlapping_changes_merge | passed |
| test_numbering_from_zero_in_order | passed |
| test_partial_resolve_keeps_markers | passed |
| test_resolve_again_replaces_choice | passed |
| test_resolve_ours | passed |
| test_resolve_theirs | passed |
| test_resolve_without_choice_keeps_markers | passed |
| test_returns_text_and_conflicts | passed |
| test_same_change_appears_once | passed |
| test_same_line_different_change_conflict | passed |
| test_unchanged_part_stays | passed |
| test_unknown_conflict_id_keyerror | passed |

Run them locally from this folder: `python -m unittest -v test_three_way_merge.py`.
