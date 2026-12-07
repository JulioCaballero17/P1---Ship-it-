"""Fixtures compartidas por varios archivos de test.

pytest carga este archivo automáticamente antes que los tests de esta
carpeta; las fixtures definidas aquí se pueden usar en cualquier test solo
poniendo su nombre como argumento, sin importarlas.

Fuente (sección "conftest.py: sharing fixtures across multiple files"):
https://docs.pytest.org/en/stable/reference/fixtures.html
"""

from pathlib import Path

import numpy as np
import pytest

# Raíz del repo: este archivo está en <repo>/tests/conftest.py.
RAIZ_REPO = Path(__file__).resolve().parent.parent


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
