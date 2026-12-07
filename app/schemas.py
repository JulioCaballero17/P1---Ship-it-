"""Modelos de Pydantic: la forma de los JSON que entran y salen de la API.

Cada clase que hereda de ``BaseModel`` describe un JSON: qué campos tiene,
de qué tipo es cada uno y qué valores se aceptan. FastAPI los usa para:

1. **Validar** la entrada: si el JSON no cumple el modelo (falta un campo,
   un texto donde va un número, un 300 donde el máximo es 255...), FastAPI
   responde solo un **422** con el detalle del error, sin llegar a ejecutar
   nuestra función.
2. **Filtrar y documentar** la salida (``response_model``).
3. **Generar el esquema OpenAPI** (``/openapi.json``), que es lo que lee
   ``/docs`` para pintar los formularios, los ejemplos y las descripciones.

Aquí no hay lógica de algoritmos: solo la descripción de los datos.

Fuentes:
    - Request Body (``BaseModel``):
      https://fastapi.tiangolo.com/tutorial/body/
    - Body - Fields (``Field``, ``ge``/``le``, ``description``):
      https://fastapi.tiangolo.com/tutorial/body-fields/
    - Declarar ejemplos (``examples``):
      https://fastapi.tiangolo.com/tutorial/schema-extra-example/
    - Response Model (``response_model``):
      https://fastapi.tiangolo.com/tutorial/response-model/
    - Pydantic ``Field``:
      https://docs.pydantic.dev/latest/concepts/fields/
"""

from pydantic import BaseModel, Field


class RGBIn(BaseModel):
    """Color RGB de entrada de ``POST /color/rgb-to-yuv``.

    Cada canal es un entero de 8 bits (0..255). ``ge`` = *greater or
    equal* (>=) y ``le`` = *less or equal* (<=): con ``r = 300`` o
    ``r = -1`` FastAPI devuelve un 422 automáticamente.
    """

    r: int = Field(ge=0, le=255, description="Rojo (0..255).",
                   examples=[255])
    g: int = Field(ge=0, le=255, description="Verde (0..255).",
                   examples=[0])
    b: int = Field(ge=0, le=255, description="Azul (0..255).",
                   examples=[0])


class YUVOut(BaseModel):
    """Color YUV (YCbCr de JPEG/JFIF) de salida de ``POST /color/rgb-to-yuv``.

    Son ``float`` sin redondear ni recortar (decisión R5 del review): el
    rojo puro da ``v = 255.5``, que no cabe en 8 bits.
    """

    y: float = Field(description="Luminancia Y (sin redondear).")
    u: float = Field(description="Crominancia azul U = Cb, centrada en 128 "
                                 "(sin redondear ni recortar).")
    v: float = Field(description="Crominancia roja V = Cr, centrada en 128 "
                                 "(sin redondear ni recortar: el rojo puro "
                                 "da 255.5).")
