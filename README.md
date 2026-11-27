# Cliente LLM en Python

Cliente para consultar un LLM (Groq, API compatible con OpenAI) con
validación, reintentos, streaming y registro de uso. Incluye un modelo
basado en reglas para comparar.

## Instalación

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Crea un archivo `.env` con tu clave (no se sube a Git):

```
LLM_API_KEY=tu_clave
```

## Ejecución

```
python main.py
```

Hace 10 preguntas a `ModeloLLM` y a `ModeloReglas`, muestra la respuesta del
LLM en streaming y compara ambos. El uso se registra en `uso.csv`
(timestamp, pregunta, tokens de salida y coste).

Chat interactivo opcional:

```
python chat.py
```

## Tests

```
python -m unittest test_modelo.py -v
```

## Estructura

- `dominio/modelos.py`: `ModeloLLM`, `ModeloReglas` y validación.
- `main.py`: script de comparación con 10 preguntas.
- `chat.py`: chat interactivo en la terminal.
- `test_modelo.py`: tests unitarios.
- `conclusiones.md`: conclusiones de la comparación.

## Ejemplo de salida

Fragmento real de una ejecución de `python main.py` (se muestran 3 de las
10 preguntas). Primero el LLM responde en streaming:

```
--- ¿Qué es un token?
En el contexto de los modelos de lenguaje (LLM), un **token** es la unidad básica de texto que el modelo procesa, que puede ser una palabra, una parte de una palabra o incluso un carácter. Los LLM convierten el texto de entrada en una secuencia de tokens, los analizan con sus transformadores y generan tokens de salida que luego se ensamblan en la respuesta final. Esta tokenización permite al modelo manejar vocabularios extensos y capturar relaciones semánticas de manera eficiente.

--- ¿Qué hace softmax?
Softmax convierte los logits de la capa final de un modelo de lenguaje en una distribución de probabilidad sobre el vocabulario, normalizando los valores para que sumen 1. Al exponentiar cada logit y dividir por la suma de exponentes, realza los valores más altos y atenúa los menores, lo que facilita la selección del token más probable. Este paso es esencial para que el modelo pueda generar texto coherente y elegir la siguiente palabra con la mayor probabilidad.

--- ¿Qué es BPE?
BPE (Byte-Pair Encoding) es un algoritmo de subpalabras que divide el vocabulario en unidades más pequeñas, reduciendo la longitud del vocabulario y manejando palabras raras.
En los LLM, BPE permite que el modelo aprenda representaciones más compactas y eficientes, mejorando la cobertura de vocabulario sin inflar el tamaño del modelo.
Así, el tokenizador BPE convierte textos en secuencias de tokens de longitud variable que el modelo puede procesar de manera más uniforme.
```

Al final se compara el LLM con el modelo de reglas, lista a lista (el texto
del LLM se recorta a 120 caracteres) y se muestran los tiempos:

```
=== COMPARACIÓN ===

P: ¿Qué es un token?
  LLM:    En el contexto de los modelos de lenguaje (LLM), un **token** es la unidad básica de texto que el modelo procesa, que pu...
  Reglas: Un token es la unidad mínima de texto que procesa un modelo.

P: ¿Qué hace softmax?
  LLM:    Softmax convierte los logits de la capa final de un modelo de lenguaje en una distribución de probabilidad sobre el voca...
  Reglas: Softmax convierte un vector de números en probabilidades que suman 1.

P: ¿Qué es BPE?
  LLM:    BPE (Byte-Pair Encoding) es un algoritmo de subpalabras que divide el vocabulario en unidades más pequeñas, reduciendo l...
  Reglas: BPE es un algoritmo que fusiona pares frecuentes de símbolos para formar tokens.

Tiempo total LLM: 5.97s | Reglas: 0.0003s
```

Cada pregunta se registra en `uso.csv` con este formato:

```
timestamp,question,output_tokens,cost
```
