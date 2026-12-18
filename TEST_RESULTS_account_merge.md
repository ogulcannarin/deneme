# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `account_merge.test.ts`, the acceptance suite the task owner approved before any code was written (ts76e32843b437).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 27 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| mergeAccounts > 100000 accounts with distinct e-mails give 100000 people in input order | passed |
| mergeAccounts > a chain of 100000 accounts merges into one person with 100001 e-mails | passed |
| mergeAccounts > accounts linked through a chain of shared e-mails form one person even if the first and last share nothi | passed |
| mergeAccounts > accounts sharing an e-mail after trimming and lower-casing are one person | passed |
| mergeAccounts > accounts whose e-mails are all blank are never merged and each is output alone with emails equal to an e | passed |
| mergeAccounts > an account with an empty e-mail list is output alone with emails equal to an empty array | passed |
| mergeAccounts > an e-mail repeated within one account appears once in the output | passed |
| mergeAccounts > blank e-mails are ignored when the account also has real e-mails | passed |
| mergeAccounts > e-mails are lower-cased with String toLowerCase so non-ASCII letters also match | passed |
| mergeAccounts > emails are sorted in plain string order so a10@x comes before a2@x | passed |
| mergeAccounts > emails of a merged person are the union of its accounts emails without duplicates | passed |
| mergeAccounts > mergeAccounts does not modify the input array or its account objects | passed |
| mergeAccounts > mergeAccounts returns an empty array for empty input | passed |
| mergeAccounts > merges the example accounts: Ayşe gets a@x.com and ak@z.com, Bob keeps b@y.com | passed |
| mergeAccounts > output order follows the input position of each person first account | passed |
| mergeAccounts > the name of a merged person is the name of its earliest account in the input | passed |
| mergeAccounts > two accounts with empty e-mail lists and the same name are not merged | passed |
| nameConflicts > a conflicting person formed through a chain is listed with all distinct names sorted | passed |
| nameConflicts > a name repeated among accounts appears once in the conflict group | passed |
| nameConflicts > a person whose accounts all use one name is not listed | passed |
| nameConflicts > accounts with empty e-mail lists and different names are not listed as conflicts | passed |
| nameConflicts > distinct names of one person are sorted in plain code-unit order | passed |
| nameConflicts > groups are listed in the same order as the merged output | passed |
| nameConflicts > nameConflicts returns an empty array for empty input | passed |
| nameConflicts > names are compared exactly so Bob and Bob with a trailing space conflict | passed |
| nameConflicts > names are compared exactly so Bob and bob conflict | passed |
| nameConflicts > the example gives [[Ayse K, Ayşe]] | passed |
