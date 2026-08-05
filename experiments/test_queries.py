"""Set fijo de consultas de prueba con ground truth (ítems que idealmente
deberían quedar incluidos) para poder medir recall de cada estrategia de
selección sin depender de un juez LLM.
"""

TEST_QUERIES = [
    {
        "query": "¿Cada cuánto debo cambiar mi contraseña?",
        "expected_ids": ["doc_politica_contrasenas_v1", "doc_politica_contrasenas_v2_borrador"],
        "categoria": "contradiccion",
    },
    {
        "query": "No puedo conectarme a la VPN desde mi casa, ¿qué hago?",
        "expected_ids": ["doc_politica_vpn", "mem_ticket_001"],
        "categoria": "policy+memoria",
    },
    {
        "query": "¿Cómo configuro una laptop nueva para un empleado que ingresa?",
        "expected_ids": ["doc_manual_onboarding_laptop"],
        "categoria": "policy",
    },
    {
        "query": "¿Cuál es la política de respaldo de datos y cuánto tiempo se retienen los backups?",
        "expected_ids": ["doc_politica_backup"],
        "categoria": "policy",
    },
    {
        "query": "Siguiendo lo que hablamos antes, ¿qué pasos exactos sigo para resetear mi clave?",
        "expected_ids": ["doc_procedimiento_reset_password", "hist_002"],
        "categoria": "historial",
    },
    {
        "query": "¿Cómo instalo una impresora de red nueva en mi computadora?",
        "expected_ids": ["doc_faq_impresoras"],
        "categoria": "policy",
    },
    {
        "query": "¿Cuál es el mejor lenguaje de programación para machine learning?",
        "expected_ids": [],
        "categoria": "fuera_de_alcance",
    },
]
