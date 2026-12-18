# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `prefix_index.test.ts`, the acceptance suite the task owner approved before any code was written (ts313f72d6387b).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 35 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| PrefixIndex > PrefixIndex is exported from the prefix_index module and starts empty | passed |
| PrefixIndex > a whitespace-only word such as a single space is accepted by add and counted by size | passed |
| PrefixIndex > add accepts weight 1 as the smallest positive integer | passed |
| PrefixIndex > add stores a word lower-cased so weight finds it in any letter case | passed |
| PrefixIndex > add throws RangeError when the word is empty | passed |
| PrefixIndex > add throws RangeError when weight is 0 | passed |
| PrefixIndex > add throws RangeError when weight is negative | passed |
| PrefixIndex > add throws RangeError when weight is not an integer | passed |
| PrefixIndex > adding a word in another letter case adds to the same stored word | passed |
| PrefixIndex > adding an existing word adds the new weight to its current weight | passed |
| PrefixIndex > an index holding 50000 words still returns correct complete, countPrefix and size results | passed |
| PrefixIndex > complete orders by weight descending, then by plain string order ascending | passed |
| PrefixIndex > complete returns an empty array when k is 0 | passed |
| PrefixIndex > complete returns an empty array when k is negative | passed |
| PrefixIndex > complete returns an empty array when no word starts with the prefix | passed |
| PrefixIndex > complete returns exactly k words when more than k match | passed |
| PrefixIndex > complete returns fewer than k words when fewer match | passed |
| PrefixIndex > complete returns up to k words starting with the prefix, matched case-insensitively | passed |
| PrefixIndex > complete with the empty prefix returns words of every letter | passed |
| PrefixIndex > countPrefix matches the prefix case-insensitively, as complete does | passed |
| PrefixIndex > countPrefix returns how many stored words start with the prefix | passed |
| PrefixIndex > countPrefix with the empty prefix returns the number of all stored words | passed |
| PrefixIndex > decay accepts a factor of 0.5 | passed |
| PrefixIndex > decay multiplies each weight by the factor and rounds down | passed |
| PrefixIndex > decay removes every word whose weight becomes 0 | passed |
| PrefixIndex > decay throws RangeError for a factor above 1 | passed |
| PrefixIndex > decay throws RangeError for a factor of 0 | passed |
| PrefixIndex > decay throws RangeError for a factor of 1 | passed |
| PrefixIndex > decay throws RangeError for a negative factor | passed |
| PrefixIndex > equal-weight words are ordered by plain < order, where a shorter prefix word comes first | passed |
| PrefixIndex > remove deletes a word matched case-insensitively and returns true | passed |
| PrefixIndex > remove returns false for a word that is not stored | passed |
| PrefixIndex > size returns the number of distinct words, not the total weight | passed |
| PrefixIndex > the example from the request gives ["car","care"] for complete("ca",2) and 3 for countPrefix("car") | passed |
| PrefixIndex > weight returns the current weight case-insensitively and 0 for an absent word | passed |
