# paragraph_breaker

Standard-library Python module for choosing line breaks for a whole paragraph.

## API

- `break_lines(words, width)` returns the lines with the lowest total raggedness. Ties are resolved by fewer lines, then by more words on the first differing line.
- `raggedness(lines, width)` returns the total cost of all lines except the last one.
- `justify(words, width)` uses the same breaks as `break_lines` and pads every non-last multi-word line to exactly `width` characters. Extra spaces go to the leftmost gaps.

## Cost

A non-last line costs `(width - len(line)) ** 2`. The last line costs 0.

## Errors

Invalid input raises `ValueError`: width below 1, an empty word, a word containing whitespace, or a word longer than width. A non-string word raises `TypeError`.

## Complexity

The dynamic program runs in O(n * width) time for n words.
