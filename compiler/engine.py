"""Orquesta el pipeline completo: fuentes -> scoring -> dedup -> contradicciones
-> presupuesto -> ensamblado. Este es el "harness" de decisión del Context Compiler.
"""
import time

import config
from compiler.assembler import assemble_prompt
from compiler.budget import allocate_budget
from compiler.contradictions import boost_contradiction_scores, detect_contradictions, filter_visible_contradictions
from compiler.dedup import deduplicate
from models import CompiledContext
from scoring.embeddings import EmbeddingScorer
from scoring.keyword import KeywordScorer
from scoring.naive import NaiveScorer
from sources.conversation_history import load_history
from sources.documents import load_documents
from sources.memory import load_memory
from sources.rules import load_rules

STRATEGIES = {
    "naive": NaiveScorer,
    "keyword": KeywordScorer,
    "embeddings": EmbeddingScorer,
}


def load_all_candidates(session_id: str = "session_demo"):
    return load_rules() + load_documents() + load_memory() + load_history(session_id)


def compile_context(
    query: str,
    strategy: str = "embeddings",
    token_budget: int = None,
    session_id: str = "session_demo",
) -> CompiledContext:
    if strategy not in STRATEGIES:
        raise ValueError(f"Estrategia desconocida: {strategy}. Opciones: {list(STRATEGIES)}")

    token_budget = token_budget or config.DEFAULT_TOKEN_BUDGET
    start = time.perf_counter()

    candidates = load_all_candidates(session_id)
    scorer = STRATEGIES[strategy]()
    scorer.score(query, candidates)

    deduped, removed = deduplicate(candidates, config.DEDUP_SIMILARITY_THRESHOLD)
    contradictions = detect_contradictions(deduped)
    boost_contradiction_scores(deduped, contradictions)

    included, decisions, tokens_used = allocate_budget(deduped, token_budget)
    included_ids = {i.id for i in included}
    contradictions = filter_visible_contradictions(contradictions, included_ids)
    prompt_text = assemble_prompt(query, included, contradictions)

    compile_time_ms = (time.perf_counter() - start) * 1000
    return CompiledContext(
        query=query,
        strategy=strategy,
        token_budget=token_budget,
        tokens_used=tokens_used,
        prompt_text=prompt_text,
        included_items=included,
        decisions=decisions,
        contradictions=contradictions,
        deduped_count=len(removed),
        compile_time_ms=compile_time_ms,
    )
