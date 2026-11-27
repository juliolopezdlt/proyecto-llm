from dominio.modelos import ModeloLLM

llm = ModeloLLM()
historial = []

print("Chat con el modelo. Escribe 'salir' para terminar.\n")

while True:
    texto = input("Tú: ").strip()
    if texto.lower() in ("salir", "exit"):
        break
    if not texto:
        continue

    historial.append({"role": "user", "content": texto})
    print("Robot: ", end="", flush=True)
    respuesta = llm.preguntar(historial, max_tokens=1000)
    historial.append({"role": "assistant", "content": respuesta})
    print()