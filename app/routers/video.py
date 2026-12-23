"""Router de vídeo (S2 – MPEG-4 Lab y P2): ``POST /video/resize`` (ex2),
``POST /video/chroma`` (ex3), ``POST /video/info`` (ex4),
``POST /video/bbb-container`` (ex5), ``POST /video/tracks`` (ex6),
``POST /video/motion-vectors`` (ex7), ``POST /video/histogram`` (ex8),
``POST /video/gop`` y ``POST /video/gop-encode`` (ex9). De la P2:
``POST /video/convert`` (ex2), ``POST /video/ladder`` (ex4) y
``POST /video/hls`` (ex5), ``POST /video/loudness`` y
``POST /video/normalize`` (ex7).

Aquí irán todos los endpoints de vídeo del S2. Igual que ``image.py``, el
router no monta comandos de ffmpeg (eso es ``services/video_resize.py`` y
``services/video_chroma.py``). Los dos endpoints siguen el mismo flujo
(``_procesar_video``):

1. Lee la subida; si está vacía -> 400.
2. La guarda en la carpeta de ``ffmpeg_work_dir()`` con un nombre fijo.
3. Comprueba con ffmpeg que es un vídeo (``check_video``); si no -> 400.
4. Lo procesa (resolución o croma) y devuelve el MP4.
5. Si ffmpeg falla, no está instalado o el worker no responde -> 500.

``/video/info`` no devuelve un vídeo sino un JSON (``VideoInfoOut``) con lo
que dice ffprobe (``services/video_info.py``). No usa ``check_video``: si
ffprobe no puede leer el archivo ya es un 400, y así es UNA sola llamada
al worker.

``/video/bbb-container`` (ex5) devuelve un MP4 con 4 pistas (vídeo copiado
+ AAC mono + MP3 estéreo + AC3) de 20 s (``services/video_container.py``).
Tampoco usa ``check_video``: el service ya mira con ffprobe que haya vídeo
y audio y que ``start`` caiga dentro del vídeo.

``/video/tracks`` (ex6) devuelve un JSON (``VideoTracksOut``) con cuántas
pistas tiene el archivo y el tipo y códec de cada una
(``services/video_tracks.py``). Comparte con ``/video/info`` el flujo de
"solo ffprobe" (``_analizar_con_ffprobe``) y sus errores.

``/video/motion-vectors`` (ex7) devuelve un MP4 (H.264, sin audio) con los
macroblocks y los vectores de movimiento del original dibujados encima
(``services/video_motion.py``). Usa el mismo flujo que ``/video/resize``
(``_procesar_video``).

``/video/histogram`` (ex8) devuelve un MP4 (H.264, sin audio, 896x360) con
el vídeo a la izquierda y su histograma Y, U, V a la derecha
(``services/video_histogram.py``). También usa ``_procesar_video``.

``/video/gop`` (ex9) devuelve un JSON (``VideoGopOut``) con el tipo
(I / P / B) y el tamaño de cada fotograma, y un resumen por tipo y por
GOP (``services/video_gop.py``). Usa ``_analizar_con_ffprobe``.
``/video/gop-encode`` (ex9) recodifica con libx264 con el ``g`` (GOP
máximo) y ``bf`` (B seguidos) pedidos y devuelve el MP4; usa
``_procesar_video``.

``/video/convert`` (P2, ex2) convierte a VP8, VP9, H.265 o AV1 al bitrate
pedido (``services/video_convert.py``). Usa ``_procesar_video`` con el
contenedor de cada códec: WebM, salvo H.265, que va en MP4.
``/video/ladder`` (P2, ex4) devuelve un ZIP con el vídeo en 1080p, 720p,
480p y 360p, sin ampliar nunca (``services/video_ladder.py``).
``/video/hls`` (P2, ex5) hace esa misma ladder, la empaqueta en HLS
(``services/video_hls.py``) y devuelve dónde verla. La sirve
``app/routers/stream.py``.
``/video/loudness`` mide el volumen (LUFS, LRA y pico real) y
``/video/normalize`` lo lleva a un objetivo sin recodificar la imagen
(``services/video_loudness.py``).

Límites (punto abierto de ``CLAUDE.md``; en el ex2 se mantuvieron los de
las imágenes y en el ex5 se añadió uno propio para el tamaño):

- **100 MB por petición** en ``/video/*`` (``MAX_VIDEO_UPLOAD_BYTES``,
  desde el ex5; el resto de la API sigue con 20 MB): middleware
  ``LimiteCuerpo`` de ``app/limites.py``, 413 antes de llegar aquí. Así
  cabe Big Buck Bunny entero (``media/bbb.mp4``, ~62 MB), que es la
  entrada del ex5. Hasta el ex4 el límite era 20 MB y se probaba con un
  recorte de 20 s (``media/bbb_20s.mp4``, ~2 MB).
- **30 s de espera al worker** (``FFMPEG_TIMEOUT``) por cada ejecución de
  ffmpeg. Por eso la salida es como mucho 960x540 (ver ``ANCHO_MAX`` y
  ``ALTO_MAX``): es lo más grande que, con el recorte de 20 s, se codifica
  con holgura en el contenedor de FFmpeg (1 CPU).
- **300 s** (``FFMPEG_TIMEOUT_LARGO``) para ``/video/convert`` y
  ``/video/ladder``, que admiten 1080p (P2, ex4).
- Como mucho ``MAX_PESADAS`` peticiones pesadas a la vez (503 si no).

``comprobar_pixeles`` (el límite de 4 megapíxeles de las imágenes) no se
usa: Pillow no abre un vídeo, así que no haría nada. El tamaño de SALIDA
está limitado por ``width`` <= 960 y ``height`` <= 540.

Fuentes:
    - Request Forms and Files:
      https://fastapi.tiangolo.com/tutorial/request-forms-and-files/
    - Validaciones numéricas (``ge``, ``le``, ``multiple_of``):
      https://fastapi.tiangolo.com/tutorial/path-params-numeric-validations/
      https://docs.pydantic.dev/latest/concepts/fields/#numeric-constraints
    - Response Model (``response_model``, ex4):
      https://fastapi.tiangolo.com/tutorial/response-model/
    - Custom Response (``Response`` con ``media_type``):
      https://fastapi.tiangolo.com/advanced/custom-response/
    - Documentar la respuesta como ``video/mp4`` en OpenAPI:
      https://fastapi.tiangolo.com/advanced/additional-responses/#additional-media-types-for-the-main-response
    - Handling Errors (``HTTPException``):
      https://fastapi.tiangolo.com/tutorial/handling-errors/
    - Bigger Applications (``APIRouter``):
      https://fastapi.tiangolo.com/tutorial/bigger-applications/
"""

