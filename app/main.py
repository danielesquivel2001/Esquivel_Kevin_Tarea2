"""Aplicación didáctica: portal sencillo de pedidos, sin dependencias externas."""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

APP_VERSION = "1.0"


def modo_mantenimiento_activo() -> bool:
    """Indica si MAINTENANCE_MODE está habilitado en el entorno."""
    return os.environ.get("MAINTENANCE_MODE", "false").strip().lower() == "true"


def estado_por_tiempo(milisegundos):
    """Decide si el tiempo de respuesta es aceptable para este ejemplo."""
    if milisegundos < 0:
        raise ValueError("El tiempo no puede ser negativo")
    return "saludable" if milisegundos <= 500 else "revisar"


class Manejador(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/", "/salud"):
            self.send_error(404, "Ruta no encontrada")
            return

        en_mantenimiento = modo_mantenimiento_activo()
        codigo_http = 503 if en_mantenimiento else 200
        estado = "mantenimiento" if en_mantenimiento else "activo"

        respuesta = {
            "aplicacion": "portal-pedidos",
            "estado": estado,
            "version": APP_VERSION,
            "entorno": os.environ.get("APP_ENV", "local"),
        }
        datos = json.dumps(respuesta).encode("utf-8")
        self.send_response(codigo_http)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)


if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", "8080"))
    print(f"Portal de ejemplo disponible en http://localhost:{puerto}")
    HTTPServer(("0.0.0.0", puerto), Manejador).serve_forever()