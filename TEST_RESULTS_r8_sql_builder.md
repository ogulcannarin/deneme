# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_sql_builder.test.ts`, the acceptance suite the task owner approved before any code was written (ts8849bebef4d4).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| buildInsert > builds a single-column insert with placeholder $1 | passed |
| buildInsert > doubles a double quote inside a column name | passed |
| buildInsert > doubles a double quote inside the table name | passed |
| buildInsert > keeps each value unchanged in its position in values | passed |
| buildInsert > lists columns in the key order of the row object | passed |
| buildInsert > never writes a value into the text and returns it only in values | passed |
| buildInsert > never writes numeric values into the text | passed |
| buildInsert > numbers placeholders $1 through $n in column order for three columns | passed |
| buildInsert > returns an object whose text is a string and whose values is an array | passed |
| buildInsert > returns the example text and values for table users and row { name: "a", age: 3 } | passed |
| buildInsert > returns values in column order matching the key order of the row | passed |
| buildInsert > throws an Error for a row with no columns | passed |
| buildInsert > wraps each column name in double quotes | passed |
| buildInsert > wraps the table name in double quotes | passed |
