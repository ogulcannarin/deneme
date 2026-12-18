# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `spell_suggest_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts3dcea08154d2).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 37 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestCorrect > A lower-case or mixed-case misspelling gives a lower-case suggestion: helo becomes hello and wrOld becomes | passed |
| TestCorrect > A misspelling at distance 2 from a dictionary word is corrected: ab becomes abcd | passed |
| TestCorrect > A misspelling at distance 3 from every dictionary word is left unchanged: abc stays abc | passed |
| TestCorrect > A misspelling with an upper-case first letter gives a suggestion with its first letter upper-cased: Helo b | passed |
| TestCorrect > A single upper-case letter counts as first-letter upper-case, not all-upper: A becomes At | passed |
| TestCorrect > A word already in the dictionary is unchanged in any case: Correct(Hello hello) returns Hello hello | passed |
| TestCorrect > A word with no suggestion stays unchanged: zzzzzzzz | passed |
| TestCorrect > An all upper-case misspelling of more than one letter gives an upper-case suggestion: HELO becomes HELLO | passed |
| TestCorrect > Correct uses the best Suggest result: xat becomes bat when bat has frequency 9 and cat has 1 | passed |
| TestCorrect > Correct(Helo, wrold! HELP me) returns Hello, world! HELP me | passed |
| TestCorrect > Maximal letter runs are words and other characters split them: a1t becomes at1at | passed |
| TestCorrect > Text without letters is returned unchanged: 123 , !? | passed |
| TestCorrect > Unicode letters form words: cafe becomes café and CAFE becomes CAFÉ | passed |
| TestDistance > Distance against an empty string is the length of the other string, and Distance of two empty strings is  | passed |
| TestDistance > Distance counts runes not bytes: café versus cafe is 1 and 日本 versus 日本語 is 1 | passed |
| TestDistance > Distance(abcd, acbd) is 1: one adjacent transposition | passed |
| TestDistance > Distance(ca, abc) is 3, so a substring is never edited twice | passed |
| TestDistance > Distance(kitten, sitting) is 3 | passed |
| TestDistance > Identical strings have distance 0 | passed |
| TestDistance > One insertion, one deletion or one substitution each cost 1 | passed |
| TestDistance > Swapping two adjacent letters costs 1: Distance(ab, ba) is 1 and Distance(wrold, world) is 1 | passed |
| TestNewDictionary > Keys equal after lower-casing have their frequencies added: Bat 2 plus bat 3 outranks Cat 4 | passed |
| TestNewDictionary > NewDictionary does not keep the map: changing it afterwards does not change the dictionary | passed |
| TestNewDictionary > NewDictionary does not modify the map passed in | passed |
| TestNewDictionary > NewDictionary lower-cases stored words: Hello in the map is found by Suggest(hello, 0, 5) | passed |
| TestSuggest > A dictionary word is its own best suggestion at distance 0: Suggest(the, 0, 5) returns [the] | passed |
| TestSuggest > A word with no dictionary word within maxDist gives an empty result | passed |
| TestSuggest > Equal distance and frequency orders alphabetically: Suggest(xat, 1, 10) over bat 5 and cat 5 returns [bat  | passed |
| TestSuggest > Equal distance orders by frequency descending: Suggest(xat, 1, 10) over cat 9, bat 5, hat 1 returns [cat b | passed |
| TestSuggest > Suggest lower-cases its word before matching: Suggest(WOR, 2, 5) returns [word world] | passed |
| TestSuggest > Suggest orders by distance ascending before frequency: Suggest(the, 1, 5) over then 100 and the 1 returns  | passed |
| TestSuggest > Suggest returns only words within maxDist: Suggest(wor, 1, 5) returns [word] | passed |
| TestSuggest > Suggest(wor, 2, 5) returns [word world] | passed |
| TestSuggest > limit 0 and a negative limit both give an empty result | passed |
| TestSuggest > limit equal to the number of matches returns all matches: Suggest(wor, 2, 2) returns [word world] | passed |
| TestSuggest > limit keeps only the best entries: Suggest(wor, 2, 1) returns [word] | passed |
| TestSuggest > maxDist 0 returns nothing when the word is not in the dictionary: Suggest(wor, 0, 5) is empty | passed |
