# anagrams

`group_anagrams(words)` groups input strings that are anagrams of each other.

- Comparison is case-insensitive (`str.lower()` is applied to each word).
- Every character of the lowercased word counts, including spaces, hyphens and apostrophes, so `'a-b'` and `'ab'` are not anagrams.
- Groups are ordered by the position of their first word in the input.
- Words inside a group keep input order and are returned exactly as written.
- An empty input list returns `[]`.

Example:

```python
from anagrams import group_anagrams

group_anagrams(['listen', 'silent', 'enlist', 'google'])
# [['listen', 'silent', 'enlist'], ['google']]
```
