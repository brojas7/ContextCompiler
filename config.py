"""Configuración central del Context Compiler."""
import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DOCUMENTS_DIR = os.path.join(DATA_DIR, "documents")
MEMORY_DIR = os.path.join(DATA_DIR, "memory")
CONVERSATIONS_DIR = os.path.join(DATA_DIR, "conversations")
AUDIT_DIR = os.path.join(BASE_DIR, "audit")
RESULTS_DIR = os.path.join(BASE_DIR, "experiments", "results")

for _d in (DOCUMENTS_DIR, MEMORY_DIR, CONVERSATIONS_DIR, AUDIT_DIR, RESULTS_DIR):
    os.makedirs(_d, exist_ok=True)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# ─── Rol / objetivo / restricciones de la organización (fuente "reglas") ────
ROL_ASISTENTE = "Asistente de soporte técnico interno"
ORGANIZACION = "NimbusTech (empresa ficticia)"
OBJETIVO = (
    "Resolver dudas de empleados sobre políticas internas, procedimientos de "
    "TI y equipo, priorizando siempre instrucciones accionables y citando la "
    "política vigente cuando exista ambigüedad."
)
RESTRICCIONES = [
    "No inventar políticas que no estén en las fuentes provistas.",
    "Si hay información contradictoria entre fuentes, señalarlo explícitamente "
    "en la respuesta en vez de elegir una versión en silencio.",
    "Si la consulta está fuera del alcance de soporte técnico interno, decirlo "
    "en vez de responder con conocimiento general no verificado.",
]

# ─── Presupuesto de contexto ─────────────────────────────────────────────────
# Las reglas/objetivo son mandatorias y siempre se incluyen antes de repartir
# el resto del presupuesto entre el contenido recuperado (ver compiler/budget.py).
DEFAULT_TOKEN_BUDGET = 1200
DEDUP_SIMILARITY_THRESHOLD = 0.92
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
