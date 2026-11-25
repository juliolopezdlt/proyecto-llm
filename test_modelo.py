import os
import tempfile
import unittest
from unittest.mock import patch, MagicMock

import httpx

import dominio.modelos as m
from dominio.modelos import ModeloLLM, ModeloReglas, PeticionInvalida, validar


class TestValidacion(unittest.TestCase):
    def test_mensaje_vacio(self):
        with self.assertRaises(PeticionInvalida):
            validar([], 100, 0.7)

    def test_primer_mensaje_no_user(self):
        with self.assertRaises(PeticionInvalida):
            validar([{"role": "system", "content": "x"}], 100, 0.7)

    def test_max_tokens_invalido(self):
        with self.assertRaises(PeticionInvalida):
            validar([{"role": "user", "content": "hola"}], 0, 0.7)

    def test_temperature_fuera_de_rango(self):
        with self.assertRaises(PeticionInvalida):
            validar([{"role": "user", "content": "hola"}], 100, 2.5)

    def test_peticion_valida(self):
        validar([{"role": "user", "content": "hola"}], 100, 1.0)


class TestRegistroCSV(unittest.TestCase):
    def test_registrar_crea_csv(self):
        with tempfile.TemporaryDirectory() as d:
            ruta = os.path.join(d, "uso.csv")
            with patch.object(m, "ARCHIVO_USO", ruta):
                ModeloLLM()._registrar("pregunta", 1000)
            with open(ruta, encoding="utf-8") as f:
                lineas = f.read().strip().splitlines()
            self.assertEqual(lineas[0], "timestamp,question,output_tokens,cost")
            self.assertIn("pregunta,1000,0.008000", lineas[1])


class TestReintentos(unittest.TestCase):
    def test_reintenta_5_veces_con_429(self):
        resp = MagicMock()
        resp.status_code = 429
        resp.read.return_value = None
        error = httpx.HTTPStatusError("429", request=MagicMock(), response=resp)
        resp.raise_for_status.side_effect = error

        cliente = MagicMock()
        cliente.send.return_value = resp

        modelo = ModeloLLM()
        with patch("httpx.Client", return_value=cliente), \
             patch("tenacity.nap.time.sleep"):
            with self.assertRaises(httpx.HTTPStatusError):
                modelo._abrir_stream({"model": "x"})
        self.assertEqual(cliente.send.call_count, 5)


class TestReglas(unittest.TestCase):
    def test_respuesta_conocida(self):
        r = ModeloReglas.preguntar([{"role": "user", "content": "¿Qué es BPE?"}])
        self.assertIn("BPE", r)

    def test_respuesta_desconocida(self):
        r = ModeloReglas.preguntar([{"role": "user", "content": "xyz"}])
        self.assertIn("No tengo", r)


if __name__ == "__main__":
    unittest.main()