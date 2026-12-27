# Document Search Engine

An in-memory, standard-library-only document search engine written in Python.

## Features

- Turkish-aware, case-insensitive matching: `I` folds to `ı` and `İ` folds to `i` before lowercasing.
- Whole-word tokenization: `kitap` does not match `kitaplar`.
- Multi-word plain queries use AND: every word must occur in the document, in any order.
- Quoted phrases match only when the words occur adjacently and in the stated order.
- Mixed queries such as `"hafta sonu" tatil` are supported.
- Relevance ordering uses TF-IDF, with ties broken by document id.
- Documents can be added with `add(doc_id, text)` and removed with `remove(doc_id)`.

## Usage

```python
from document_search import SearchEngine

engine = SearchEngine()
engine.add('d1', 'İstanbul kışı çok soğuk')
engine.add('d2', 'Hafta sonu tatil planı')

engine.search('istanbul')          # ['d1']
engine.search('"hafta sonu" tatil') # ['d2']
engine.remove('d2')
```

## Notes

- `add` with an existing id replaces that document.
- `remove` returns `True` when a document was removed and `False` when the id is unknown.
- Non-string ids, texts, or queries raise `TypeError`.
- An unclosed quote treats the remainder of the query as a phrase.
- Empty queries, or queries with no tokens, return an empty list.
