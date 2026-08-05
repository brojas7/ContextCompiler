"""Contrato común para estrategias de scoring de relevancia."""
from abc import ABC, abstractmethod

from models import ContextItem


class Scorer(ABC):
    name: str

    @abstractmethod
    def score(self, query: str, items: list[ContextItem]) -> list[ContextItem]:
        """Devuelve los mismos items con `.score` asignado (mutación in-place + return)."""
        raise NotImplementedError