from collections.abc import Callable
from pathlib import Path
from typing import Annotated

from fastapi import (APIRouter, Depends, File, Form, HTTPException,
                     UploadFile)
from fastapi.responses import Response

from app.limites import limitar_concurrencia
from app.schemas import (ChromaMode, LoudnessOut, StreamOut, VideoCodec,
                         VideoGopOut, VideoInfoOut, VideoTracksOut)
from services.ffmpeg_runner import (FFmpegError, FFmpegTimeoutError,
                                    ffmpeg_work_dir)
from services.video_chroma import change_video_chroma
from services.video_container import (InicioFueraDelVideoError,
                                      SinPistaDeAudioError,
                                      VideoIlegibleError, make_bbb_container)
from services.video_convert import CODECS, convert_video
from services.video_gop import SinFotogramasError, analyze_gop, encode_gop
from services.video_histogram import draw_yuv_histogram
from services.video_hls import MASTER, make_stream
from services.video_info import SinPistaDeVideoError, get_video_info
from services.video_ladder import make_ladder_zip
from services.video_loudness import (LUFS_STREAMING, SilencioError,
                                     SinAudioError, measure_loudness,
                                     normalize_loudness)
from services.video_motion import draw_motion_vectors
from services.video_resize import check_video, resize_video
from services.video_tracks import SinPistasError, count_tracks

# prefix="/video": las rutas quedan como /video/resize y /video/chroma.
# tags=["video"]: en /docs salen juntas bajo "video".
# Procesa archivos -> como mucho MAX_PESADAS a la vez (app/limites.py).
router = APIRouter(prefix="/video", tags=["video"],
                   dependencies=[Depends(limitar_concurrencia)])

# Para /docs y /openapi.json: la respuesta 200 es un MP4 (no JSON).
RESPUESTA_MP4 = {
    200: {
        "content": {"video/mp4": {}},
        "description": "El vídeo con la nueva resolución, en MP4 "
                       "(H.264 + AAC).",
    },
}

RESPUESTA_MP4_CROMA = {
    200: {
        "content": {"video/mp4": {}},
        "description": "El vídeo con el croma pedido, en MP4 (H.264 "
                       "yuv444p / yuv422p / yuv420p + AAC).",
    },
}

RESPUESTA_MP4_CONTENEDOR = {
    200: {
        "content": {"video/mp4": {}},
        "description": "MP4 de 20 s con 4 pistas: el vídeo original "
                       "copiado (sin recodificar) + audio AAC mono + MP3 "
                       "estéreo 96 kb/s + AC3 estéreo 192 kb/s.",
    },
}

RESPUESTA_MP4_MOVIMIENTO = {
    200: {
        "content": {"video/mp4": {}},
        "description": "El vídeo en MP4 (H.264, sin audio) con la rejilla "
                       "de macroblocks y los vectores de movimiento "
                       "dibujados.",
    },
}

RESPUESTA_MP4_HISTOGRAMA = {
    200: {
        "content": {"video/mp4": {}},
        "description": "MP4 (H.264 yuv420p, sin audio, 896x360): el vídeo "
                       "a la izquierda y su histograma Y, U, V a la "
                       "derecha.",
    },
}

