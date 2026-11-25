import time
from dominio.modelos import ModeloLLM, ModeloReglas

INSTRUCCION = " Responde en máximo 3 frases, en el contexto de los LLM."

PREGUNTAS = [
    "¿Qué es un token?",
    "¿Qué hace softmax?",
    "¿Para qué sirve la temperature?",
    "¿Qué es BPE?",
    "¿Qué es top-k?",
    "¿Qué es top-p?",
    "¿Qué es un embedding?",
    "¿Qué es un transformer?",
    "¿Qué es la atención en un modelo de lenguaje?",
    "¿Qué es un prompt?",
]

llm = ModeloLLM()
resp_llm, resp_reglas = [], []
t_llm = t_reglas = 0.0

for p in PREGUNTAS:
    print(f"\n--- {p}")

    # El LLM recibe la pregunta + la instrucción de brevedad
    msgs_llm = [{"role": "user", "content": p + INSTRUCCION}]
    t = time.perf_counter()
    resp_llm.append(llm.preguntar(msgs_llm, max_tokens=1000))
    t_llm += time.perf_counter() - t

    # El modelo de reglas recibe solo la pregunta (busca palabras clave)
    msgs_reglas = [{"role": "user", "content": p}]
    t = time.perf_counter()
    resp_reglas.append(ModeloReglas.preguntar(msgs_reglas))
    t_reglas += time.perf_counter() - t

print("\n=== COMPARACIÓN ===")
for p, a, b in zip(PREGUNTAS, resp_llm, resp_reglas):
    print(f"\nP: {p}\n  LLM:    {a[:120]}...\n  Reglas: {b}")

print(f"\nTiempo total LLM: {t_llm:.2f}s | Reglas: {t_reglas:.4f}s")