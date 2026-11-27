import os
import csv
import json
import time
from datetime import datetime

import httpx
from dotenv import load_dotenv
from tenacity import (
    retry,
    retry_if_exception,
    stop_after_attempt,
    wait_exponential,
)

load_dotenv()
API_KEY = os.getenv("LLM_API_KEY")
API_URL = "https://api.groq.com/openai/v1/chat/completions"
PRECIO_POR_1000_TOKENS = 0.008  # fórmula del material [3]
ARCHIVO_USO = "uso.csv"


class PeticionInvalida(ValueError):
    """Se lanza cuando la petición no cumple las reglas de validación."""


def validar(mensajes, max_tokens, temperature):
    if not mensajes:
        raise PeticionInvalida("La lista de mensajes está vacía")
    if mensajes[0].get("role") != "user":
        raise PeticionInvalida("El primer mensaje debe ser de rol 'user'")
    if max_tokens <= 0:
        raise PeticionInvalida("max_tokens debe ser > 0")
    if not (0 <= temperature <= 2):
        raise PeticionInvalida("temperature fuera de rango [0, 2]")


def _es_reintentable(exc):
    """Reintentar solo con 429, 5xx y errores de red."""
    if isinstance(exc, httpx.HTTPStatusError):
        codigo = exc.response.status_code
        return codigo == 429 or codigo >= 500
    return isinstance(exc, httpx.TransportError)


class ModeloLLM:
    def __init__(self, modelo="openai/gpt-oss-20b"):
        if not API_KEY:
            raise RuntimeError("Falta LLM_API_KEY en el archivo .env")
        self.modelo = modelo

    @retry(
        retry=retry_if_exception(_es_reintentable),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        stop=stop_after_attempt(5),
        reraise=True,
    )
    def _abrir_stream(self, payload):
        """Abre la conexión en streaming; reintenta si falla."""
        cliente = httpx.Client(timeout=30)
        try:
            peticion = cliente.build_request(
                "POST",
                API_URL,
                json=payload,
                headers={"Authorization": f"Bearer {API_KEY}"},
            )
            resp = cliente.send(peticion, stream=True)
            if resp.status_code >= 400:
                resp.read()
                resp.raise_for_status()
            return cliente, resp
        except Exception:
            cliente.close()
            raise

    def preguntar(self, mensajes, max_tokens=150, temperature=0.7):
        validar(mensajes, max_tokens, temperature)
        payload = {
            "model": self.modelo,
            "messages": mensajes,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "stream": True,
        }

        cliente, resp = self._abrir_stream(payload)
        texto = ""
        tokens_out = 0
        try:
            for linea in resp.iter_lines():
                if not linea.startswith("data: "):
                    continue
                contenido = linea[len("data: "):]
                if contenido == "[DONE]":
                    break
                datos = json.loads(contenido)
                uso = datos.get("usage") or datos.get("x_groq", {}).get("usage")
                if uso:
                    tokens_out = uso["completion_tokens"]
                for choice in datos.get("choices", []):
                    fragmento = choice.get("delta", {}).get("content")
                    if fragmento:
                        print(fragmento, end="", flush=True)
                        texto += fragmento
        finally:
            resp.close()
            cliente.close()
        print()

        # Si la API no devolvió el uso, estimamos con las palabras
        if tokens_out == 0 and texto:
            tokens_out = len(texto.split())

        self._registrar(mensajes[-1]["content"], tokens_out)
        return texto

    def _registrar(self, pregunta, tokens_out):
        coste = tokens_out * PRECIO_POR_1000_TOKENS / 1000
        nuevo = not os.path.exists(ARCHIVO_USO)
        with open(ARCHIVO_USO, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if nuevo:
                w.writerow(["timestamp", "question", "output_tokens", "cost"])
            w.writerow(
                [
                    datetime.now().isoformat(timespec="seconds"),
                    pregunta,
                    tokens_out,
                    f"{coste:.6f}",
                ]
            )


class ModeloReglas:
    """Modelo basado en reglas: respuestas predefinidas por palabra clave."""

    RESPUESTAS = {
        "token": "Un token es la unidad mínima de texto que procesa un modelo.",
        "softmax": "Softmax convierte un vector de números en probabilidades que suman 1.",
        "temperature": "La temperatura controla la aleatoriedad de la respuesta.",
        "bpe": "BPE es un algoritmo que fusiona pares frecuentes de símbolos para formar tokens.",
        "top-k": "Top-k limita el muestreo a los k tokens más probables.",
        "top-p": "Top-p muestrea entre los tokens cuya probabilidad acumulada alcanza p.",
        "embedding": "Un embedding es una representación vectorial de un token.",
        "transformer": "Un transformer es una arquitectura basada en atención.",
        "atención": "La atención pondera la relevancia de cada token respecto a los demás.",
        "prompt": "Un prompt es el texto de entrada que se da al modelo.",
    }

    @staticmethod
    def preguntar(mensajes, max_tokens=150, temperature=0.7):
        validar(mensajes, max_tokens, temperature)
        pregunta = mensajes[-1]["content"].lower()
        for clave, respuesta in ModeloReglas.RESPUESTAS.items():
            if clave in pregunta:
                return respuesta
        return "No tengo una respuesta para esa pregunta."