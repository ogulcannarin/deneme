"""Word and sentence tokenisation helpers using only the standard library."""

WORD_PUNCTUATION = ".,!?;:\"'()"
SENTENCE_TERMINATORS = ".!?"


def words(text: str) -> list[str]:
    """Split text on any whitespace and strip edge punctuation from each part.

    Parts that are empty after stripping are dropped; original order is kept.
    """
    result: list[str] = []
    for part in text.split():
        token = part.strip(WORD_PUNCTUATION)
        if token:
            result.append(token)
    return result


def sentences(text: str) -> list[str]:
    """Split text after each run of '.', '!' or '?', keeping the terminator.

    Each sentence is stripped of surrounding whitespace and empty sentences
    are dropped.
    """
    result: list[str] = []
    buffer: list[str] = []
    index = 0
    length = len(text)
    while index < length:
        char = text[index]
        buffer.append(char)
        index += 1
        if char in SENTENCE_TERMINATORS:
            while index < length and text[index] in SENTENCE_TERMINATORS:
                buffer.append(text[index])
                index += 1
            _flush(buffer, result)
            buffer = []
    _flush(buffer, result)
    return result


def _flush(buffer: list[str], result: list[str]) -> None:
    """Append the stripped buffer contents to result when non-empty."""
    sentence = "".join(buffer).strip()
    if sentence:
        result.append(sentence)
