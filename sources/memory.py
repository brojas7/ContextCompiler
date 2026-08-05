"""Fuente: memoria episódica (tickets de soporte previos)."""
import json
from pathlib import Path

import config
from models import ContextItem, SourceType
from tokenizer import count_tokens


def load_memory() -> list[ContextItem]:
    path = Path(config.MEMORY_DIR) / "tickets.json"
    if not path.exists():
        return []
    tickets = json.loads(path.read_text(encoding="utf-8"))
    items = []
    for t in tickets:
        text = f"[Ticket previo {t['fecha']}] {t['resumen']}"
        items.append(ContextItem(
            id=t["id"],
            source_type=SourceType.MEMORY,
            text=text,
            tokens=count_tokens(text),
            topic=t.get("topic"),
            reliability=float(t.get("reliability", 0.7)),
            metadata={"fecha": t["fecha"], "usuario": t.get("usuario", "")},
        ))
    return items
