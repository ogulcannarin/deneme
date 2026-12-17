"""Text statistics built on the phrase_tokens tokenizers."""

from phrase_tokens import sentences, words


def summary(text: str) -> dict:
    word_list = words(text)
    sentence_list = sentences(text)
    if word_list:
        total_length = sum(len(word) for word in word_list)
        avg_word_length = float(round(total_length / len(word_list), 2))
    else:
        avg_word_length = 0.0
    return {
        "words": len(word_list),
        "sentences": len(sentence_list),
        "avg_word_length": avg_word_length,
    }
