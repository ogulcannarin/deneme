# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_shelf_books.py`, the acceptance suite the task owner approved before any code was written (ts8a058619b29d).
- Run: docker sandbox, `python -m unittest -v test_shelf_books.py`.
- Result: 22 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_book_returns_none_and_sets_copies | passed |
| test_available_returns_int | passed |
| test_available_unknown_keyerror | passed |
| test_book_attributes | passed |
| test_borrow_decreases_available | passed |
| test_borrow_last_copy_leaves_zero | passed |
| test_borrow_same_member_twice_valueerror | passed |
| test_borrow_unknown_isbn_keyerror | passed |
| test_borrow_without_copy_valueerror | passed |
| test_different_members_can_borrow_same_isbn | passed |
| test_duplicate_isbn_rejected | passed |
| test_empty_isbn_rejected | passed |
| test_empty_title_rejected | passed |
| test_failed_add_leaves_library_unchanged | passed |
| test_failed_borrow_leaves_library_unchanged | passed |
| test_failed_return_leaves_library_unchanged | passed |
| test_negative_copies_rejected | passed |
| test_return_increases_available | passed |
| test_return_not_borrowed_valueerror | passed |
| test_return_then_borrow_again | passed |
| test_return_unknown_isbn_valueerror | passed |
| test_zero_copies_accepted | passed |

Run them locally from this folder: `python -m unittest -v test_shelf_books.py`.
