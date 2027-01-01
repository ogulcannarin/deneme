def top_words(text: str, n: int) -> list[tuple[str, int]]:
    if n < 1:
        raise ValueError("n must be at least 1")

    counts: dict[str, int] = {}
    buffer: list[str] = []

    for ch in text:
        if ch.isalpha():
            buffer.append(ch)
        elif buffer:
            word = "".join(buffer).lower()
            counts[word] = counts.get(word, 0) + 1
            buffer = []

    if buffer:
        word = "".join(buffer).lower()
        counts[word] = counts.get(word, 0) + 1

    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return ordered[:n]
