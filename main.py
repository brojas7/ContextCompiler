"""CLI de una sola consulta: compila el contexto y lo envía al LLM elegido."""
import argparse

from rich.console import Console
from rich.panel import Panel

import audit_logger
from compiler.engine import compile_context


def get_llm_client(name: str):
    if name == "mock":
        from llm.mock_client import MockLLMClient
        return MockLLMClient()
    if name == "gemini":
        from llm.gemini_client import GeminiLLMClient
        return GeminiLLMClient()
    raise ValueError(f"LLM desconocido: {name}")


def main():
    parser = argparse.ArgumentParser(description="Context Compiler")
    parser.add_argument("--query", required=True)
    parser.add_argument("--strategy", default="embeddings", choices=["naive", "keyword", "embeddings"])
    parser.add_argument("--budget", type=int, default=None)
    parser.add_argument("--session", default="session_demo")
    parser.add_argument("--llm", default="mock", choices=["mock", "gemini"])
    args = parser.parse_args()

    console = Console()
    ctx = compile_context(
        args.query, strategy=args.strategy, token_budget=args.budget, session_id=args.session,
    )

    console.rule(f"[bold blue]Contexto compilado — estrategia '{ctx.strategy}'")
    console.print(
        f"Tokens usados: {ctx.tokens_used}/{ctx.token_budget} | "
        f"items incluidos: {len(ctx.included_items)} | "
        f"duplicados removidos: {ctx.deduped_count} | "
        f"tiempo: {ctx.compile_time_ms:.1f} ms"
    )
    if ctx.contradictions:
        console.print(f"[yellow]Contradicciones detectadas: {len(ctx.contradictions)}")
    excluidos = [d for d in ctx.decisions if not d.included]
    if excluidos:
        console.print(f"[dim]Excluidos por presupuesto: {len(excluidos)}")

    console.print(Panel(ctx.prompt_text, title="Prompt final enviado al LLM"))

    llm = get_llm_client(args.llm)
    response = llm.generate(ctx.prompt_text)
    console.print(Panel(response, title=f"Respuesta ({args.llm})", style="green"))

    path = audit_logger.log_compiled_context(ctx, llm_response=response)
    console.print(f"[dim]Auditoría guardada en {path}")


if __name__ == "__main__":
    main()
