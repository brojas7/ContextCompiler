"""Contrato para clientes de LLM intercambiables. El pipeline de decisión de
contexto no depende de cuál se use: es exactamente el punto del reto."""
from abc import ABC, abstractmethod


class LLMClient(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> str:
        raise NotImplementedError
