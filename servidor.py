import json
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from dominio.modelos import ModeloLLM, ModeloReglas, PeticionInvalida

PUERTO = 8000
INSTRUCCION = (
    "Responde en español, en texto plano, sin Markdown "
    "y en un máximo de 5 frases.\n\n"
)

llm = ModeloLLM()

with open("pagina.html", encoding="utf-8") as f:
    PAGINA = f.read()


class Handler(BaseHTTPRequestHandler):
    def _enviar(self, codigo, cuerpo, tipo="application/json; charset=utf-8"):
        datos = cuerpo.encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def _json(self, codigo, objeto):
        self._enviar(codigo, json.dumps(objeto, ensure_ascii=False))

    def do_GET(self):
        if self.path == "/":
            self._enviar(200, PAGINA, "text/html; charset=utf-8")
        elif self.path == "/tests":
            r = subprocess.run(
                [sys.executable, "-m", "unittest", "test_modelo", "-v"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=120,
            )
            self._json(200, {"ok": r.returncode == 0, "salida": r.stderr + r.stdout})
        else:
            self._json(404, {"error": "No encontrado"})

    def do_POST(self):
        if self.path != "/chat":
            self._json(404, {"error": "No encontrado"})
            return
        try:
            n = int(self.headers.get("Content-Length", 0))
            datos = json.loads(self.rfile.read(n))
            mensajes = datos.get("mensajes", [])
            if not mensajes:
                raise PeticionInvalida("La lista de mensajes está vacía")

            if datos.get("modelo") == "reglas":
                texto = ModeloReglas.preguntar(mensajes)
            else:
                primero = dict(mensajes[0], content=INSTRUCCION + mensajes[0]["content"])
                texto = llm.preguntar([primero] + mensajes[1:], max_tokens=1000)
            self._json(200, {"respuesta": texto})
        except PeticionInvalida as e:
            self._json(400, {"error": str(e)})
        except Exception as e:
            self._json(500, {"error": str(e)})


if __name__ == "__main__":
    print(f"Servidor en http://localhost:{PUERTO}  (Ctrl+C para parar)")
    ThreadingHTTPServer(("", PUERTO), Handler).serve_forever()