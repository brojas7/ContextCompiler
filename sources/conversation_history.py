"""Fuente: historial de conversación de la sesión actual."""
import json
from pathlib import Path

import config
from models import ContextItem, SourceType
from tokenizer import count_tokens


def load_history(session_id: str = "session_demo") -> list[ContextItem]:
    path = Path(config.CONVERSATIONS_DIR) / f"{session_id}.json"
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    items = []
    for turn in data.get("turns", []):
        text = f"[{turn['rol']}] {turn['texto']}"
        items.append(ContextItem(
            id=turn["id"],
            source_type=SourceType.HISTORY,
            text=text,
            tokens=count_tokens(text),
            topic="historial_conversacion",
            reliability=1.0,
            metadata={"fecha": turn["fecha"], "rol": turn["rol"]},
        ))
    return items
