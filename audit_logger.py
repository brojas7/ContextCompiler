"""Trazabilidad: registra qué se incluyó/descartó de cada contexto compilado
y por qué, para poder auditar decisiones y alimentar el experimento.
"""
import json
import time
from pathlib import Path

import config
from models import CompiledContext


def log_compiled_context(ctx: CompiledContext, llm_response: str | None = None) -> Path:
    record = {
        "timestamp": time.time(),
        "query": ctx.query,
        "strategy": ctx.strategy,
        "token_budget": ctx.token_budget,
        "tokens_used": ctx.tokens_used,
        "compile_time_ms": ctx.compile_time_ms,
        "deduped_count": ctx.deduped_count,
        "included_item_ids": [i.id for i in ctx.included_items],
        "decisions": [
            {
                "item_id": d.item_id,
                "source_type": d.source_type.value,
                "included": d.included,
                "reason": d.reason,
                "score": d.score,
            }
            for d in ctx.decisions
        ],
        "contradictions": [
            {"topic": c.topic, "item_ids": c.item_ids, "note": c.note}
            for c in ctx.contradictions
        ],
        "llm_response": llm_response,
    }
    filename = f"{int(record['timestamp'] * 1000)}_{ctx.strategy}.json"
    path = Path(config.AUDIT_DIR) / filename
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return path
