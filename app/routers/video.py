"""Router de vídeo: ``POST /video/resize`` (S2).

Recibe un vídeo (``multipart/form-data``) y la anchura y altura de salida,
y devuelve el vídeo redimensionado en MP4. Como en ``image.py``, aquí NO
hay comandos de ffmpeg (están en ``services/video_resize.py``). El router:

1. Lee la subida -> 400 si está vacía.
2. La guarda en ``ffmpeg_work_dir()`` y comprueba con ffmpeg que es un
   vídeo -> 400 si no lo es.
3. Redimensiona, lee el MP4 y lo devuelve -> 500 si ffmpeg falla.

No se reutiliza ``_procesar_con_ffmpeg`` de ``image.py``: allí la salida es
siempre ``salida.png`` y los mensajes hablan de imágenes, y aquí hay dos
llamadas a ffmpeg (comprobar + redimensionar) con errores distintos.

Fuentes:
    - Request Forms and Files:
      https://fastapi.tiangolo.com/tutorial/request-forms-and-files/
    - Validaciones numéricas (``ge``, ``le``, ``multiple_of``):
      https://fastapi.tiangolo.com/tutorial/path-params-numeric-validations/
    - Documentar la respuesta como ``video/mp4``:
      https://fastapi.tiangolo.com/advanced/additional-responses/#additional-media-types-for-the-main-response
    - Handling Errors (``HTTPException``):
      https://fastapi.tiangolo.com/tutorial/handling-errors/
"""

from typing import Annotated

from fastapi import (APIRouter, Depends, File, Form, HTTPException,
                     UploadFile)
from fastapi.responses import Response

from app.limites import limitar_concurrencia
from services.ffmpeg_runner import (FFmpegError, FFmpegTimeoutError,
                                    ffmpeg_work_dir)
from services.video_resize import comprobar_video, resize_video

router = APIRouter(prefix="/video", tags=["video"],
                   dependencies=[Depends(limitar_concurrencia)])

RESPUESTA_MP4 = {
    200: {
        "content": {"video/mp4": {}},
        "description": "El vídeo redimensionado, en MP4 (H.264 + AAC).",
    },
}

# Límites de la resolución de salida. 4096 cubre el 4K (3840x2160 y el
# 4096x2160 de cine). Pares porque H.264 en 4:2:0 lo exige.
LADO_MIN = 16
LADO_MAX = 4096


def _error_timeout() -> HTTPException:
    """500 cuando el worker de FFmpeg no responde (modo ``volume``)."""
    return HTTPException(
        status_code=500,
        detail="El worker de ffmpeg no responde (timeout). "
               "¿Está arrancado el contenedor de ffmpeg?",
    )


def _error_sin_ffmpeg() -> HTTPException:
    """500 cuando ffmpeg no está instalado (modo ``local``)."""
    return HTTPException(
        status_code=500,
        detail="ffmpeg no está instalado en la máquina donde corre la API.",
    )


@router.post("/resize", response_class=Response, responses=RESPUESTA_MP4)
def resize_video_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo a redimensionar "
                                                 "(MP4, MKV, AVI...).")],
    width: Annotated[int, Form(ge=LADO_MIN, le=LADO_MAX, multiple_of=2,
                               description="Anchura de salida en píxeles "
                                           f"(par, {LADO_MIN}..{LADO_MAX}).")],
    height: Annotated[int, Form(ge=LADO_MIN, le=LADO_MAX, multiple_of=2,
                                description="Altura de salida en píxeles "
                                            f"(par, {LADO_MIN}..{LADO_MAX})."
                                )],
) -> Response:
    """Cambia la resolución del vídeo a ``width x height`` y lo devuelve
    en MP4.

    Args:
        file: Vídeo subido.
        width: Anchura de salida (par, 16..4096; si no -> 422).
        height: Altura de salida (par, 16..4096; si no -> 422).

    Returns:
        Response: El vídeo redimensionado (``video/mp4``).

    Raises:
        HTTPException: 400 si el archivo está vacío o no es un vídeo; 500
            si ffmpeg falla, no está instalado o el worker no responde.
    """
    datos = file.file.read()
    if not datos:
        raise HTTPException(status_code=400, detail="El archivo está vacío.")

    with ffmpeg_work_dir() as carpeta:
        # Nombres fijos, nunca el del cliente. La salida lleva .mp4 para que
        # ffmpeg elija el contenedor MP4.
        entrada = carpeta / "entrada"
        salida = carpeta / "salida.mp4"
        entrada.write_bytes(datos)

        # 1) ¿Es un vídeo? Si ffmpeg no lo puede leer, culpa del cliente.
        try:
            comprobar_video(entrada)
        except FFmpegTimeoutError:
            # ANTES que FFmpegError: es una subclase suya.
            raise _error_timeout()
        except FFmpegError:
            raise HTTPException(
                status_code=400,
                detail="El archivo no es un vídeo válido o está corrupto.",
            )
        except FileNotFoundError:
            raise _error_sin_ffmpeg()

        # 2) Redimensionar. Aquí un fallo ya es del servidor.
        try:
            resize_video(entrada, salida, width, height)
        except FFmpegTimeoutError:
            raise _error_timeout()
        except FFmpegError:
            raise HTTPException(
                status_code=500,
                detail="ffmpeg falló al redimensionar el vídeo.",
            )
        except FileNotFoundError:
            raise _error_sin_ffmpeg()

        # Dentro del "with": al salir se borra la carpeta.
        return Response(content=salida.read_bytes(), media_type="video/mp4")
