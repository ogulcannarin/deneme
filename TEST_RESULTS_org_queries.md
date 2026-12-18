# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `org_queries_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts605fe6fc5c56).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 38 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestQueries > ChainOfCommand lists the ID first, then each manager up to and including the root | passed |
| TestQueries > ChainOfCommand of an unknown ID returns ErrUnknown | passed |
| TestQueries > ChainOfCommand of the root is the root alone | passed |
| TestQueries > CommonManager of an employee and their own manager is the manager; of an employee and themselves is the em | passed |
| TestQueries > CommonManager of employees in different branches is the root | passed |
| TestQueries > CommonManager of two siblings is their manager | passed |
| TestQueries > CommonManager with an unknown ID returns ErrUnknown | passed |
| TestQueries > Headcount and Payroll with an unknown ID return ErrUnknown | passed |
| TestQueries > Headcount counts the subtree including the person | passed |
| TestQueries > Levels groups IDs by depth in breadth-first order, the root alone at depth 0 | passed |
| TestQueries > Levels of a lone root is one level with the root | passed |
| TestQueries > Payroll sums Salary over the subtree including the person | passed |
| TestQueries > Render follows the reports after a Remove | passed |
| TestQueries > Render gives one line per person in depth-first order, two spaces per depth, no trailing newline | passed |
| TestQueries > Render of a lone root is its single line | passed |
| TestTree > Add attaches a new employee under an existing manager: Get finds it and Manager returns the manager | passed |
| TestTree > Add with an existing ID and an unknown manager returns ErrDuplicate: the duplicate check comes first | passed |
| TestTree > After Remove the employee is not found by Get, Manager or Reports | passed |
| TestTree > Get of a known ID returns the stored employee with all fields | passed |
| TestTree > Get of an unknown ID returns the zero Employee and false | passed |
| TestTree > Manager of an unknown ID returns the empty string and false | passed |
| TestTree > Manager of the root returns the empty string and false | passed |
| TestTree > Move appends the moved employee after the new manager's existing reports | passed |
| TestTree > Move changes an employee's manager to another existing employee | passed |
| TestTree > NewOrg holds only the root: Get returns it and true, and it has no reports | passed |
| TestTree > Org.Add with an ID that already exists returns ErrDuplicate, also for the root's ID | passed |
| TestTree > Org.Add with an unknown manager ID returns ErrUnknown | passed |
| TestTree > Org.Move of an employee under themselves returns ErrCycle | passed |
| TestTree > Org.Move of an unknown employee returns ErrUnknown | passed |
| TestTree > Org.Move of the root returns ErrRoot | passed |
| TestTree > Org.Move to an unknown new manager returns ErrUnknown | passed |
| TestTree > Org.Move under a person in the employee's own subtree returns ErrCycle and changes nothing | passed |
| TestTree > Org.Remove of an unknown employee returns ErrUnknown | passed |
| TestTree > Org.Remove of the root returns ErrRoot | passed |
| TestTree > Remove moves direct reports, in order, to the manager after its existing reports | passed |
| TestTree > Remove of an employee without reports only detaches them from their manager | passed |
| TestTree > Reports lists direct reports in attachment order | passed |
| TestTree > Reports of an unknown ID is nil | passed |
