"""Scoring semántico: similitud coseno entre embedding de la consulta y de cada candidato."""
import numpy as np

from models import ContextItem
from scoring.base import Scorer
from scoring.keyword import KeywordScorer

_model = None


def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        import config
        _model = SentenceTransformer(config.EMBEDDING_MODEL_NAME)
    return _model


class EmbeddingScorer(Scorer):
    name = "embeddings"

    def __init__(self):
        self._fallback = KeywordScorer()
        self._available = True

    def score(self, query: str, items: list[ContextItem]) -> list[ContextItem]:
        if not items:
            return items
        try:
            model = _get_model()
        except Exception:
            self._available = False
            return self._fallback.score(query, items)

        texts = [item.text for item in items]
        query_vec = model.encode([query], normalize_embeddings=True)[0]
        item_vecs = model.encode(texts, normalize_embeddings=True)
        sims = item_vecs @ query_vec
        for item, sim in zip(items, sims):
            item.score = float(sim) + (0.3 if item.mandatory else 0.0)
        return items
