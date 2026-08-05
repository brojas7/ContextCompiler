"""Elimina candidatos casi-idénticos para no gastar presupuesto en contenido redundante."""
from difflib import SequenceMatcher

from models import ContextItem


def _similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def deduplicate(items: list[ContextItem], threshold: float) -> tuple[list[ContextItem], list[ContextItem]]:
    kept: list[ContextItem] = []
    removed: list[ContextItem] = []

    for item in items:
        duplicate_idx = None
        for idx, k in enumerate(kept):
            if _similarity(item.text, k.text) >= threshold:
                duplicate_idx = idx
                break
        if duplicate_idx is None:
            kept.append(item)
        elif item.score > kept[duplicate_idx].score:
            removed.append(kept[duplicate_idx])
            kept[duplicate_idx] = item
        else:
            removed.append(item)

    return kept, removed
