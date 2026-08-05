"""Fuente: documentos de políticas/procedimientos, parseados desde Markdown con front-matter simple."""
import re
from pathlib import Path

import config
from models import ContextItem, SourceType
from tokenizer import count_tokens

_FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n(.*)$", re.DOTALL)


def _parse_frontmatter(raw: str) -> tuple[dict, str]:
    match = _FRONTMATTER_RE.match(raw)
    if not match:
        return {}, raw
    meta_block, body = match.groups()
    meta = {}
    for line in meta_block.strip().splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()
    return meta, body.strip()


def load_documents() -> list[ContextItem]:
    items = []
    for path in sorted(Path(config.DOCUMENTS_DIR).glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        meta, body = _parse_frontmatter(raw)
        items.append(ContextItem(
            id=f"doc_{path.stem}",
            source_type=SourceType.DOCUMENT,
            text=body,
            tokens=count_tokens(body),
            topic=meta.get("topic"),
            reliability=float(meta.get("reliability", 0.8)),
            metadata={"fecha": meta.get("fecha", ""), "archivo": path.name},
        ))
    return items
