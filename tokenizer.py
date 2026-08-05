"""Conteo aproximado de tokens sin depender de un tokenizer específico de modelo."""
import math

# Aproximación empírica para texto mixto ES/EN: ~1.3 tokens por palabra.
_TOKENS_PER_WORD = 1.3


def count_tokens(text: str) -> int:
    if not text:
        return 0
    n_words = len(text.split())
    return max(1, math.ceil(n_words * _TOKENS_PER_WORD))
