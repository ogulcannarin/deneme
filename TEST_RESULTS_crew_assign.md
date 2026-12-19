# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `crew_assign_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsfc63fe109b45).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 28 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestAssign > 3 crews of which only one job is reachable, so only 1 pair can be formed, give ErrImpossible | passed |
| TestAssign > Assign does not modify its input table | passed |
| TestAssign > a 1 by 1 table with entry -1 gives ErrImpossible | passed |
| TestAssign > a 100 by 100 pseudo-random table gives a valid full assignment whose total is the sum of its used costs | passed |
| TestAssign > a 100 by 100 table with 0 on the diagonal and 1000 elsewhere gives total 0 with crew i on job i | passed |
| TestAssign > a 2 crews by 3 jobs table forms 2 pairs with every crew assigned and total 3 | passed |
| TestAssign > a 3 crews by 2 jobs table forms 2 pairs, the third crew gets -1 and total is 3 | passed |
| TestAssign > a crew whose entries are all negative makes the 2 by 2 table give ErrImpossible | passed |
| TestAssign > a table with no jobs, rows {} or two empty rows, gives ErrTable | passed |
| TestAssign > a zero cost is an allowed pair: the 1 by 1 table with 0 gives jobs [0] and total 0 | passed |
| TestAssign > an entry of any negative value such as -7 is never used and the total is 5 | passed |
| TestAssign > for 300 small pseudo-random tables the total equals the exhaustive minimum and each job has at most one cre | passed |
| TestAssign > in a 1 by 2 table with only job 1 allowed the crew gets job 1 and total 0 | passed |
| TestAssign > no crews, nil or an empty slice, gives ErrTable | passed |
| TestAssign > rows of different lengths, {1,2} with {3} or {1} with {2,3}, give ErrTable | passed |
| TestAssign > the 3x3 example gives total 5 with crew 0 on job 1, crew 1 on job 0 and crew 2 on job 2 | passed |
| TestAssign > two crews whose only allowed job is the same job give ErrImpossible | passed |
| TestSavings > Savings does not modify the cost table or the plan | passed |
| TestSavings > a job index equal to the number of jobs or below -1 gives ErrTable | passed |
| TestSavings > a job used by two crews gives ErrTable | passed |
| TestSavings > a plan of the wrong length gives ErrTable | passed |
| TestSavings > a plan using a forbidden entry gives ErrTable | passed |
| TestSavings > a plan with -1 for the crew without a job is accepted and its savings are 0 | passed |
| TestSavings > a plan with no pairs for 2 crews and 3 jobs gives ErrTable | passed |
| TestSavings > a plan with one pair for 3 crews and 2 jobs gives ErrTable | passed |
| TestSavings > for small pseudo-random tables every valid plan has savings equal to its cost minus the optimum, the best  | passed |
| TestSavings > the optimal plan 1, 0, 2 for the example has savings 0 | passed |
| TestSavings > the plan 0, 1, 2 of cost 6 on the example has savings 1 | passed |