RESPUESTA_MP4_GOP = {
    200: {
        "content": {"video/mp4": {}},
        "description": "El vídeo recodificado en MP4 (H.264 con el GOP "
                       "pedido + AAC si tiene audio).",
    },
}

RESPUESTA_CONVERTIDO = {
    200: {
        "content": {"video/webm": {}, "video/mp4": {}},
        "description": "El vídeo convertido: WebM (VP8, VP9 o AV1 + Opus) "
                       "o MP4 (H.265 + AAC).",
    },
}

RESPUESTA_LADDER = {
    200: {
        "content": {"application/zip": {}},
        "description": "ZIP con 1080p.mp4, 720p.mp4, 480p.mp4 y 360p.mp4 "
                       "(los que quepan en el original) y ladder.json.",
    },
}

# P2, ex2: bitrate del vídeo en kb/s. 500 es del orden del original de BBB
# a 320x180 (656 kb/s). 8000 da de sobra para 1080p.
BITRATE_MIN, BITRATE_MAX, BITRATE_POR_DEFECTO = 50, 8000, 500

RESPUESTA_NORMALIZADO = {
    200: {
        "content": {"video/mp4": {}, "video/webm": {},
                    "video/x-matroska": {}},
        "description": "El vídeo con la misma imagen y el audio en estéreo "
                       "al volumen pedido. MP4 o WebM, según su códec, o "
                       "MKV si no cabe en ninguno.",
    },
}

# P2, ex7: LUFS que se pueden pedir. -14 es el valor de streaming; -23, el
# de televisión (EBU R 128). Por encima de -9 habría que aplastar el audio.
LUFS_MIN, LUFS_MAX = -31.0, -9.0

# Límites de ancho y alto. Mínimo 16: menos no tiene sentido para ver un
# vídeo. Máximo 960x540 (qHD, 16:9 como Big Buck Bunny), por los 30 s de
# espera al worker. Medido en el ex2 con docker compose (worker con 1 CPU)
# y media/bbb_20s.mp4: 640x360 -> 6,6 s; 960x540 -> 16,6 s;
# 1280x720 -> 26,7 s (demasiado justo); 1920x1080 -> 59 s (daba 500).
ANCHO_MIN, ANCHO_MAX = 16, 960
ALTO_MIN, ALTO_MAX = 16, 540

# Ex9: rangos de -g y -bf. g = 1 es todo I; 600 son 25 s a 24 fps (más
# largo que el recorte de 20 s de BBB: un solo GOP). bf hasta 16, el
# máximo que admite libx264 (X264_BFRAME_MAX).
GOP_MIN, GOP_MAX = 1, 600
BF_MIN, BF_MAX = 0, 16


def _error_500(error: Exception, accion: str) -> HTTPException:
    """Traduce un fallo de ffmpeg (o del worker) en un 500 con un mensaje
    claro, como en ``image.py``.

    Args:
        error: La excepción que ha lanzado el service.
        accion: Qué estaba haciendo ffmpeg, para el mensaje (p. ej.
            ``"cambiar la resolución del vídeo"``).

    Returns:
        La ``HTTPException`` 500 que hay que lanzar.
    """
    # FFmpegTimeoutError va ANTES porque es una subclase de FFmpegError.
    if isinstance(error, FFmpegTimeoutError):
        detalle = ("El worker de ffmpeg no responde (timeout). ¿Está "
                   "arrancado el contenedor de ffmpeg?")
    elif isinstance(error, FileNotFoundError):
        # (ffmpeg o, desde el ex4, ffprobe: van en el mismo paquete).
        detalle = ("ffmpeg/ffprobe no está instalado en la máquina donde "
                   "corre la API.")
    else:
        detalle = f"ffmpeg falló al {accion}."
    return HTTPException(status_code=500, detail=detalle)


def con_datos[T](datos: bytes, usar: Callable[[Path], T], accion: str) -> T:
    """Flujo común de los endpoints que codifican (y de los trabajos de
    ``jobs.py``): comprobar que los datos son un vídeo y hacer algo con él
    en una carpeta temporal.

    Args:
        datos: El archivo subido.
        usar: Función que recibe la ruta del vídeo guardado y devuelve el
            resultado. Puede escribir en su carpeta, que se borra al
            acabar.
        accion: Qué hace ``usar``, para el mensaje del 500.

    Returns:
        Lo que devuelva ``usar``.

    Raises:
        HTTPException: 400 si el archivo está vacío o no es un vídeo; 500
            si ffmpeg falla, no está instalado o el worker no responde.
    """
    if not datos:
        raise HTTPException(status_code=400, detail="El archivo está vacío.")

    with ffmpeg_work_dir() as carpeta:
        # Nombre fijo, nunca el del cliente, y sin extensión: ffmpeg
        # detecta el formato mirando el contenido.
        entrada = carpeta / "entrada"
        entrada.write_bytes(datos)

        # 1) ¿Es un vídeo? Un FFmpegError aquí es culpa del archivo -> 400.
        #    Pero si el worker no responde o falta ffmpeg, es nuestro -> 500.
        try:
            check_video(entrada)
        except (FFmpegTimeoutError, FileNotFoundError) as error:
            raise _error_500(error, accion)
        except FFmpegError:
            raise HTTPException(
                status_code=400,
                detail="El archivo no es un vídeo válido o está corrupto.",
            )

        # 2) Procesar. Aquí cualquier fallo es un 500.
        try:
            return usar(entrada)
        except (FFmpegError, FileNotFoundError) as error:
            raise _error_500(error, accion)


