"""Summary statistics for a text, built on the text_splitter tokenizer."""

from text_splitter import sentences, words


def summary(text: str) -> dict:
    """Return word count, sentence count and rounded average word length."""
    word_list = words(text)
    sentence_list = sentences(text)
    word_count = len(word_list)
    if word_count:
        total_length = sum(len(word) for word in word_list)
        avg_word_length = float(round(total_length / word_count, 2))
    else:
        avg_word_length = 0.0
    return {
        "words": word_count,
        "sentences": len(sentence_list),
        "avg_word_length": avg_word_length,
    }
