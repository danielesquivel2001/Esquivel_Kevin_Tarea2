import json
import os
import threading
import unittest
from http.server import HTTPServer
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import urlopen

from app.main import APP_VERSION, Manejador, estado_por_tiempo, modo_mantenimiento_activo


class PruebasEstado(unittest.TestCase):
    def test_respuesta_rapida(self):
        self.assertEqual(estado_por_tiempo(200), "saludable")

    def test_limite_aceptable(self):
        self.assertEqual(estado_por_tiempo(500), "saludable")

    def test_respuesta_lenta(self):
        self.assertEqual(estado_por_tiempo(750), "revisar")

    def test_rechaza_tiempo_negativo(self):
        with self.assertRaises(ValueError):
            estado_por_tiempo(-1)

    def test_supera_limite_aceptable(self):
        self.assertEqual(
            estado_por_tiempo(501),
            "revisar"
        )


class PruebasMantenimiento(unittest.TestCase):
    def _consultar_salud(self):
        servidor = HTTPServer(("127.0.0.1", 0), Manejador)
        puerto = servidor.server_address[1]
        hilo = threading.Thread(target=servidor.serve_forever, daemon=True)
        hilo.start()
        try:
            url = f"http://127.0.0.1:{puerto}/salud"
            try:
                with urlopen(url, timeout=3) as resp:
                    return resp.status, json.loads(resp.read().decode("utf-8"))
            except HTTPError as exc:
                return exc.code, json.loads(exc.read().decode("utf-8"))
        finally:
            servidor.shutdown()
            servidor.server_close()

    def test_salud_sin_variable_mantenimiento(self):
        env_limpio = {k: v for k, v in os.environ.items() if k != "MAINTENANCE_MODE"}
        with patch.dict(os.environ, env_limpio, clear=True):
            self.assertFalse(modo_mantenimiento_activo())
            codigo, cuerpo = self._consultar_salud()
            self.assertEqual(codigo, 200)
            self.assertEqual(cuerpo["estado"], "activo")
            self.assertEqual(cuerpo["version"], APP_VERSION)

    def test_salud_mantenimiento_false(self):
        with patch.dict(os.environ, {"MAINTENANCE_MODE": "false"}, clear=False):
            self.assertFalse(modo_mantenimiento_activo())
            codigo, cuerpo = self._consultar_salud()
            self.assertEqual(codigo, 200)
            self.assertEqual(cuerpo["estado"], "activo")

    def test_salud_mantenimiento_true(self):
        with patch.dict(os.environ, {"MAINTENANCE_MODE": "true"}, clear=False):
            self.assertTrue(modo_mantenimiento_activo())
            codigo, cuerpo = self._consultar_salud()
            self.assertEqual(codigo, 503)
            self.assertEqual(cuerpo["estado"], "mantenimiento")


if __name__ == "__main__":
    unittest.main()