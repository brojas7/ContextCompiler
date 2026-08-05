"""Estrategia base para comparación: ignora relevancia, mantiene orden de llegada.
Sirve como control experimental frente a las estrategias que sí rankean.
"""
from models import ContextItem
from scoring.base import Scorer


class NaiveScorer(Scorer):
    name = "naive"

    def score(self, query: str, items: list[ContextItem]) -> list[ContextItem]:
        for item in items:
            item.score = 1.0 if not item.mandatory else 2.0
        return items
