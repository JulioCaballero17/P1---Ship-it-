"""Router del mini-JPEG: ``POST /jpeg/encode``.

Recibe una imagen y una calidad ``q``, la pasa por el mini-JPEG del ex8 del
S1 (``services/mini_jpeg.py``, SOLO en escala de grises) y devuelve un JSON
con el número de pares RLE, un tamaño estimado y el PSNR.

Aquí no hay ni DCT ni RLE: todo eso está en ``services/``. El router lee
los bytes, los valida, llama al servicio y arma la respuesta JSON.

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
    - ``io.BytesIO``: https://docs.python.org/3/library/io.html#io.BytesIO
    - JSON no tiene Infinity ni NaN (RFC 8259, sección 6):
      https://www.rfc-editor.org/rfc/rfc8259#section-6
"""

import math
from io import BytesIO
from typing import Annotated

from fastapi import (APIRouter, Depends, File, Form, HTTPException,
                     UploadFile)

from app.limites import comprobar_pixeles, limitar_concurrencia
from app.schemas import JpegEncodeOut
from services.mini_jpeg import compress, estimate_size_bytes, load_grayscale

# prefix="/jpeg" -> la ruta queda como /jpeg/encode; tags=["jpeg"] -> grupo
# "jpeg" en /docs.
# Ejercicio 10 (AI_ATTACKS.md, A12): como mucho MAX_PESADAS peticiones
# de este router a la vez; las demás, 503 al momento (app/limites.py).
router = APIRouter(prefix="/jpeg", tags=["jpeg"],
                   dependencies=[Depends(limitar_concurrencia)])


@router.post("/encode", response_model=JpegEncodeOut)
def encode(
    file: Annotated[UploadFile, File(description="Imagen a comprimir "
                                                 "(se pasa a gris).")],
    q: Annotated[int, Form(ge=1, le=100,
                           description="Calidad del mini-JPEG (1..100).")]
    = 50,
) -> JpegEncodeOut:
    """Comprime la imagen (en gris) con el mini-JPEG del S1 y devuelve el
    número de pares RLE, el tamaño estimado y el PSNR.

    Args:
        file: Imagen subida (cualquier formato que lea Pillow).
        q: Calidad entre 1 y 100 (por defecto 50; fuera de rango -> 422).

    Returns:
        JpegEncodeOut: calidad, tamaño recortado a múltiplo de 8, pares
        RLE, tamaño estimado en bytes y PSNR en dB (``null`` si es
        infinito).

    Raises:
        HTTPException: 400 si el archivo no es una imagen válida o mide
            menos de 8x8 (no cabría ni un bloque).
    """
    # Leemos los bytes de la subida (endpoint "def": lectura síncrona, ver
    # el comentario en app/routers/image.py).
    datos = file.file.read()
    # Ejercicio 10 (AI_ATTACKS.md, A2/A3): 413 si tiene demasiados
    # píxeles, mirando solo la cabecera (sin decodificar la imagen).
    comprobar_pixeles(datos)
    try:
        # BytesIO = los bytes envueltos en un objeto tipo archivo. Así
        # load_grayscale (Image.open por dentro) lee desde memoria, sin
        # escribir nada en disco.
        img = load_grayscale(BytesIO(datos))
    except (OSError, ValueError):
        # Vacío, no es una imagen (UnidentifiedImageError es un OSError) o
        # está cortada.
        raise HTTPException(
            status_code=400,
            detail="El archivo no es una imagen válida o está corrupto.",
        )
    # Con menos de 8 píxeles de alto o ancho, al recortar a múltiplo de 8
    # no queda ningún bloque y el PSNR no tendría sentido.
    if img.shape[0] < 8 or img.shape[1] < 8:
        raise HTTPException(
            status_code=400,
            detail="La imagen tiene que medir al menos 8x8 píxeles.",
        )
    # El trabajo de verdad: DCT -> cuantización -> zigzag -> RLE y vuelta.
    resultado = compress(img, q)
    # La reconstrucción ya está recortada a múltiplo de 8: shape = (alto,
    # ancho).
    alto, ancho = resultado.reconstruction.shape
    # Si la reconstrucción es perfecta, psnr() devuelve inf (MSE = 0) y
    # JSON no puede representar infinito: devolvemos None (-> null).
    psnr_db = resultado.psnr if math.isfinite(resultado.psnr) else None
    return JpegEncodeOut(
        quality=q,
        width=ancho,
        height=alto,
        rle_pairs=resultado.rle_pairs,
        estimated_size_bytes=estimate_size_bytes(resultado.rle_pairs),
        psnr_db=psnr_db,
    )
