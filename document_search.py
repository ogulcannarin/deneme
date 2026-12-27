"""Turkish-aware in-memory document search engine with a positional inverted index."""
import math
from typing import Dict, List, Set, Tuple

QUOTE = chr(34)
_TURKISH_FOLD = str.maketrans({'İ': 'i', 'I': 'ı'})


def normalize(text: str) -> str:
    return text.translate(_TURKISH_FOLD).lower()


def tokenize(text: str) -> List[str]:
    tokens: List[str] = []
    current: List[str] = []
    for ch in normalize(text):
        if ch.isalnum():
            current.append(ch)
        elif current:
            tokens.append(''.join(current))
            current = []
    if current:
        tokens.append(''.join(current))
    return tokens


def parse_query(query: str) -> List[List[str]]:
    clauses: List[List[str]] = []
    parts = query.split(QUOTE)
    for index, part in enumerate(parts):
        in_phrase = index % 2 == 1
        terms = tokenize(part)
        if not terms:
            continue
        if in_phrase:
            clauses.append(terms)
        else:
            clauses.extend([term] for term in terms)
    return clauses


class SearchEngine:
    def __init__(self) -> None:
        self._postings: Dict[str, Dict[str, List[int]]] = {}
        self._doc_terms: Dict[str, List[str]] = {}

    def __len__(self) -> int:
        return len(self._doc_terms)

    def add(self, doc_id: str, text: str) -> None:
        if not isinstance(doc_id, str):
            raise TypeError('doc_id must be a str')
        if not isinstance(text, str):
            raise TypeError('text must be a str')
        if doc_id in self._doc_terms:
            self.remove(doc_id)
        positions: Dict[str, List[int]] = {}
        for pos, term in enumerate(tokenize(text)):
            positions.setdefault(term, []).append(pos)
        for term, term_positions in positions.items():
            self._postings.setdefault(term, {})[doc_id] = term_positions
        self._doc_terms[doc_id] = list(positions)

    def remove(self, doc_id: str) -> bool:
        terms = self._doc_terms.pop(doc_id, None)
        if terms is None:
            return False
        for term in terms:
            docs = self._postings[term]
            del docs[doc_id]
            if not docs:
                del self._postings[term]
        return True

    def search(self, query: str) -> List[str]:
        if not isinstance(query, str):
            raise TypeError('query must be a str')
        clauses = parse_query(query)
        if not clauses:
            return []
        matched: Set[str] = set()
        for position, clause in enumerate(clauses):
            clause_docs = self._match_clause(clause)
            if position == 0:
                matched = clause_docs
            else:
                matched = matched & clause_docs
            if not matched:
                return []
        unique_terms = {term for clause in clauses for term in clause}
        scored = [(self._score(doc_id, unique_terms), doc_id) for doc_id in matched]
        scored.sort(key=lambda item: (-item[0], item[1]))
        return [doc_id for _, doc_id in scored]

    def _match_clause(self, terms: List[str]) -> Set[str]:
        doc_maps: List[Dict[str, List[int]]] = []
        for term in terms:
            docs = self._postings.get(term)
            if not docs:
                return set()
            doc_maps.append(docs)
        if len(terms) == 1:
            return set(doc_maps[0])
        ordered = sorted(doc_maps, key=len)
        common: Set[str] = set(ordered[0])
        for docs in ordered[1:]:
            common = {doc_id for doc_id in common if doc_id in docs}
        return {doc_id for doc_id in common if self._has_phrase(doc_id, terms)}

    def _has_phrase(self, doc_id: str, terms: List[str]) -> bool:
        first_positions = self._postings[terms[0]][doc_id]
        rest: List[Set[int]] = [set(self._postings[term][doc_id]) for term in terms[1:]]
        for start in first_positions:
            if all(start + offset + 1 in positions for offset, positions in enumerate(rest)):
                return True
        return False

    def _score(self, doc_id: str, terms: Set[str]) -> float:
        total_docs = len(self._doc_terms)
        score = 0.0
        for term in terms:
            docs = self._postings[term]
            doc_freq = len(docs)
            idf = math.log((total_docs + 1) / (doc_freq + 1)) + 1.0
            tf = len(docs[doc_id])
            score += tf * idf
        return score
