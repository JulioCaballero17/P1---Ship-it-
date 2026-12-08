"""Router de la batalla: ``POST /battle`` (ejercicio 6).

Recibe una imagen y un tamaño objetivo en bytes, la comprime con JPEG y con
JPEG 2000 para que quepa en ese tamaño y devuelve un JSON con el PSNR y el
SSIM de cada codec y quién gana.

Igual que en ``app/routers/jpeg.py``, aquí no hay nada de codecs: todo está
en ``services/battle.py``. El router lee los bytes, los valida, llama al
servicio y convierte el resultado (dataclass) al modelo de respuesta.

Fuentes:
    - Request Files (``UploadFile``, ``File``):
      https://fastapi.tiangolo.com/tutorial/request-files/
    - Request Forms and Files:
      https://fastapi.tiangolo.com/tutorial/request-forms-and-files/
    - Response Model: https://fastapi.tiangolo.com/tutorial/response-model/
    - Handling Errors (``HTTPException``):
      https://fastapi.tiangolo.com/tutorial/handling-errors/
    - Bigger Applications (``APIRouter``):
      https://fastapi.tiangolo.com/tutorial/bigger-applications/
    - JSON no tiene Infinity ni NaN (RFC 8259, sección 6):
      https://www.rfc-editor.org/rfc/rfc8259#section-6
"""

import math
from io import BytesIO
from typing import Annotated

from fastapi import (APIRouter, Depends, File, Form, HTTPException,
                     UploadFile)

from app.limites import comprobar_pixeles, limitar_concurrencia
from app.schemas import BattleOut, CodecResultOut
from services.battle import LADO_MINIMO, CodecResult, battle
from services.mini_jpeg import load_grayscale

# Rango aceptado de target_bytes (fuera -> 422, lo hace FastAPI solo):
# - Mínimo 500 B: por debajo ningún codec da algo comparable (un JPEG
#   vacío ya ocupa unos cientos de bytes solo de cabeceras y tablas).
# - Máximo 20 MB: muy por encima de lo que ocupa cualquier foto normal en
#   gris; solo evita números absurdos. Los límites de tamaño de la SUBIDA
#   (archivos enormes, ataques) son cosa del ejercicio 10.
TARGET_MIN = 500
TARGET_MAX = 20_000_000

# Sin prefix: la ruta es /battle tal cual. tags=["battle"] -> su propio
# grupo en /docs.
# Ejercicio 10 (AI_ATTACKS.md, A12): como mucho MAX_PESADAS peticiones
# de este router a la vez; las demás, 503 al momento (app/limites.py).
router = APIRouter(tags=["battle"],
                   dependencies=[Depends(limitar_concurrencia)])


def _a_salida(resultado: CodecResult) -> CodecResultOut:
    """Pasa el resultado de un codec (dataclass del servicio) al modelo de
    respuesta. El PSNR infinito (sin pérdidas) se devuelve como ``null``,
    igual que en ``/jpeg/encode``, porque JSON no tiene Infinity."""
    return CodecResultOut(
        parameter=resultado.parameter,
        size_bytes=resultado.size_bytes,
        within_target=resultado.within_target,
        psnr_db=resultado.psnr if math.isfinite(resultado.psnr) else None,
        ssim=resultado.ssim,
    )


@router.post("/battle", response_model=BattleOut)
def battle_endpoint(
    file: Annotated[UploadFile, File(description="Imagen a comprimir "
                                                 "(se pasa a gris).")],
    target_bytes: Annotated[int, Form(
        ge=TARGET_MIN, le=TARGET_MAX,
        description=(f"Tamaño máximo del archivo comprimido, en bytes "
                     f"({TARGET_MIN}..{TARGET_MAX})."))],
) -> BattleOut:
    """JPEG vs JPEG 2000 con el mismo tamaño objetivo (en escala de
    grises): para cada codec, la mejor calidad que cabe en
    ``target_bytes``, su tamaño real, el PSNR y el SSIM.

    Args:
        file: Imagen subida (cualquier formato que lea Pillow).
        target_bytes: Tamaño objetivo en bytes (fuera de rango -> 422).

    Returns:
        BattleOut: resultado de cada codec y ganador en PSNR y en SSIM.

    Raises:
        HTTPException: 400 si el archivo está vacío, no es una imagen
            válida o mide menos de 16x16 (SSIM necesita al menos su
            ventana de 11x11 y un poco de margen).
    """
    # Endpoint "def" (no "async def"): FastAPI lo ejecuta en un hilo
    # aparte, así que comprimir varias veces (~0.5 s con la foto del S1)
    # no bloquea al resto de peticiones. Mismo criterio que jpeg.py.
    datos = file.file.read()
    # Ejercicio 10 (AI_ATTACKS.md, A2/A3): 413 si tiene demasiados
    # píxeles, mirando solo la cabecera (sin decodificar la imagen).
    comprobar_pixeles(datos)
    try:
        img = load_grayscale(BytesIO(datos))
    except (OSError, ValueError):
        # Vacío, no es una imagen (UnidentifiedImageError es un OSError) o
        # está cortada.
        raise HTTPException(
            status_code=400,
            detail="El archivo no es una imagen válida o está corrupto.",
        )
    if min(img.shape) < LADO_MINIMO:
        raise HTTPException(
            status_code=400,
            detail=(f"La imagen tiene que medir al menos "
                    f"{LADO_MINIMO}x{LADO_MINIMO} píxeles."),
        )

    resultado = battle(img, target_bytes)
    return BattleOut(
        target_bytes=resultado.target_bytes,
        width=resultado.width,
        height=resultado.height,
        raw_size_bytes=resultado.raw_size_bytes,
        jpeg=_a_salida(resultado.jpeg),
        jpeg2000=_a_salida(resultado.jpeg2000),
        winner_psnr=resultado.winner_psnr,
        winner_ssim=resultado.winner_ssim,
    )