def _procesar_video(file: UploadFile,
                    procesar: Callable[[Path, Path], object],
                    accion: str, extension: str = "mp4",
                    media_type: str = "video/mp4") -> Response:
    """``con_datos`` para los endpoints que devuelven un archivo.

    Args:
        file: Vídeo subido.
        procesar: Función ``(entrada, salida)`` del service que escribe el
            vídeo en ``salida``.
        accion: Qué hace ``procesar``, para el mensaje del 500.
        extension: Extensión de la salida, sin punto: con ella ffmpeg
            elige el contenedor.
        media_type: Tipo MIME de la respuesta.

    Returns:
        Response: El vídeo, con ``media_type``.

    Raises:
        HTTPException: Las de :func:`con_datos`.
    """
    def usar(entrada: Path) -> bytes:
        salida = entrada.with_name(f"salida.{extension}")
        procesar(entrada, salida)
        return salida.read_bytes()

    return Response(content=con_datos(file.file.read(), usar, accion),
                    media_type=media_type)


def _analizar_con_ffprobe(file: UploadFile,
                          analizar: Callable[[Path], dict],
                          accion: str) -> dict:
    """Flujo común de los endpoints que solo LEEN el archivo con ffprobe
    y devuelven un JSON (``/video/info``, ``/video/tracks`` y
    ``/video/gop``).

    No usa ``check_video``: si ffprobe no puede leer el archivo ya es un
    400, y así es UNA sola llamada al worker.

    Args:
        file: Archivo subido.
        analizar: Función del service que recibe la ruta de la entrada y
            devuelve el dict de la respuesta.
        accion: Qué hace ``analizar``, para el mensaje del 500.

    Returns:
        dict: Lo que devuelve ``analizar``.

    Raises:
        HTTPException: 400 si el archivo está vacío, ffprobe no lo puede
            leer, no tiene pista de vídeo (``/video/info``), no tiene
            ninguna pista (``/video/tracks``) o no tiene fotogramas de
            vídeo (``/video/gop``); 500 si ffprobe no está instalado o el
            worker no responde.
    """
    datos = file.file.read()
    if not datos:
        raise HTTPException(status_code=400, detail="El archivo está vacío.")

    with ffmpeg_work_dir() as carpeta:
        # Nombre fijo y sin extensión: ffprobe detecta el formato mirando
        # el contenido, no el nombre que manda el cliente.
        entrada = carpeta / "entrada"
        entrada.write_bytes(datos)
        try:
            return analizar(entrada)
        except (FFmpegTimeoutError, FileNotFoundError) as error:
            # Culpa nuestra (worker parado o ffprobe sin instalar) -> 500.
            # FFmpegTimeoutError va ANTES porque es un FFmpegError.
            raise _error_500(error, accion)
        except FFmpegError:
            # ffprobe ha fallado leyendo el archivo -> culpa del archivo.
            raise HTTPException(
                status_code=400,
                detail="El archivo no es un vídeo válido o está corrupto.",
            )
        except SinPistaDeVideoError:
            raise HTTPException(
                status_code=400,
                detail="El archivo no tiene ninguna pista de vídeo.",
            )
        except SinPistasError:
            raise HTTPException(
                status_code=400,
                detail="El archivo no tiene ninguna pista.",
            )
        except SinFotogramasError:
            raise HTTPException(
                status_code=400,
                detail="El archivo no tiene fotogramas de vídeo.",
            )


@router.post("/resize", response_class=Response, responses=RESPUESTA_MP4)
def resize_video_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo a redimensionar "
                                                 "(MP4, MKV, MOV...).")],
    width: Annotated[int, Form(ge=ANCHO_MIN, le=ANCHO_MAX, multiple_of=2,
                               description="Ancho de salida en píxeles, "
                                           "par (16..960).")],
    height: Annotated[int, Form(ge=ALTO_MIN, le=ALTO_MAX, multiple_of=2,
                                description="Alto de salida en píxeles, "
                                            "par (16..540).")],
) -> Response:
    """Cambia la resolución del vídeo a ``width`` x ``height`` exactos y lo
    devuelve en MP4 (H.264 ``yuv420p`` y, si tiene audio, AAC).

    Si la proporción pedida no es la del original, el vídeo se deforma
    (no se recorta ni se añaden bandas negras).

    Args:
        file: Vídeo subido (como mucho 20 MB).
        width: Ancho, par, 16..960 (si no, 422).
        height: Alto, par, 16..540 (si no, 422).

    Returns:
        Response: El MP4 (``video/mp4``).

    Raises:
        HTTPException: 400 si el archivo está vacío o no es un vídeo; 500
            si ffmpeg falla, no está instalado o el worker no responde.
    """
    # Endpoint "def" (no async): FastAPI lo ejecuta en un hilo, así que
    # leer el archivo y esperar a ffmpeg no bloquea al resto de la API.
    # lambda: "congela" width y height y deja una función (entrada, salida).
    return _procesar_video(
        file,
        lambda entrada, salida: resize_video(entrada, salida, width, height),
        "cambiar la resolución del vídeo",
    )


