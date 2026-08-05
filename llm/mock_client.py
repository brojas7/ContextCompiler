"""Cliente simulado: no llama a ninguna API. Permite correr el experimento
completo (selección de contexto, no la calidad de generación) sin costo ni
dependencia de red, y de forma determinística/reproducible.
"""
from llm.base import LLMClient


class MockLLMClient(LLMClient):
    def generate(self, prompt: str) -> str:
        n_chars = len(prompt)
        secciones = [line[3:] for line in prompt.splitlines() if line.startswith("## ")]
        return (
            f"[MOCK] Respuesta simulada generada a partir de un contexto de "
            f"{n_chars} caracteres con secciones: {', '.join(secciones)}."
        )
