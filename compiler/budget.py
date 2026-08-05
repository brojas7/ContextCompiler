"""Asignación del presupuesto de tokens: las reglas/objetivo son mandatorias y
entran siempre primero (son restricciones, no contenido a rankear); lo
opcional se llena en orden de densidad de valor (score/token) hasta agotar
el presupuesto restante.
"""
from models import ContextItem, SelectionDecision


def allocate_budget(
    items: list[ContextItem], token_budget: int,
) -> tuple[list[ContextItem], list[SelectionDecision], int]:
    mandatory = [i for i in items if i.mandatory]
    optional = sorted(
        (i for i in items if not i.mandatory),
        key=lambda i: i.score / max(1, i.tokens),
        reverse=True,
    )

    included: list[ContextItem] = []
    decisions: list[SelectionDecision] = []
    tokens_used = 0

    for item in mandatory:
        included.append(item)
        tokens_used += item.tokens
        decisions.append(SelectionDecision(
            item_id=item.id, source_type=item.source_type, included=True,
            reason="mandatorio (regla/objetivo)", score=item.score,
        ))

    remaining = max(0, token_budget - tokens_used)

    for item in optional:
        density = item.score / max(1, item.tokens)
        if item.tokens <= remaining:
            included.append(item)
            tokens_used += item.tokens
            remaining -= item.tokens
            decisions.append(SelectionDecision(
                item_id=item.id, source_type=item.source_type, included=True,
                reason=f"incluido (densidad score/token={density:.3f})", score=item.score,
            ))
        else:
            decisions.append(SelectionDecision(
                item_id=item.id, source_type=item.source_type, included=False,
                reason="excluido: no cabe en el presupuesto de tokens restante", score=item.score,
            ))

    return included, decisions, tokens_used
