# Conclusiones: LLM vs. modelo de reglas

Comparación de 10 preguntas sobre conceptos de LLM (token, softmax,
temperature, BPE, top-k, top-p, embedding, transformer, atención, prompt).

1. **Precisión.** El LLM responde cualquier pregunta y con mucho detalle,
   pero a veces es ambiguo: sin contexto, "token" se explicó también como
   seguridad y blockchain, y "transformer" incluyó electrónica. El modelo de
   reglas es exacto en lo que conoce, pero solo cubre 10 palabras clave.

2. **Velocidad.** El LLM tardó 5,17 s en total para las 10 preguntas
   (unos 0,5 s por pregunta, con respuestas de unas 3 frases), frente a
   0,0001 s del modelo de reglas. El modelo de reglas es decenas de miles de
   veces más rápido, aunque el LLM sigue siendo rápido gracias al streaming,
   que muestra el texto mientras se genera.

3. **Consumo de tokens.** El LLM gastó 1970 tokens de salida en total para
   las 10 preguntas (unos 197 por pregunta), con un coste estimado de
   0,01576 € según la fórmula del material (0,008 € por 1000 tokens). El
   modelo de reglas no consume tokens ni cuesta nada. Con gpt-oss parte de
   los tokens se gasta razonando antes de responder, y con un límite bajo
   la respuesta sale vacía o cortada.

4. **Facilidad de uso.** El modelo de reglas es trivial de usar, pero hay que
   escribir cada respuesta a mano. El LLM exige clave API, red, gestión de
   errores, reintentos y streaming, pero no hay que preparar respuestas.

5. **Robustez.** El modelo de reglas es determinista y no falla, pero se rompe
   con cualquier pregunta que no contenga sus palabras clave. El LLM maneja
   preguntas nuevas, pero depende de la red, puede dar errores 429/5xx (de ahí
   los reintentos) y sus respuestas varían entre ejecuciones.
