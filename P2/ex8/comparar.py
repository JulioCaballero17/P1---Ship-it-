"""P2, ex8: ¿la API contesta lo mismo antes y después del refactor?

Llama a los endpoints de vídeo con un vídeo real y con archivos malos, y
guarda el código, el tipo y el SHA-256 de cada respuesta (o el texto del
error). Se ejecuta en la raíz de cada versión del repo y se comparan los dos
JSON. Necesita ffmpeg en el PATH::

    python <ruta>/comparar.py media/bbb_20s.mp4 antes.json
"""

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.getcwd())     # la "app" de la carpeta actual

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

LLAMADAS = [
    ("resize", {"width": 320, "height": 240}),
    ("chroma", {"mode": "4:2:2"}),
    ("info", {}),
    ("bbb-container", {}),
    ("bbb-container", {"start": 999}),
    ("tracks", {}),
    ("motion-vectors", {}),
    ("histogram", {}),
    ("gop", {}),
    ("gop-encode", {"g": 24, "bf": 2}),
    ("convert", {"codec": "vp8", "bitrate": 300}),
]


def recortar(video: str, *opciones: str) -> bytes:
    """2 s del vídeo, sin recodificar y con las opciones dadas."""
    with tempfile.TemporaryDirectory() as carpeta:
        salida = Path(carpeta) / "recorte.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-t", "2",
                        *opciones, "-c", "copy", str(salida)], check=True)
        return salida.read_bytes()


def main(video: str, destino: str) -> None:
    """Hace todas las llamadas y guarda el resumen en ``destino``."""
    entradas = {
        "real": Path(video).read_bytes(),
        "sin audio": recortar(video, "-an"),
        "solo audio": recortar(video, "-vn"),
        "roto": b"no soy un video" * 50,
        "vacío": b"",
    }
    cliente = TestClient(app)
    resumen = {}
    for nombre, datos in entradas.items():
        for endpoint, campos in LLAMADAS:
            r = cliente.post(f"/video/{endpoint}", data=campos,
                             files={"file": ("v", datos, "video/mp4")})
            resumen[f"{nombre} · {endpoint} {campos}"] = [
                r.status_code, r.headers["content-type"],
                r.text if r.status_code != 200
                else hashlib.sha256(r.content).hexdigest()]
    Path(destino).write_text(json.dumps(resumen, ensure_ascii=False,
                                        indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:3])
