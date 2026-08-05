"""Fuente: reglas, objetivo y restricciones organizacionales. Siempre mandatorias."""
import config
from models import ContextItem, SourceType
from tokenizer import count_tokens


def load_rules() -> list[ContextItem]:
    items = [
        ContextItem(
            id="rule_rol_objetivo",
            source_type=SourceType.OBJECTIVE,
            text=f"Rol: {config.ROL_ASISTENTE} de {config.ORGANIZACION}. Objetivo: {config.OBJETIVO}",
            tokens=count_tokens(config.OBJETIVO),
            topic="objetivo",
            reliability=1.0,
            mandatory=True,
        )
    ]
    for i, restriccion in enumerate(config.RESTRICCIONES):
        items.append(ContextItem(
            id=f"rule_restriccion_{i}",
            source_type=SourceType.RULE,
            text=restriccion,
            tokens=count_tokens(restriccion),
            topic="restriccion",
            reliability=1.0,
            mandatory=True,
        ))
    return items
