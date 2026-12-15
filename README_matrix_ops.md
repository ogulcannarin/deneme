# matrix_ops

A single-file, standard-library-only Python module for basic operations on integer matrices.

A matrix is a list of rows, where each row is a list of ints (`list[list[int]]`).

## API

### `transpose(m)`

Returns the transpose of `m` as a new matrix, so that `result[j][i] == m[i][j]`. The input is not modified.

### `multiply(a, b)`

Returns the matrix product of `a` and `b` as a new matrix of size rows(a) x cols(b). The input matrices are not modified.

Raises `ValueError` when the number of columns of `a` differs from the number of rows of `b`.

## Validation

Both functions validate every operand and raise `ValueError` when a matrix is:

- not a list, or empty (`[]`),
- made of rows that are not lists, or that are empty,
- ragged (rows with different lengths).

## Notes

- The module uses only the Python standard library.
- Results are freshly constructed lists and do not share row objects with the inputs.
