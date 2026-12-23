"""Fixtures compartidas por varios archivos de test.

pytest carga este archivo automáticamente antes que los tests de esta
carpeta; las fixtures definidas aquí se pueden usar en cualquier test solo
poniendo su nombre como argumento, sin importarlas.

Fuente (sección "conftest.py: sharing fixtures across multiple files"):
https://docs.pytest.org/en/stable/reference/fixtures.html
"""

import os
import shutil
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.main import app
from tests.helpers import imagen_a_bytes

# Raíz del repo: este archivo está en <repo>/tests/conftest.py.
RAIZ_REPO = Path(__file__).resolve().parent.parent

# Ex7: copia de las variables FFMPEG_* tal y como estaban al arrancar
# pytest, ANTES de que la fixture autouse de abajo las borre. Dentro de
# "docker compose run api pytest" valen FFMPEG_MODE=volume y compañía (las
# pone el compose); así los tests de integración saben que hay un worker de
# FFmpeg al otro lado del volumen y pueden usarlo de verdad.
FFMPEG_ENTORNO_ORIGINAL = {
    nombre: os.environ[nombre]
    for nombre in ("FFMPEG_MODE", "FFMPEG_SHARED_DIR", "FFMPEG_TIMEOUT",
                   "FFMPEG_TIMEOUT_LARGO")
    if nombre in os.environ
}


@pytest.fixture
def bloque_wikipedia() -> np.ndarray:
    """Bloque 8x8 del ejemplo resuelto del artículo "JPEG" de Wikipedia.

    Es el mismo bloque que usamos en el ex6 del S1. Se usa en los tests de
    DCT, RLE y mini-JPEG.
    Fuente: https://en.wikipedia.org/wiki/JPEG#Discrete_cosine_transform
    """
    return np.array([[52, 55, 61, 66, 70, 61, 64, 73],
                     [63, 59, 55, 90, 109, 85, 69, 72],
                     [62, 59, 68, 113, 144, 104, 66, 73],
                     [63, 58, 71, 122, 154, 106, 70, 69],
                     [67, 61, 68, 104, 126, 88, 68, 70],
                     [79, 65, 60, 70, 77, 68, 58, 75],
                     [85, 71, 64, 59, 55, 61, 65, 83],
                     [87, 79, 69, 68, 65, 76, 78, 94]])


@pytest.fixture
def foto_s1() -> Path:
    """Ruta de ``s1/foto.jpeg``; el test hace skip si la imagen no está."""
    ruta = RAIZ_REPO / "s1" / "foto.jpeg"
    if not ruta.exists():
        pytest.skip("no está s1/foto.jpeg")
    return ruta


@pytest.fixture(autouse=True)
def ffmpeg_en_modo_local(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ex5: todos los tests empiezan con ffmpeg en modo ``local``.

    ``autouse=True`` hace que se aplique a TODOS los tests sin pedirla.
    Borra las variables ``FFMPEG_*`` por si están puestas en la terminal
    (por ejemplo, si se copió la configuración del docker-compose): así
    los tests de resize/chroma siempre parchean ``subprocess.run`` y no
    se quedan esperando a un worker que no existe. Los tests del modo
    ``volume`` las ponen con ``monkeypatch.setenv``, y ``monkeypatch``
    lo deshace todo al acabar cada test.
    Fuente: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
    """
    for nombre in ("FFMPEG_MODE", "FFMPEG_SHARED_DIR", "FFMPEG_TIMEOUT",
                   "FFMPEG_TIMEOUT_LARGO"):
        monkeypatch.delenv(nombre, raising=False)


# --- Ex7: fixtures para los tests de los endpoints -------------------------

@pytest.fixture
def client() -> TestClient:
    """Cliente de pruebas de FastAPI: hace peticiones HTTP a la app en
    memoria, sin levantar uvicorn ni abrir ningún puerto.
    Fuente: https://fastapi.tiangolo.com/tutorial/testing/
    """
    return TestClient(app)


@pytest.fixture
def png_color() -> bytes:
    """PNG en color de 64x48 con un degradado (no es plano, así la
    compresión y el submuestreo hacen algo)."""
    x = np.linspace(0, 255, 64, dtype=np.uint8)
    rgb = np.zeros((48, 64, 3), dtype=np.uint8)
    rgb[..., 0] = x                 # rojo crece hacia la derecha
    rgb[..., 1] = x[::-1]           # verde decrece
    rgb[..., 2] = 128
    return imagen_a_bytes(Image.fromarray(rgb))


@pytest.fixture
def ffmpeg_de_verdad(monkeypatch: pytest.MonkeyPatch) -> str:
    """Para los tests que ejecutan ffmpeg DE VERDAD a través de la API.

    - Dentro de docker compose (FFMPEG_MODE=volume al arrancar): vuelve a
      poner las variables del compose, así la API deja el trabajo en el
      volumen y lo hace el contenedor de FFmpeg. Es la prueba de que los
      dos contenedores se hablan (ex5) también desde los tests.
    - Fuera de Docker: modo local si hay ffmpeg instalado.
    - Si no hay ninguna de las dos cosas: skip.

    Returns:
        El modo con el que se va a ejecutar ("volume" o "local").
    """
    if FFMPEG_ENTORNO_ORIGINAL.get("FFMPEG_MODE") == "volume":
        for nombre, valor in FFMPEG_ENTORNO_ORIGINAL.items():
            monkeypatch.setenv(nombre, valor)
        return "volume"
    if shutil.which("ffmpeg"):
        return "local"
    pytest.skip("no hay ffmpeg local ni worker de FFmpeg (docker compose)")
