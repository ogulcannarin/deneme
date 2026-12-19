# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `category_tree.test.ts`, the acceptance suite the task owner approved before any code was written (tsedb8853a5b6e).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 32 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| category tree > a name of only spaces is accepted | passed |
| category tree > add returns a numeric id and children lists it | passed |
| category tree > add with an empty name raises RangeError | passed |
| category tree > add with an unknown parent raises UnknownCategory | passed |
| category tree > an id from another shop is unknown here | passed |
| category tree > children of an unknown parent raises UnknownCategory | passed |
| category tree > children sorts names by JavaScript < order | passed |
| category tree > children(null) returns only top-level categories | passed |
| category tree > close resolves and the tree is closed | passed |
| category tree > init can be called twice without error | passed |
| category tree > move carries the descendants along | passed |
| category tree > move with an unknown id or unknown target raises UnknownCategory | passed |
| category tree > moving a category under its descendant raises CycleError and leaves the tree unchanged | passed |
| category tree > moving a category under itself raises CycleError and leaves the tree unchanged | passed |
| category tree > moving into a parent that already has the name raises DuplicateName and leaves the tree unchanged | passed |
| category tree > moving to the current parent raises DuplicateName | passed |
| category tree > name comparison is case-sensitive: Shoes and shoes are different | passed |
| category tree > path lists names from the top-level ancestor down to the category | passed |
| category tree > path of an unknown id raises UnknownCategory | passed |
| category tree > remove cascade deletes the category and its descendants and returns their count | passed |
| category tree > remove lift deletes only the category and attaches its children to its parent and returns 1 | passed |
| category tree > remove lift does not count the removed category own name as a clash: a child with that name moves under  | passed |
| category tree > remove lift with a name clash raises DuplicateName and changes nothing | passed |
| category tree > remove of an unknown id raises UnknownCategory for both modes | passed |
| category tree > same name under different parents is allowed | passed |
| category tree > same name under the same top-level parent raises DuplicateName | passed |
| category tree > subtree lists the category with depth 0 then descendants depth-first with siblings sorted by name | passed |
| category tree > subtree of an unknown id raises UnknownCategory | passed |
| category tree > the three error classes are distinguishable | passed |
| category tree > two concurrent adds of the same name under one parent: exactly one succeeds and the other raises Duplica | passed |
| category tree > two concurrent moves that would create a cycle: exactly one succeeds and the other raises CycleError | passed |
| category tree > two shops in one database keep separate trees | passed |
