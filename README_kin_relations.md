# kin_relations

Standard-library Python module for modelling a family tree.

## Usage

```python
from kin_relations import KinError, KinTree

tree = KinTree()
tree.add('Dede')
tree.add('Ali')
tree.link('Ali', 'Dede')
tree.ancestors('Ali')   # {'Dede': 1}
```

## API

- `KinTree.add(name)` registers a person. Empty or already registered names raise `KinError`.
- `KinTree.link(child, parent)` records a parent of a child. Unknown people, duplicate links, a third parent, and links that would create a cycle raise `KinError` and leave the tree unchanged.
- `KinTree.ancestors(name)` returns a dict mapping each ancestor to its shortest generation distance (parent = 1).
- `KinTree.siblings(name)` returns the alphabetically sorted people who share at least one parent with `name`.
- `KinTree.degree(a, b)` returns `(steps_a, steps_b)` to the nearest common ancestor, or `None`.
- `KinTree.relation(a, b)` returns one of `same`, `ancestor`, `descendant`, `sibling`, `aunt_uncle`, `niece_nephew`, `cousin`, or `unrelated`.

`KinError` subclasses `ValueError`.

Names are compared exactly and case-sensitively. Only the empty string is rejected as an empty name.
