"""Detección de contradicciones entre documentos.

Heurística deliberadamente simple (ver limitaciones en README): documentos del
mismo `topic` se asumen como afirmaciones sobre el mismo asunto: si hay más de
uno, se marcan como potencialmente contradictorios en vez de fusionarse o
descartarse en silencio. No se comparan fuentes de memoria/historial porque
son relatos de casos puntuales, no declaraciones normativas.
"""
from collections import defaultdict

from models import Contradiction, ContextItem, SourceType


def detect_contradictions(items: list[ContextItem]) -> list[Contradiction]:
    groups: dict[str, list[ContextItem]] = defaultdict(list)
    for item in items:
        if item.source_type == SourceType.DOCUMENT and item.topic:
            groups[item.topic].append(item)

    contradictions = []
    for topic, group in groups.items():
        if len(group) <= 1:
            continue
        most_reliable = max(group, key=lambda i: i.reliability)
        note = (
            f"{len(group)} documentos sobre '{topic}' con posible información "
            f"divergente. Mayor confiabilidad: {most_reliable.id} "
            f"(reliability={most_reliable.reliability})."
        )
        contradictions.append(Contradiction(
            topic=topic, item_ids=[i.id for i in group], note=note,
        ))
    return contradictions


def boost_contradiction_scores(items: list[ContextItem], contradictions: list[Contradiction], boost: float = 1.0) -> None:
    """Favorece que los documentos en conflicto compitan juntos por presupuesto:
    mostrar solo un lado de una contradicción es peor que no mostrarla."""
    flagged_ids = {item_id for c in contradictions for item_id in c.item_ids}
    by_id = {i.id: i for i in items}
    for item_id in flagged_ids:
        if item_id in by_id:
            by_id[item_id].score += boost


def filter_visible_contradictions(contradictions: list[Contradiction], included_ids: set) -> list[Contradiction]:
    """Solo reporta contradicciones cuyos documentos realmente quedaron en el
    contexto final; anota si el presupuesto dejó fuera a uno de los lados."""
    visible = []
    for c in contradictions:
        present = [item_id for item_id in c.item_ids if item_id in included_ids]
        if not present:
            continue
        note = c.note
        if len(present) < len(c.item_ids):
            note += (
                f" Nota: solo {len(present)}/{len(c.item_ids)} de los documentos "
                f"en conflicto entraron en el presupuesto de tokens."
            )
        visible.append(Contradiction(topic=c.topic, item_ids=present, note=note))
    return visible
