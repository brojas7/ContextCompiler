"""Scoring léxico: TF-IDF ligero calculado sobre los propios candidatos, sin dependencias pesadas."""
import math
import re
from collections import Counter

from models import ContextItem
from scoring.base import Scorer

_TOKEN_RE = re.compile(r"[a-záéíóúñü0-9]+", re.IGNORECASE)
_STOPWORDS = {
    "de", "la", "el", "en", "y", "a", "que", "los", "las", "un", "una", "es",
    "por", "con", "para", "se", "su", "al", "del", "lo", "como", "no", "si",
}


def _tokenize(text: str) -> list[str]:
    return [t for t in _TOKEN_RE.findall(text.lower()) if t not in _STOPWORDS]


class KeywordScorer(Scorer):
    name = "keyword"

    def score(self, query: str, items: list[ContextItem]) -> list[ContextItem]:
        query_terms = set(_tokenize(query))
        if not query_terms:
            for item in items:
                item.score = 1.0 if not item.mandatory else 2.0
            return items

        doc_freq = Counter()
        item_terms = {}
        for item in items:
            terms = set(_tokenize(item.text))
            item_terms[item.id] = terms
            for t in terms:
                doc_freq[t] += 1

        n_docs = max(1, len(items))
        for item in items:
            terms = item_terms[item.id]
            overlap = query_terms & terms
            score = sum(
                math.log(1 + n_docs / (1 + doc_freq[t])) for t in overlap
            )
            item.score = (score + (1.0 if item.mandatory else 0.0))
        return items
