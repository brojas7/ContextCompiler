# Context Compiler

Sistema que construye automáticamente el contexto enviado a un LLM a partir
de múltiples fuentes de información (reglas/objetivo organizacional,
documentos, memoria episódica e historial de conversación), decidiendo qué
incluir, qué descartar y cómo organizarlo bajo un presupuesto limitado de
tokens.

El foco del proyecto **no es el modelo de lenguaje** (es un componente
intercambiable, ver `llm/`), sino el **harness de decisión**: la lógica que
selecciona, prioriza, deduplica, detecta contradicciones y arma el contexto
final.

Caso de uso de demostración: un asistente de soporte técnico interno de una
empresa ficticia (NimbusTech), elegido por ser un dominio neutro y fácil de
poblar con datos sintéticos variados (políticas, tickets previos, historial).

---

## Arquitectura general

```
consulta ──┐
           ▼
1. Fuentes → candidatos (ContextItem)   sources/rules.py, documents.py, memory.py, conversation_history.py
           ▼
2. Scoring de relevancia (pluggable)    scoring/naive.py | keyword.py | embeddings.py
           ▼
3. Deduplicación                        compiler/dedup.py
           ▼
4. Detección de contradicciones          compiler/contradictions.py
           ▼
5. Presupuesto de tokens (greedy)       compiler/budget.py
           ▼
6. Ensamblado del prompt final           compiler/assembler.py
           ▼
7. Llamada al LLM (intercambiable)       llm/mock_client.py | gemini_client.py
           ▼
8. Auditoría / trazabilidad              audit_logger.py → audit/*.json
```

Todo el pipeline (pasos 1-6) se orquesta desde `compiler/engine.py::compile_context()`.

## Componentes principales

| Módulo | Responsabilidad |
|---|---|
| `models.py` | `ContextItem`, `SelectionDecision`, `Contradiction`, `CompiledContext` — el "vocabulario" común del pipeline. |
| `sources/` | Convierte datos crudos (Markdown, JSON) en `ContextItem`. Cada fuente es independiente y fácil de agregar/quitar. |
| `scoring/` | Estrategias intercambiables para puntuar relevancia de cada candidato respecto a la consulta. |
| `compiler/dedup.py` | Colapsa candidatos casi-idénticos (similitud de texto ≥ umbral) para no gastar presupuesto en redundancia. |
| `compiler/contradictions.py` | Agrupa documentos por `topic`; si hay más de uno, los marca como potencialmente contradictorios en vez de descartar en silencio o fusionar. |
| `compiler/budget.py` | Asignación greedy por densidad de valor (`score / tokens`), con reglas/objetivo mandatorios que siempre entran primero. |
| `compiler/assembler.py` | Ensambla el prompt final en secciones (reglas, documentos, memoria, historial, contradicciones, consulta). |
| `llm/` | Interfaz `LLMClient` abstracta con dos implementaciones: `GeminiLLMClient` (real) y `MockLLMClient` (determinístico, sin costo, para experimentar). |
| `audit_logger.py` | Registra cada compilación (qué se incluyó/excluyó y por qué) en `audit/*.json` para trazabilidad. |
| `experiments/` | Set fijo de consultas con ground truth + script que compara estrategias × presupuestos. |

## Flujo del sistema

1. El usuario hace una consulta (`main.py --query "..."`).
2. Se cargan **todos** los candidatos de las 4 fuentes (reglas/objetivo son
   siempre mandatorios).
3. Un `Scorer` les asigna un puntaje de relevancia respecto a la consulta.
4. Se eliminan duplicados casi-idénticos.
5. Se agrupan por tema para detectar contradicciones entre documentos.
6. Se reparte el presupuesto de tokens: mandatorios primero, luego el resto
   por densidad de valor (`score/tokens`) hasta agotar el presupuesto.
7. Se ensambla el prompt final en secciones legibles.
8. Se envía al LLM elegido (mock o Gemini) y se registra la auditoría.

## Decisiones de diseño

- **Reglas/objetivo son mandatorios, no rankeados.** Son restricciones del
  sistema, no contenido a competir por relevancia; si no se reservaran
  aparte, una consulta muy específica podría desplazarlas del contexto.
- **Las contradicciones no se resuelven automáticamente.** Se decidió
  señalarlas explícitamente en el prompt (con la fuente de mayor
  confiabilidad indicada) en vez de que el compilador "elija" una versión
  en silencio — esa decisión le corresponde al LLM o al usuario final.
