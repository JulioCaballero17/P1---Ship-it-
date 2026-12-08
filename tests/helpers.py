"""Funciones de ayuda para los tests de los endpoints (ejercicio 7).

Van aquí y no en conftest.py porque conftest.py es para fixtures: pytest lo
carga él solo, y importarlo a mano desde un test ("from tests.conftest
import ...") lo cargaría dos veces.
Fuente (sección "conftest.py: sharing fixtures across multiple files"):
https://docs.pytest.org/en/stable/reference/fixtures.html
"""

from io import BytesIO

from PIL import Image


def imagen_a_bytes(img: Image.Image, formato: str = "PNG") -> bytes:
    """Guarda una imagen de Pillow en memoria y devuelve sus bytes, para
    subirla en un test como si fuera un archivo.

    Args:
        img: La imagen.
        formato: Formato de Pillow ("PNG" por defecto, sin pérdidas).

    Returns:
        Los bytes del archivo.
    """
    buffer = BytesIO()
    img.save(buffer, format=formato)
    return buffer.getvalue()
