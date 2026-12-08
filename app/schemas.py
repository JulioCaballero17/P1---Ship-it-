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
    - Enums en parámetros (desplegable en /docs):
      https://fastapi.tiangolo.com/tutorial/path-params/#predefined-values
    - ``enum``: https://docs.python.org/3/library/enum.html
    - ``typing.Literal`` (``winner_psnr`` / ``winner_ssim``, ejercicio 6):
      https://docs.pydantic.dev/latest/api/standard_library_types/#typingliteral
"""

from enum import Enum
from typing import Literal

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


class ChromaMode(str, Enum):
    """Modo de submuestreo de croma de ``POST /image/chroma``.

    Hereda de ``str`` y de ``Enum``: cada miembro ES un texto
    (``ChromaMode.S420 == "4:2:0"``). FastAPI pone los valores posibles en
    el esquema OpenAPI (``"enum": ["4:4:4", "4:2:2", "4:2:0"]``) y por eso
    ``/docs`` enseña un desplegable; cualquier otro valor da 422.

    Los nombres de los miembros no pueden empezar por número ni llevar
    ``:``, por eso se llaman ``S444``... (S = *subsampling*); lo que viaja
    por la API es el valor, p. ej. ``"4:2:0"``.
    """

    S444 = "4:4:4"
    S422 = "4:2:2"
    S420 = "4:2:0"


class JpegEncodeOut(BaseModel):
    """Resultado de ``POST /jpeg/encode`` (mini-JPEG del ex8 del S1, en gris).

    OJO: no se genera ningún archivo JPEG. El mini-JPEG solo hace
    DCT -> cuantización -> zigzag -> RLE por bloques 8x8; no hay
    codificación Huffman, ni cabeceras, ni bytes reales. El tamaño es una
    estimación a partir del número de pares RLE.
    """

    quality: int = Field(description="Calidad q usada (1..100).",
                         examples=[50])
    width: int = Field(description="Ancho en píxeles DESPUÉS de recortar a "
                                   "múltiplo de 8.", examples=[1136])
    height: int = Field(description="Alto en píxeles DESPUÉS de recortar a "
                                    "múltiplo de 8.", examples=[1160])
    rle_pairs: int = Field(description="Número total de pares RLE "
                                       "(valor, veces) de todos los bloques "
                                       "8x8.", examples=[76519])
    estimated_size_bytes: int = Field(
        description=(
            "Tamaño ESTIMADO = rle_pairs x 2 bytes (cada par son 2 números "
            "y contamos 1 byte por número, como en el comentario del ex8 "
            "del S1). NO es el tamaño de un archivo JPEG real: no hay "
            "Huffman, ni cabeceras, ni bytes reales; es solo un orden de "
            "magnitud para comparar calidades."
        ),
        examples=[153038],
    )
    psnr_db: float | None = Field(
        description=(
            "PSNR en dB entre la imagen en gris recortada y la "
            "reconstrucción. null si la reconstrucción es perfecta "
            "(MSE = 0 -> PSNR infinito, que JSON no puede representar)."
        ),
        examples=[46.83],
    )


# --- POST /battle (ejercicio 6) ----------------------------------------------

# Los tres valores posibles del ganador. Con Literal, Pydantic solo acepta
# estos textos y /docs los enseña en el esquema.
Ganador = Literal["jpeg", "jpeg2000", "tie"]


class CodecResultOut(BaseModel):
    """Resultado de un codec en ``POST /battle``.

    A diferencia de ``/jpeg/encode``, aquí SÍ se genera un archivo de
    verdad (en memoria) con Pillow, así que ``size_bytes`` es real.
    """

    parameter: str = Field(
        description=(
            "Con qué se ha comprimido: \"quality=N\" (JPEG, 1..95), "
            "\"ratio=R\" (JPEG 2000 con pérdidas, R = bytes en crudo / "
            "bytes del archivo) o \"lossless\" (JPEG 2000 sin pérdidas, "
            "si el objetivo es >= que la imagen en crudo)."
        ),
        examples=["quality=27"],
    )
    size_bytes: int = Field(description="Tamaño REAL del archivo "
                                        "comprimido, en bytes.",
                            examples=[29693])
    within_target: bool = Field(
        description=(
            "true si size_bytes <= target_bytes. false si el codec no "
            "puede bajar tanto (por ejemplo JPEG con objetivos muy "
            "pequeños: ni con calidad 1 cabe)."
        ),
        examples=[True],
    )
    psnr_db: float | None = Field(
        description=(
            "PSNR en dB entre la imagen en gris original y la "
            "decodificada. null si es infinito (sin pérdidas): JSON no "
            "puede representar Infinity."
        ),
        examples=[42.95],
    )
    ssim: float = Field(description="SSIM medio (Wang et al. 2004): 1 = "
                                    "idéntica; cuanto más bajo, peor.",
                        examples=[0.9788])


class BattleOut(BaseModel):
    """Resultado de ``POST /battle``: JPEG vs JPEG 2000 con el mismo
    tamaño objetivo, en escala de grises."""

    target_bytes: int = Field(description="Tamaño objetivo pedido, en "
                                          "bytes.", examples=[30000])
    width: int = Field(description="Ancho de la imagen en píxeles.",
                       examples=[1138])
    height: int = Field(description="Alto de la imagen en píxeles.",
                        examples=[1161])
    raw_size_bytes: int = Field(description="Tamaño sin comprimir: 1 byte "
                                            "por píxel (gris).",
                                examples=[1321218])
    jpeg: CodecResultOut = Field(description="Resultado de JPEG.")
    jpeg2000: CodecResultOut = Field(description="Resultado de JPEG 2000.")
    winner_psnr: Ganador = Field(
        description=(
            "Ganador en PSNR. Si solo un codec cabe en el objetivo, gana "
            "ese; si no, el de PSNR más alto; \"tie\" si empatan."
        ),
        examples=["jpeg2000"],
    )
    winner_ssim: Ganador = Field(description="Ganador en SSIM (mismas "
                                             "reglas que winner_psnr).",
                                 examples=["jpeg2000"])
