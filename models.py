"""Estructuras de datos compartidas por todo el pipeline."""
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class SourceType(str, Enum):
    RULE = "rule"
    OBJECTIVE = "objective"
    DOCUMENT = "document"
    MEMORY = "memory"
    HISTORY = "history"


@dataclass
class ContextItem:
    id: str
    source_type: SourceType
    text: str
    tokens: int
    topic: Optional[str] = None
    reliability: float = 1.0
    mandatory: bool = False
    metadata: dict = field(default_factory=dict)
    score: float = 0.0


@dataclass
class SelectionDecision:
    item_id: str
    source_type: SourceType
    included: bool
    reason: str
    score: float


@dataclass
class Contradiction:
    topic: str
    item_ids: list
    note: str


@dataclass
class CompiledContext:
    query: str
    strategy: str
    token_budget: int
    tokens_used: int
    prompt_text: str
    included_items: list          # list[ContextItem]
    decisions: list                # list[SelectionDecision], incluye excluidos
    contradictions: list           # list[Contradiction]
    deduped_count: int
    compile_time_ms: float