@router.post("/chroma", response_class=Response,
             responses=RESPUESTA_MP4_CROMA)
def chroma_video_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo a recodificar "
                                                 "(MP4, MKV, MOV...).")],
    mode: Annotated[ChromaMode, Form(description="Submuestreo de croma: "
                                                 "4:4:4, 4:2:2 o 4:2:0.")],
) -> Response:
    """Recodifica el vídeo en H.264 con el submuestreo de croma elegido y
    lo devuelve en MP4 (y, si tiene audio, AAC).

    Mismo encoder y mismos ajustes en los tres modos (solo cambia el
    ``pix_fmt``: ``yuv444p``, ``yuv422p`` o ``yuv420p``), para poder
    comparar los tamaños. OJO: 4:4:4 y 4:2:2 usan los perfiles High 4:4:4
    Predictive y High 4:2:2 de H.264, que muchos navegadores no
    reproducen (VLC o ffplay sí).

    Args:
        file: Vídeo subido (como mucho 20 MB).
        mode: ``"4:4:4"``, ``"4:2:2"`` o ``"4:2:0"`` (otro valor -> 422).

    Returns:
        Response: El MP4 (``video/mp4``), con la misma resolución.

    Raises:
        HTTPException: 400 si el archivo está vacío o no es un vídeo; 500
            si ffmpeg falla (p. ej. tamaño impar en 4:2:0), no está
            instalado o el worker no responde.
    """
    # mode.value es el texto ("4:2:0"), que es lo que espera el service.
    return _procesar_video(
        file,
        lambda entrada, salida: change_video_chroma(entrada, salida,
                                                    mode.value),
        "cambiar el submuestreo de croma del vídeo",
    )


@router.post("/info", response_model=VideoInfoOut)
def info_video_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo a analizar (MP4, "
                                                 "MKV, MOV...).")],
) -> dict:
    """Lee el vídeo con ffprobe y devuelve sus datos principales en JSON.

    Contenedor (formato, duración, tamaño, bitrate total, número de
    pistas), la primera pista de vídeo (codec, profile, level, tamaño,
    fps, ``pix_fmt``, bitrate, fotogramas) y la primera de audio si hay
    (codec, frecuencia, canales, layout, bitrate). Lo que ffprobe no dé
    sale como ``null``.

    Args:
        file: Vídeo subido (como mucho 20 MB).

    Returns:
        dict: Los datos, con la forma de ``VideoInfoOut``.

    Raises:
        HTTPException: 400 si el archivo está vacío, ffprobe no lo puede
            leer, no tiene pista de vídeo (``/video/info``) o no tiene
            ninguna pista (``/video/tracks``); 500 si ffprobe no está
            instalado o el worker no responde.
    """
    return _analizar_con_ffprobe(file, get_video_info,
                                 "leer la información del vídeo")


@router.post("/bbb-container", response_class=Response,
             responses=RESPUESTA_MP4_CONTENEDOR)