- **LLM completamente desacoplado del harness.** `compile_context()` no
  sabe ni le importa qué LLM se usará después; esto permite correr el
  experimento completo con `MockLLMClient` sin gastar API ni depender de
  red, y comparar estrategias de *selección* de forma aislada de la
  *generación*.
- **Conteo de tokens aproximado** (`tokenizer.py`, ~1.3 tokens/palabra) en
  vez de un tokenizer específico de modelo, para no atar el proyecto a un
  proveedor. Es una aproximación deliberada, no un conteo exacto.
- **Presupuesto único por consulta** (no hay compresión/resumen automático
  de los ítems que no caben): un ítem entra completo o no entra. Simplifica
  el razonamiento sobre qué se descartó y por qué, a costa de perder
  información parcialmente útil de ítems grandes que casi caben.

## Limitaciones conocidas

- La detección de contradicciones es una heurística por coincidencia de
  `topic` entre documentos, no una comparación semántica del contenido: no
  detecta contradicciones entre fuentes con temas distintos etiquetados, ni
  descarta falsos positivos si dos documentos comparten tema sin conflicto
  real.
- La deduplicación usa similitud de texto (`difflib`), no embeddings; puede
  no detectar duplicados semánticos con redacción muy distinta.
- El corpus sintético es pequeño (8 documentos, 5 tickets, 1 sesión de
  historial), suficiente para demostrar el comportamiento del harness pero
  no para conclusiones generalizables sobre calidad de recuperación a
  escala.
- `EmbeddingScorer` cae automáticamente a `KeywordScorer` si
  `sentence-transformers` no está disponible o falla la carga del modelo,
  pero el primer uso tiene un costo de carga del modelo (~9s en las pruebas
  locales) que no se amortiza dentro de una sola ejecución de `main.py`.
- No hay mecanismo de reutilización de contexto entre consultas (cada
  consulta recompila desde cero); quedaría como extensión natural cachear
  el scoring de candidatos que no cambian entre turnos de una misma sesión.

## Instalación y ejecución

### Requisitos

