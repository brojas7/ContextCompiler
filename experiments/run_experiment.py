"""Experimento: compara estrategias de construcción de contexto (naive,
keyword, embeddings) bajo distintos presupuestos de tokens, sobre un set fijo
de consultas con ground truth conocido.

Mide, sin depender de un juez LLM:
  - recall: proporción de ítems "esperados" que quedaron incluidos.
  - ruido: ítems de documento/memoria incluidos que NO eran esperados.
  - tokens_used, tiempo de compilación, duplicados removidos, contradicciones.

Uso:
  python -m experiments.run_experiment
  python -m experiments.run_experiment --llm gemini   (además, valida con LLM real)
"""
import argparse
import csv
import statistics
from pathlib import Path

import config
from compiler.engine import compile_context
from experiments.test_queries import TEST_QUERIES
from models import SourceType

STRATEGIES = ["naive", "keyword", "embeddings"]
BUDGETS = [200, 400, 800, 1600]

RESULTS_CSV = Path(config.RESULTS_DIR) / "results.csv"


def _recall(included_ids: set, expected_ids: list) -> float | None:
    if not expected_ids:
        return None
    hit = len(included_ids & set(expected_ids))
    return hit / len(expected_ids)


def _noise(included_items, expected_ids: set) -> int:
    return sum(
        1 for i in included_items
        if i.source_type in (SourceType.DOCUMENT, SourceType.MEMORY) and i.id not in expected_ids
    )


def run(llm_name: str | None = None):
    llm = None
    if llm_name:
        from main import get_llm_client
        llm = get_llm_client(llm_name)

    rows = []
    for strategy in STRATEGIES:
        for budget in BUDGETS:
            for case in TEST_QUERIES:
                ctx = compile_context(case["query"], strategy=strategy, token_budget=budget)
                included_ids = {i.id for i in ctx.included_items}
                expected = set(case["expected_ids"])

                row = {
                    "strategy": strategy,
                    "budget": budget,
                    "categoria": case["categoria"],
                    "query": case["query"],
                    "recall": _recall(included_ids, case["expected_ids"]),
                    "noise": _noise(ctx.included_items, expected),
                    "tokens_used": ctx.tokens_used,
                    "compile_time_ms": round(ctx.compile_time_ms, 2),
                    "deduped_count": ctx.deduped_count,
                    "n_contradictions": len(ctx.contradictions),
                }
                if llm is not None:
                    row["llm_response_chars"] = len(llm.generate(ctx.prompt_text))
                rows.append(row)

    _write_csv(rows)
    _print_summary(rows)
    return rows


def _write_csv(rows: list[dict]):
    if not rows:
        return
    fieldnames = list(rows[0].keys())
    with open(RESULTS_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Resultados guardados en {RESULTS_CSV}")


def _print_summary(rows: list[dict]):
    from rich.console import Console
    from rich.table import Table

    console = Console()
    table = Table(title="Resumen por estrategia x presupuesto (promedios)")
    table.add_column("Estrategia")
    table.add_column("Presupuesto")
    table.add_column("Recall prom.")
    table.add_column("Ruido prom.")
    table.add_column("Tokens usados prom.")
    table.add_column("Tiempo (ms) prom.")

    for strategy in STRATEGIES:
        for budget in BUDGETS:
            subset = [r for r in rows if r["strategy"] == strategy and r["budget"] == budget]
            recalls = [r["recall"] for r in subset if r["recall"] is not None]
            table.add_row(
                strategy,
                str(budget),
                f"{statistics.mean(recalls):.2f}" if recalls else "N/A",
                f"{statistics.mean(r['noise'] for r in subset):.1f}",
                f"{statistics.mean(r['tokens_used'] for r in subset):.0f}",
                f"{statistics.mean(r['compile_time_ms'] for r in subset):.1f}",
            )
    console.print(table)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--llm", default=None, choices=[None, "mock", "gemini"])
    args = parser.parse_args()
    run(llm_name=args.llm)