def bbb_container_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo con audio (p. ej. "
                                                 "Big Buck Bunny completo, "
                                                 "como mucho 100 MB).")],
    start: Annotated[float, Form(ge=0, description="Segundo donde empieza "
                                                   "el recorte de 20 s.")] = 0,
) -> Response:
    """Recorta el vídeo a 20 s y lo empaqueta en un MP4 con 4 pistas.

    1. Vídeo: el original **sin recodificar** (``-c:v copy``). El corte
       empieza en el fotograma clave anterior a ``start``.
    2. Audio AAC **mono** (64 kb/s).
    3. Audio MP3 **estéreo** (96 kb/s, menos que el AAC original).
    4. Audio AC3 (Dolby Digital) estéreo (192 kb/s).

    Las tres pistas de audio salen del mismo audio original (el primero) y
    llevan título e idioma; la AAC es la de por defecto. Todo en un solo
    comando de ffmpeg (``services/video_container.py``).

    Args:
        file: Vídeo subido (como mucho 100 MB).
        start: Segundo de inicio (>= 0; por defecto 0). Si quedan menos
            de 20 s, el MP4 sale más corto.

    Returns:
        Response: El MP4 (``video/mp4``).

    Raises:
        HTTPException: 400 si el archivo está vacío, no es un vídeo, no
            tiene audio o ``start`` está fuera del vídeo; 500 si ffmpeg
            falla, no está instalado o el worker no responde.
    """
    datos = file.file.read()
    if not datos:
        raise HTTPException(status_code=400, detail="El archivo está vacío.")

    with ffmpeg_work_dir() as carpeta:
        # Nombres fijos, nunca el del cliente.
        entrada = carpeta / "entrada"
        salida = carpeta / "salida.mp4"
        entrada.write_bytes(datos)
        try:
            make_bbb_container(entrada, salida, start)
        except VideoIlegibleError:
            # ffprobe no puede leer el archivo -> culpa del archivo.
            raise HTTPException(
                status_code=400,
                detail="El archivo no es un vídeo válido o está corrupto.",
            )
        except SinPistaDeVideoError:
            raise HTTPException(
                status_code=400,
                detail="El archivo no tiene ninguna pista de vídeo.",
            )
        except SinPistaDeAudioError:
            raise HTTPException(
                status_code=400,
                detail="El vídeo no tiene audio: no hay nada que exportar "
                       "a AAC, MP3 y AC3.",
            )
        except InicioFueraDelVideoError as error:
            raise HTTPException(
                status_code=400,
                detail=f"El recorte no puede empezar ahí: {error}.",
            )
        except (FFmpegError, FileNotFoundError) as error:
            # Worker parado, ffmpeg sin instalar o ffmpeg falla al crear
            # el MP4 (el archivo sí era un vídeo) -> 500.
            raise _error_500(error, "crear el contenedor MP4")

        # Leer DENTRO del "with": al salir, la carpeta se borra.
        mp4 = salida.read_bytes()
    return Response(content=mp4, media_type="video/mp4")


@router.post("/tracks", response_model=VideoTracksOut)
def tracks_video_endpoint(
    file: Annotated[UploadFile, File(description="Archivo a analizar (MP4, "
                                                 "MKV, MOV...).")],
) -> dict:
    """Cuenta las pistas del archivo con ffprobe y dice el tipo y el
    códec de cada una.

    Devuelve ``total``, un resumen por tipo (``by_type``, p. ej.
    ``{"video": 1, "audio": 3}``) y la lista de pistas con ``index``,
    ``type``, ``codec``, ``codec_long_name`` y, si aplica, ``language``,
    ``title``, ``channels`` (audio) y ``width``/``height`` (vídeo). Lo que
    no aplica o ffprobe no da sale como ``null``.

    Args:
        file: Archivo subido (como mucho 100 MB).

    Returns:
        dict: Las pistas, con la forma de ``VideoTracksOut``.

    Raises:
        HTTPException: 400 si el archivo está vacío, ffprobe no lo puede
            leer o no tiene ninguna pista; 500 si ffprobe no está
            instalado o el worker no responde.
    """
    return _analizar_con_ffprobe(file, count_tracks,
                                 "contar las pistas del archivo")


@router.post("/motion-vectors", response_class=Response,
             responses=RESPUESTA_MP4_MOVIMIENTO)
def motion_vectors_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo H.264 (o MPEG-2, "
                                                 "MPEG-4 Part 2...), "
                                                 "p. ej. un recorte de "
                                                 "Big Buck Bunny.")],
) -> Response:
    """Dibuja sobre el vídeo sus macroblocks y sus vectores de movimiento
    y lo devuelve en MP4 (H.264, sin audio).

    Los vectores son los que guardó el encoder del vídeo original (el
    decoder los exporta y el filtro ``codecview`` los pinta); un bloque
    quieto sale como un punto. La rejilla es la de los macroblocks de
    16x16 que exporta el decoder de H.264 (no su partición interna).
    Con códecs que no exportan vectores (HEVC, VP9, AV1) sale solo el
    vídeo, sin flechas. Ver ``services/video_motion.py``.

    Args:
        file: Vídeo subido (como mucho 100 MB, pero tiene que procesarse
            en menos de 30 s. Medido en Docker a 320x180: 20 s de vídeo
            -> 2,7 s; Big Buck Bunny entero (10 min) -> timeout, 500).

    Returns:
        Response: El MP4 (``video/mp4``), del mismo tamaño que la entrada.

    Raises:
        HTTPException: 400 si el archivo está vacío o no es un vídeo; 500
            si ffmpeg falla, no está instalado o el worker no responde.
    """
    return _procesar_video(file, draw_motion_vectors,
                           "dibujar los vectores de movimiento")


@router.post("/histogram", response_class=Response,
             responses=RESPUESTA_MP4_HISTOGRAMA)