- Python 3.10+
- Una API key de Gemini ([Google AI Studio](https://aistudio.google.com/apikey)) — **opcional**, solo si se va a usar `--llm gemini`. Con `--llm mock` (el valor por defecto) no hace falta.

### 1. Clonar y crear entorno virtual

```bash
git clone <url-del-repo>
cd context_compiler
python -m venv venv
```

Activar el entorno virtual:

```bash
# Windows (PowerShell)
.\venv\Scripts\Activate.ps1

# Windows (cmd)
.\venv\Scripts\activate.bat

# macOS/Linux
source venv/bin/activate
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

La estrategia `embeddings` usa `sentence-transformers`; la primera vez que
se invoca descarga el modelo (~9s de carga, requiere internet). Si el
modelo no está disponible, `EmbeddingScorer` cae automáticamente a
`KeywordScorer` (ver Limitaciones).

### 3. Configurar credenciales (opcional)

Solo necesario para usar `--llm gemini`:

```bash
cp .env.example .env
```

Editar `.env` y completar `GEMINI_API_KEY`. **Nunca subir `.env` a git** —
ya está en `.gitignore`. Si la key llegó a quedar expuesta en algún commit
o mensaje, rotarla en Google AI Studio antes de continuar.

### 4. Una consulta

```bash
python main.py --query "¿Cada cuánto debo cambiar mi contraseña?" --strategy embeddings --budget 400 --llm mock
```

Parámetros: `--strategy {naive,keyword,embeddings}`, `--budget <tokens>`,
`--llm {mock,gemini}`, `--session <id>` (por defecto `session_demo`). Con
`--llm mock` no se hace ninguna llamada de red ni se gasta cuota de API —
es el modo recomendado para explorar el harness. Cada corrida queda
registrada en `audit/<timestamp>_<strategy>.json`.

### 5. Experimento comparativo

```bash
python -m experiments.run_experiment
```

Corre las 7 consultas de prueba (`experiments/test_queries.py`) contra las 3
estrategias en 4 presupuestos de tokens (200/400/800/1600), guarda
`experiments/results/results.csv` y muestra un resumen en consola. No
requiere `GEMINI_API_KEY` (el experimento no llama al LLM, solo mide
selección de contexto).

### Problemas comunes

| Síntoma | Causa probable |
|---|---|
| Error 401/403 al correr con `--llm gemini` | `GEMINI_API_KEY` vacía o inválida en `.env`. |
| `ModuleNotFoundError` | El entorno virtual no está activado, o falta `pip install -r requirements.txt`. |
| La estrategia `embeddings` tarda mucho en la primera consulta | Descarga/carga inicial del modelo de `sentence-transformers` (una sola vez por proceso). |
| `python -m experiments.run_experiment` falla con error de import | Correr el comando desde la raíz de `context_compiler`, no desde dentro de `experiments/`. |

## Experimento: resultados y hallazgos

Métrica principal: **recall** = proporción de ítems "esperados" (ground
truth definido por consulta) que quedaron incluidos en el contexto
compilado. Complementaria: **ruido** = ítems de documento/memoria incluidos
que no eran esperados.

| Estrategia | Presupuesto | Recall prom. | Ruido prom. | Tiempo prom. (ms) |
|---|---|---|---|---|
| naive | 200 | 0.08 | 1.0 | 80 |
| naive | 400 | 0.33 | 4.6 | 79 |
| keyword | 200 | 0.50 | 0.9 | 81 |
| keyword | 400 | 0.83 | 3.6 | 84 |
| embeddings | 200 | 0.17 | 0.9 | 6339* |
| embeddings | 800 | 1.00 | 9.9 | 413 |
| naive | 1600 | 1.00 | 11.9 | 79 |

\* primera llamada incluye la carga del modelo de embeddings; en llamadas
subsecuentes baja a ~270-410 ms.

**Hallazgos:**

1. **La estrategia de selección importa mucho más cuando el presupuesto es
   ajustado.** Con 200 tokens, `naive` (orden de llegada, ignora relevancia)
   logra 8% de recall contra 50% de `keyword`; con 1600 tokens (suficiente
   para incluir casi todo el corpus) las tres estrategias convergen a 100%.
   Esto confirma que decidir *qué* incluir solo es una decisión relevante
   cuando el contexto es el recurso escaso — exactamente la premisa del
   reto.
2. **El ruido crece con el presupuesto en las tres estrategias.** Más
   espacio disponible no solo permite incluir más de lo relevante, también
   cuela más de lo irrelevante si no hay un mecanismo adicional de corte por
   umbral de score (limitación reconocida: hoy solo se corta por presupuesto,
   no por relevancia mínima).
3. **Embeddings no es estrictamente mejor que keyword a igual presupuesto
   bajo**, dado el tamaño y naturaleza corta de los documentos sintéticos
   (200 tokens: 17% vs 50% de recall) — la ganancia de `embeddings` aparece
   más claramente en presupuestos medios (400: 67% vs 83% keyword; ambas
   llegan a 100% en 800). Es un buen recordatorio de que la técnica de
   recuperación "más sofisticada" no siempre gana en documentos cortos y con
   vocabulario muy específico del dominio, donde el solapamiento léxico ya
   es una señal fuerte.
4. **El costo de latencia de embeddings está dominado por la carga del
   modelo**, no por la inferencia en sí — relevante para decidir si vale la
   pena esa estrategia en un sistema de consulta única vs. uno que mantiene
   el proceso vivo entre consultas.
5. **Detectar una contradicción no garantiza que el contexto final la
   muestre completa — hubo que corregir esto explícitamente.** La primera
   versión del detector marcaba conflictos entre documentos calculados
   *antes* del recorte por presupuesto; a 200 tokens, a veces solo uno de
   los dos documentos en conflicto entraba (o ninguno), y el prompt igual
   incluía una nota de "contradicción detectada" señalando contenido que ni
   siquiera estaba en el contexto. La corrección tuvo dos partes: (a) los
   ítems marcados como contradictorios reciben un bono de score para
   competir mejor por presupuesto *juntos*, y (b) la sección de
   contradicciones del prompt solo reporta conflictos con al menos un lado
   realmente incluido, anotando si quedó incompleto. Con la corrección, en
   `naive` a 400 tokens el recall de la consulta de contradicción subió de
   0% a 100% (ambos documentos entran) y a 200 tokens el sistema ahora
   reporta honestamente 0 contradicciones visibles en vez de una referencia
   colgante. Es el hallazgo más importante del experimento: valida que la
   trazabilidad de decisiones (auditoría) no solo sirve para explicar el
   sistema, sirve para *encontrarle bugs de diseño* al propio harness.
