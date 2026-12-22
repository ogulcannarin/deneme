from typing import Dict, List, Sequence, Tuple


def group_anagrams(words: Sequence[str]) -> List[List[str]]:
    """Group words whose lowercased character multisets are identical.

    Groups appear in the order of their first word; words inside a group keep
    input order and their original spelling.
    """
    groups: Dict[Tuple[str, ...], List[str]] = {}
    for word in words:
        key = tuple(sorted(word.lower()))
        if key in groups:
            groups[key].append(word)
        else:
            groups[key] = [word]
    return list(groups.values())