def histogram_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo del que dibujar "
                                                 "el histograma YUV (MP4, "
                                                 "MKV, MOV...).")],
) -> Response:
    """Devuelve un MP4 con el vídeo a la izquierda y, a la derecha, el
    histograma de cada fotograma: Y (luma) arriba, U (Cb) en medio y V
    (Cr) abajo (filtro ``histogram`` de ffmpeg).

    El vídeo se pasa siempre a YUV de 8 bits antes de medir, así que lo
    que se dibuja son Y, U y V aunque la entrada esté en RGB. Salida de
    tamaño fijo, 896x360 (vídeo escalado a 640x360 sin deformar + 256 de
    histograma). Ver ``services/video_histogram.py``.

    Args:
        file: Vídeo subido (como mucho 100 MB, pero tiene que procesarse
            en menos de 30 s).

    Returns:
        Response: El MP4 (``video/mp4``).

    Raises:
        HTTPException: 400 si el archivo está vacío o no es un vídeo; 500
            si ffmpeg falla, no está instalado o el worker no responde.
    """
    return _procesar_video(file, draw_yuv_histogram,
                           "dibujar el histograma YUV")


@router.post("/gop", response_model=VideoGopOut)
def gop_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo a analizar (MP4, "
                                                 "MKV, MOV...).")],
) -> dict:
    """Tipo (I / P / B) y tamaño de cada fotograma, y resumen del GOP.

    Devuelve ``sequence`` (un carácter por fotograma, en orden de
    presentación, p. ej. ``"IBBPBBP..."``), ``frames`` (``n``, ``type``,
    ``size`` en bytes, ``key_frame``, ``time`` en segundos) y ``summary``
    (número, tamaño medio y total de I, P y B; posiciones de los I y
    longitud de cada GOP). Ver ``services/video_gop.py``.

    Args:
        file: Vídeo subido (como mucho 100 MB).

    Returns:
        dict: Los datos, con la forma de ``VideoGopOut``.

    Raises:
        HTTPException: 400 si el archivo está vacío, ffprobe no lo puede
            leer o no tiene fotogramas de vídeo; 500 si ffprobe no está
            instalado o el worker no responde.
    """
    return _analizar_con_ffprobe(file, analyze_gop,
                                 "leer los fotogramas del vídeo")


@router.post("/gop-encode", response_class=Response,
             responses=RESPUESTA_MP4_GOP)
def gop_encode_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo a recodificar "
                                                 "(MP4, MKV, MOV...).")],
    g: Annotated[int, Form(ge=GOP_MIN, le=GOP_MAX,
                           description="Tamaño máximo del GOP en "
                                       "fotogramas: un I cada g "
                                       "(1..600).")],
    bf: Annotated[int, Form(ge=BF_MIN, le=BF_MAX,
                            description="Máximo de fotogramas B "
                                        "seguidos (0..16; 0 = sin B).")],
) -> Response:
    """Recodifica el vídeo con libx264 con GOP ``g`` y hasta ``bf``
    fotogramas B seguidos, y lo devuelve en MP4 (y, si tiene audio, AAC).

    Lleva ``-sc_threshold 0``: libx264 no mete I extra en los cambios de
    escena, así que los I salen solo cada ``g`` fotogramas. ``bf`` es un
    máximo: libx264 decide cuántos B pone en cada sitio.

    Args:
        file: Vídeo subido (como mucho 100 MB, pero tiene que
            recodificarse en menos de 30 s).
        g: GOP máximo, 1..600 (si no, 422).
        bf: B seguidos, 0..16 (si no, 422).

    Returns:
        Response: El MP4 (``video/mp4``).

    Raises:
        HTTPException: 400 si el archivo está vacío o no es un vídeo; 500
            si ffmpeg falla, no está instalado o el worker no responde.
    """
    return _procesar_video(
        file,
        lambda entrada, salida: encode_gop(entrada, salida, g, bf),
        "recodificar el vídeo con otro GOP",
    )


@router.post("/convert", response_class=Response,
             responses=RESPUESTA_CONVERTIDO)
def convert_video_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo a convertir "
                                                 "(MP4, MKV, MOV...).")],
    codec: Annotated[VideoCodec, Form(description="Códec de salida.")],
    bitrate: Annotated[int, Form(ge=BITRATE_MIN, le=BITRATE_MAX,
                                 description="Bitrate objetivo del vídeo "
                                             "en kb/s (50..8000).")
                       ] = BITRATE_POR_DEFECTO,
) -> Response:
    """Convierte el vídeo a VP8, VP9, H.265 o AV1 y lo devuelve en WebM
    (H.265: en MP4), con el audio en Opus (H.265: en AAC) si lo tiene.

    Args:
        file: Vídeo subido (como mucho 100 MB, pero tiene que codificarse
            en menos de 300 s).
        codec: ``vp8``, ``vp9``, ``h265`` o ``av1`` (si no, 422).
        bitrate: Bitrate objetivo, 50..8000 kb/s (si no, 422).

    Returns:
        Response: El vídeo (``video/webm`` o ``video/mp4``).

    Raises:
        HTTPException: 400 si el archivo está vacío o no es un vídeo; 500
            si ffmpeg falla, no está instalado o el worker no responde.
    """
    salida_de = CODECS[codec.value]
    return _procesar_video(
        file,
        lambda entrada, salida: convert_video(entrada, salida, codec.value,
                                              bitrate),
        f"convertir el vídeo a {salida_de.nombre}",
        extension=salida_de.extension,
        media_type=salida_de.media_type,
    )


