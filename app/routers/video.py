"""Router de vídeo: ``POST /video/resize``.

Recibe un vídeo (``multipart/form-data``) y el ancho y alto de salida, lo
reescala con ffmpeg (``services/video_resize.py``) y devuelve un MP4.

Igual que en ``app/routers/image.py``, la carpeta temporal la da
``ffmpeg_work_dir()``: en modo ``volume`` (docker compose) está dentro del
volumen compartido para que el contenedor de FFmpeg vea los archivos.

Diferencia con las imágenes: no podemos validar el vídeo con Pillow antes
de llamar a ffmpeg (y la imagen de la API no tiene ffprobe). Por eso la
validación la hace el propio ffmpeg: si dice que la entrada no es válida
(``VideoInvalidoError``) -> 400; cualquier otro fallo -> 500.

Códigos:
    - 200: MP4 (``video/mp4``).
    - 400: archivo vacío, no es un vídeo, ancho/alto impares o demasiados
      píxeles de salida.
    - 413: cuerpo de más de ``MAX_UPLOAD_BYTES`` (lo hace ``LimiteCuerpo``).
    - 422: falta un campo o ancho/alto fuera de rango (FastAPI).
    - 500: ffmpeg falla, no está instalado o el worker no responde.
    - 503: demasiadas peticiones pesadas a la vez (``limitar_concurrencia``).

Fuentes:
    - Request Forms and Files:
      https://fastapi.tiangolo.com/tutorial/request-forms-and-files/
    - Custom Response: https://fastapi.tiangolo.com/advanced/custom-response/
    - Additional media types en OpenAPI:
      https://fastapi.tiangolo.com/advanced/additional-responses/#additional-media-types-for-the-main-response
"""

from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import Response

from app import limites
from app.limites import limitar_concurrencia
from services.ffmpeg_runner import FFmpegTimeoutError, ffmpeg_work_dir
from services.video_resize import (FFmpegError, VideoInvalidoError,
                                   resize_video)

# Mismo límite de concurrencia que /image/* (AI_ATTACKS.md, A12): reescalar
# vídeo es lo más pesado que hace la API.
router = APIRouter(prefix="/video", tags=["video"],
                   dependencies=[Depends(limitar_concurrencia)])

# Lado máximo de la salida (4K DCI). Además, ancho x alto no puede pasar de
# limites.MAX_PIXELES (el mismo tope que para las imágenes).
LADO_MAXIMO = 4096

RESPUESTA_MP4 = {
    200: {
        "content": {"video/mp4": {}},
        "description": "El vídeo reescalado, en MP4 (H.264 + AAC).",
    },
}


@router.post("/resize", response_class=Response, responses=RESPUESTA_MP4)
def resize_video_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo a reescalar (MP4, "
                                                 "MOV, MKV, WebM...).")],
    width: Annotated[int, Form(ge=2, le=LADO_MAXIMO,
                               description="Ancho de salida en píxeles "
                                           "(par, 2..4096).")],
    height: Annotated[int, Form(ge=2, le=LADO_MAXIMO,
                                description="Alto de salida en píxeles "
                                            "(par, 2..4096).")],
) -> Response:
    """Cambia la resolución del vídeo a ``width`` x ``height`` (ffmpeg,
    filtro ``scale=W:H``) y lo devuelve en MP4.

    No se mantiene la relación de aspecto: se usa exactamente el tamaño
    pedido.

    Args:
        file: Vídeo subido.
        width: Ancho de salida (2..4096, par).
        height: Alto de salida (2..4096, par).

    Returns:
        Response: El MP4 reescalado (``video/mp4``).

    Raises:
        HTTPException: 400 si la entrada no es un vídeo o las dimensiones
            no son válidas; 500 si falla ffmpeg.
    """
    # H.264 con 4:2:0 necesita ancho y alto pares; si no, ffmpeg falla
    # ("width not divisible by 2"). Es culpa del cliente -> 400.
    if width % 2 or height % 2:
        raise HTTPException(
            status_code=400,
            detail=f"El ancho y el alto tienen que ser pares (H.264 4:2:0); "
                   f"has pedido {width}x{height}.",
        )
    # Se lee limites.MAX_PIXELES en cada petición (no se importa el valor)
    # para que los tests lo puedan cambiar con monkeypatch.
    if width * height > limites.MAX_PIXELES:
        raise HTTPException(
            status_code=400,
            detail=f"La salida ({width}x{height}) tiene más de "
                   f"{limites.MAX_PIXELES} píxeles.",
        )

    datos = file.file.read()
    if not datos:
        raise HTTPException(status_code=400, detail="El archivo está vacío.")

    with ffmpeg_work_dir() as carpeta:
        # Nombres fijos (no el del cliente). ffmpeg detecta el formato de
        # entrada por el contenido; la salida .mp4 elige el contenedor.
        entrada = carpeta / "entrada"
        salida = carpeta / "salida.mp4"
        entrada.write_bytes(datos)
        try:
            resize_video(entrada, salida, width, height)
        except VideoInvalidoError:
            # Antes que FFmpegError: es una subclase suya.
            raise HTTPException(
                status_code=400,
                detail="El archivo no es un vídeo válido o no tiene pista "
                       "de vídeo.",
            )
        except FFmpegTimeoutError:
            raise HTTPException(
                status_code=500,
                detail="El worker de ffmpeg no responde (timeout). "
                       "¿Está arrancado el contenedor de ffmpeg?",
            )
        except FFmpegError:
            raise HTTPException(status_code=500,
                                detail="ffmpeg falló al procesar el vídeo.")
        except FileNotFoundError:
            raise HTTPException(
                status_code=500,
                detail="ffmpeg no está instalado en la máquina donde corre "
                       "la API.",
            )
        # Leer antes de salir del "with" (la carpeta se borra al salir).
        mp4 = salida.read_bytes()
    return Response(content=mp4, media_type="video/mp4")
