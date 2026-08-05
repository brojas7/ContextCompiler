"""Ensamblado del texto final que se envía al LLM, organizado en secciones."""
from models import Contradiction, ContextItem, SourceType


def _section(title: str, items: list[ContextItem]) -> str:
    if not items:
        return ""
    lines = "\n".join(f"- {i.text}" for i in items)
    return f"## {title}\n{lines}\n"


def assemble_prompt(
    query: str, included_items: list[ContextItem], contradictions: list[Contradiction],
) -> str:
    rules = [i for i in included_items if i.source_type in (SourceType.RULE, SourceType.OBJECTIVE)]
    docs = [i for i in included_items if i.source_type == SourceType.DOCUMENT]
    memory = [i for i in included_items if i.source_type == SourceType.MEMORY]
    history = [i for i in included_items if i.source_type == SourceType.HISTORY]

    parts = ["# Contexto compilado\n"]
    parts.append(_section("Rol, objetivo y restricciones", rules))
    parts.append(_section("Documentos relevantes", docs))
    parts.append(_section("Memoria (casos previos)", memory))
    parts.append(_section("Historial de conversación", history))

    if contradictions:
        contra_lines = "\n".join(f"- Tema '{c.topic}': {c.note}" for c in contradictions)
        parts.append(f"## Contradicciones detectadas en las fuentes\n{contra_lines}\n")

    parts.append(f"## Consulta del usuario\n{query}\n")
    return "\n".join(p for p in parts if p)