@router.post("/ladder", response_class=Response, responses=RESPUESTA_LADDER)
def ladder_video_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo original (MP4, MKV, "
                                                 "MOV...), a ser posible en "
                                                 "1080p.")],
) -> Response:
    """Crea la encoding ladder del vídeo: 1080p, 720p, 480p y 360p en H.264,
    con los fotogramas I alineados cada 2 s, y la devuelve en un ZIP.

    No amplía: con un original en 720p salen 720p, 480p y 360p.

    Args:
        file: Vídeo subido (como mucho 100 MB, pero tiene que codificarse
            en menos de 300 s).

    Returns:
        Response: El ZIP (``application/zip``).

    Raises:
        HTTPException: 400 si el archivo está vacío o no es un vídeo; 500
            si ffmpeg falla, no está instalado o el worker no responde.
    """
    return _procesar_video(file, make_ladder_zip, "crear la ladder",
                           extension="zip", media_type="application/zip")


@router.post("/hls", response_model=StreamOut)
def hls_video_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo original (MP4, MKV, "
                                                 "MOV...), a ser posible en "
                                                 "1080p.")],
) -> dict:
    """Crea la encoding ladder, la empaqueta en HLS y la deja lista para
    verla en ``player_url``. Se conservan los 5 últimos streams.

    Args:
        file: Vídeo subido (como mucho 100 MB, pero tiene que codificarse
            en menos de 300 s).

    Returns:
        dict: El stream, con la forma de ``StreamOut``.

    Raises:
        HTTPException: 400 si el archivo está vacío o no es un vídeo; 500
            si ffmpeg falla, no está instalado o el worker no responde.
    """
    stream = con_datos(file.file.read(), make_stream, "crear el stream")
    return {**stream,
            "master_url": f"/streams/{stream['id']}/{MASTER}",
            "player_url": f"/player?id={stream['id']}"}


def _con_audio[T](usar: Callable[[Path], T]) -> Callable[[Path], T]:
    """Convierte en 400 los vídeos sin un audio que se pueda medir."""
    def comprobado(entrada: Path) -> T:
        try:
            return usar(entrada)
        except SinAudioError:
            raise HTTPException(status_code=400,
                                detail="El vídeo no tiene audio.")
        except SilencioError:
            raise HTTPException(
                status_code=400,
                detail="El audio es silencio o demasiado corto para medir "
                       "su volumen.")
    return comprobado


@router.post("/loudness", response_model=LoudnessOut)
def loudness_video_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo con audio.")],
) -> dict[str, float]:
    """Mide el volumen del primer audio: LUFS integrados, LRA y pico real.

    Mide los canales originales. ``/video/normalize`` parte de la mezcla a
    estéreo, así que con un 5.1 los números de partida son otros.

    Args:
        file: Vídeo subido (como mucho 100 MB).

    Returns:
        dict: Las medidas, con la forma de ``LoudnessOut``.

    Raises:
        HTTPException: 400 si el archivo está vacío, no es un vídeo, no
            tiene audio o es silencio; 500 si ffmpeg o el worker fallan.
    """
    volumen = con_datos(file.file.read(), _con_audio(measure_loudness),
                        "medir el volumen")
    return {"integrated_lufs": volumen.lufs, "range_lu": volumen.lra,
            "true_peak_dbtp": volumen.pico_dbtp}


@router.post("/normalize", response_class=Response,
             responses=RESPUESTA_NORMALIZADO)
def normalize_video_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo con audio.")],
    target_lufs: Annotated[float, Form(ge=LUFS_MIN, le=LUFS_MAX,
                                       description="LUFS integrados que se "
                                                   "quieren (-31..-9).")
                           ] = LUFS_STREAMING,
) -> Response:
    """Lleva el audio a ``target_lufs`` sin que el pico pase de -1 dBTP, y
    deja la imagen como está. El audio sale en estéreo.

    Con un golpe muy fuerte puede no llegar al objetivo sin pasarse de
    pico. Lo que mide el resultado va en las cabeceras ``X-Loudness-LUFS``
    y ``X-True-Peak-dBTP``.

    Args:
        file: Vídeo subido (como mucho 100 MB).
        target_lufs: Objetivo, -31..-9 (si no, 422).

    Returns:
        Response: El vídeo.

    Raises:
        HTTPException: Las mismas que ``/video/loudness``.
    """
    def usar(entrada: Path) -> Response:
        r = normalize_loudness(entrada, entrada.parent, target_lufs)
        return Response(
            content=r.ruta.read_bytes(), media_type=r.contenedor.media_type,
            headers={"X-Loudness-LUFS": str(r.volumen.lufs),
                     "X-True-Peak-dBTP": str(r.volumen.pico_dbtp)})

    return con_datos(file.file.read(), _con_audio(usar),
                     "normalizar el volumen")
