'''Turkish syllabification and line-end hyphenation helpers.'''

from typing import List, Tuple

_VOWELS = frozenset('aeıioöuüAEIİOÖUÜ')


def _validate(word: str) -> None:
    if not isinstance(word, str):
        raise TypeError('word must be a string')
    if word == '':
        raise ValueError('word must not be empty')
    if not all(ch.isalpha() for ch in word):
        raise ValueError('word must contain only letters')
    if not any(ch in _VOWELS for ch in word):
        raise ValueError('word must contain at least one vowel')


def _split_points(word: str) -> List[int]:
    '''Return ascending indices where a new syllable starts (excluding 0 and len).'''
    vowels = [i for i, ch in enumerate(word) if ch in _VOWELS]
    points: List[int] = []
    for prev, nxt in zip(vowels, vowels[1:]):
        run = nxt - prev - 1
        if run == 0:
            points.append(nxt)
        elif run == 1:
            points.append(prev + 1)
        elif run == 2:
            points.append(prev + 2)
        else:
            points.append(nxt - 1)
    return points


def syllabify(word: str) -> List[str]:
    '''Split a Turkish word into syllables, preserving letter case.'''
    _validate(word)
    bounds = [0] + _split_points(word) + [len(word)]
    return [word[start:end] for start, end in zip(bounds, bounds[1:])]


def hyphenate(word: str, width: int) -> Tuple[str, str]:
    '''Split word at a syllable boundary so that the first part plus a hyphen fits width.

    Returns (word, '') when the word already fits. Returns ('', word) when no
    boundary lets the first part fit.
    '''
    _validate(word)
    if len(word) <= width:
        return (word, '')
    best = None
    for point in _split_points(word):
        if point + 1 <= width:
            best = point
    if best is None:
        return ('', word)
    return (word[:best] + '-', word[best:])
