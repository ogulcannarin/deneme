"""Standard-library tokenizers for words and sentences."""

PUNCTUATION = '.,!?;:"\'()'
SENTENCE_TERMINATORS = ".!?"


def words(text: str) -> list[str]:
    result: list[str] = []
    for part in text.split():
        token = part.strip(PUNCTUATION)
        if token:
            result.append(token)
    return result


def sentences(text: str) -> list[str]:
    pieces: list[str] = []
    buffer: list[str] = []
    for char in text:
        buffer.append(char)
        if char in SENTENCE_TERMINATORS:
            pieces.append("".join(buffer))
            buffer = []
    pieces.append("".join(buffer))
    result: list[str] = []
    for piece in pieces:
        stripped = piece.strip()
        if stripped:
            result.append(stripped)
    return result
