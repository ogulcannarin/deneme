# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_lib_books.py`, the acceptance suite the task owner approved before any code was written (ts37420ae1f8d9).
- Run: docker sandbox, `python -m unittest -v test_lib_books.py`.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_book_makes_copies_available | passed |
| test_add_duplicate_isbn_rejected | passed |
| test_available_counts_free_copies | passed |
| test_available_unknown_isbn_keyerror | passed |
| test_book_attributes_stored | passed |
| test_book_empty_isbn_rejected | passed |
| test_book_empty_title_rejected | passed |
| test_book_negative_copies_rejected | passed |
| test_book_zero_copies_accepted | passed |
| test_borrow_reduces_available | passed |
| test_borrow_same_member_twice_rejected | passed |
| test_borrow_unknown_isbn_keyerror | passed |
| test_borrow_up_to_copies_then_no_free_copy | passed |
| test_failed_borrow_leaves_records_unchanged | passed |
| test_failed_return_leaves_records_unchanged | passed |
| test_return_frees_copy | passed |
| test_return_not_borrowed_rejected | passed |

Run them locally from this folder: `python -m unittest -v test_lib_books.py`.
