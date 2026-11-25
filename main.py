

from dominio.modelos import ModeloLLM

modelo = ModeloLLM()
modelo.preguntar(
    [{"role": "user", "content": "Explica qué es un token en 2 frases."}],
    max_tokens=1000,
)