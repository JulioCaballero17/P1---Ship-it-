"""Router de imagen: ``POST /image/resize`` y ``POST /image/chroma``.

Los dos endpoints reciben una imagen subida (``multipart/form-data``), la
pasan por ffmpeg (a través de ``services/``) y devuelven un PNG.

Aquí NO hay comandos de ffmpeg: ``services/resize.py`` y
``services/chroma.py`` los montan y ejecutan. El router solo:

1. Lee y valida la subida (que sea una imagen de verdad) -> si no, 400.
2. Guarda la imagen en una carpeta temporal y llama al servicio.
3. Lee el PNG resultante y lo devuelve; si ffmpeg falla -> 500.

Ejercicio 5: la carpeta temporal la da ``ffmpeg_work_dir()`` de
``services/ffmpeg_runner.py``. En modo ``local`` es la del sistema (como en
el ex4); en modo ``volume`` (docker-compose) está dentro del volumen
compartido, porque si no el contenedor de FFmpeg no vería los archivos.
Los códigos de respuesta (200/400/422/500) y el PNG no cambian.

Fuentes:
    - Request Files (``UploadFile``, ``File``):
      https://fastapi.tiangolo.com/tutorial/request-files/
    - Request Forms (``Form``):
      https://fastapi.tiangolo.com/tutorial/request-forms/
    - Request Forms and Files (mezclar los dos):
      https://fastapi.tiangolo.com/tutorial/request-forms-and-files/
    - Custom Response (``Response``, ``FileResponse``, ``StreamingResponse``):
      https://fastapi.tiangolo.com/advanced/custom-response/
    - Documentar la respuesta como ``image/png`` en OpenAPI:
      https://fastapi.tiangolo.com/advanced/additional-responses/#additional-media-types-for-the-main-response
    - Handling Errors (``HTTPException``):
      https://fastapi.tiangolo.com/tutorial/handling-errors/
    - Bigger Applications (``APIRouter``):
      https://fastapi.tiangolo.com/tutorial/bigger-applications/
    - Enums en parámetros:
      https://fastapi.tiangolo.com/tutorial/path-params/#predefined-values
    - ``tempfile.TemporaryDirectory`` (modo local) y ``tempfile.mkdtemp``
      (modo volume), usados dentro de ``ffmpeg_work_dir``:
      https://docs.python.org/3/library/tempfile.html#tempfile.TemporaryDirectory
      https://docs.python.org/3/library/tempfile.html#tempfile.mkdtemp
    - Comprobar que un archivo es una imagen con Pillow (``Image.open`` +
      ``load``): https://pillow.readthedocs.io/en/stable/reference/Image.html
"""

from collections.abc import Callable
from io import BytesIO
from pathlib import Path
from typing import Annotated

from fastapi import (APIRouter, Depends, File, Form, HTTPException,
                     UploadFile)
from fastapi.responses import Response
from PIL import Image

from app.limites import comprobar_pixeles, limitar_concurrencia
from app.schemas import ChromaMode
from services.chroma import subsample_chroma
from services.ffmpeg_runner import FFmpegTimeoutError, ffmpeg_work_dir
from services.resize import FFmpegError, resize

# prefix="/image": las rutas quedan como /image/resize y /image/chroma.
# tags=["image"]: en /docs salen juntas bajo "image".
# Ejercicio 10 (AI_ATTACKS.md, A12): como mucho MAX_PESADAS peticiones
# de este router a la vez; las demás, 503 al momento (app/limites.py).
router = APIRouter(prefix="/image", tags=["image"],
                   dependencies=[Depends(limitar_concurrencia)])

# Para /docs y /openapi.json: la respuesta 200 es un PNG (no JSON). Así
# Swagger UI sabe que tiene que enseñar la imagen como preview.
RESPUESTA_PNG = {
    200: {
        "content": {"image/png": {}},
        "description": "La imagen procesada, en PNG.",
    },
}


def _leer_imagen(archivo: UploadFile) -> tuple[bytes, tuple[int, int]]:
    """Lee la subida y comprueba con Pillow que es una imagen válida.

    Se hace ANTES de llamar a ffmpeg: si el cliente sube un .txt o un JPEG
    roto, eso es culpa del cliente (400), no un fallo del servidor (500).

    Args:
        archivo: El archivo subido.

    Returns:
        Los bytes del archivo y su tamaño ``(ancho, alto)``.

    Raises:
        HTTPException: 400 si el archivo está vacío o Pillow no lo puede
            abrir/decodificar.
    """
    # archivo.file es el "archivo" de Python que hay debajo del UploadFile
    # (un SpooledTemporaryFile). Como los endpoints son "def" normales (no
    # "async def"), lo leemos con .read() síncrono; FastAPI ejecuta las
    # funciones "def" en un hilo aparte, así que no bloquea el servidor.
    datos = archivo.file.read()
    if not datos:
        raise HTTPException(status_code=400, detail="El archivo está vacío.")
    # Ejercicio 10 (AI_ATTACKS.md, A2/A3): antes de decodificar nada,
    # mirar en la cabecera cuántos píxeles tiene -> 413 si es una bomba.
    comprobar_pixeles(datos)
    try:
        # BytesIO convierte los bytes en un objeto tipo archivo, que es lo
        # que acepta Image.open. load() decodifica la imagen entera, así
        # que también detecta archivos cortados (no solo la cabecera).
        with Image.open(BytesIO(datos)) as img:
            img.load()
            tamano = img.size
    except (OSError, ValueError):
        # UnidentifiedImageError (no es una imagen) es un OSError, y un
        # archivo truncado también da OSError.
        raise HTTPException(
            status_code=400,
            detail="El archivo no es una imagen válida o está corrupto.",
        )
    return datos, tamano


def _procesar_con_ffmpeg(datos: bytes,
                         servicio: Callable[[Path, Path], Path]) -> bytes:
    """Guarda la imagen en una carpeta temporal, llama al servicio y
    devuelve los bytes del PNG que genera.

    Args:
        datos: Bytes de la imagen subida (ya validada).
        servicio: Función ``(entrada, salida) -> salida`` que ejecuta
            ffmpeg (por ejemplo ``resize`` con el factor ya fijado).

    Returns:
        Los bytes del PNG de salida.

    Raises:
        HTTPException: 500 si ffmpeg falla, no está instalado o (modo
            ``volume``) el worker del contenedor de FFmpeg no responde.
    """
    # ffmpeg_work_dir() da una carpeta nueva solo para esta petición y al
    # salir del "with" la borra con todo lo que tenga dentro, aunque haya
    # habido una excepción (también el HTTPException de abajo). Dónde la
    # crea depende del modo (ver services/ffmpeg_runner.py):
    #   - local:  en el temporal del sistema (/tmp, /var/folders/...).
    #   - volume: en $FFMPEG_SHARED_DIR/work/req-XXXX/, dentro del volumen
    #             compartido, para que el contenedor de FFmpeg la vea en la
    #             misma ruta.
    # Nunca dentro del repo.
    with ffmpeg_work_dir() as carpeta:
        # Nombres fijos: no usamos el nombre que manda el cliente.
        # ffmpeg detecta el formato de entrada mirando el contenido, así
        # que la entrada no necesita extensión; la salida sí (.png -> PNG).
        entrada = carpeta / "entrada"
        salida = carpeta / "salida.png"
        entrada.write_bytes(datos)
        try:
            servicio(entrada, salida)
        except FFmpegTimeoutError:
            # Va ANTES que FFmpegError porque es una subclase suya: si no,
            # el except de FFmpegError la capturaría primero.
            raise HTTPException(
                status_code=500,
                detail="El worker de ffmpeg no responde (timeout). "
                       "¿Está arrancado el contenedor de ffmpeg?",
            )
        except FFmpegError:
            raise HTTPException(
                status_code=500,
                detail="ffmpeg falló al procesar la imagen.",
            )
        except FileNotFoundError:
            # subprocess.run lanza esto si el ejecutable "ffmpeg" no existe.
            raise HTTPException(
                status_code=500,
                detail="ffmpeg no está instalado en la máquina donde corre "
                       "la API.",
            )
        # Leemos los bytes AQUÍ, dentro del "with", antes de que la carpeta
        # se borre. Si devolviéramos FileResponse(salida), el archivo se
        # leería después del return, cuando ya no existe.
        return salida.read_bytes()


@router.post("/resize", response_class=Response, responses=RESPUESTA_PNG)
def resize_image(
    file: Annotated[UploadFile, File(description="Imagen a redimensionar "
                                                 "(JPEG, PNG...).")],
    factor: Annotated[int, Form(ge=2, le=16,
                                description="Divisor del tamaño: 2 = mitad,"
                                            " 4 = cuarta parte... (2..16).")],
) -> Response:
    """Reduce la imagen ``factor`` veces en ancho y alto (ffmpeg, filtro
    ``scale=iw/N:ih/N``) y la devuelve en PNG.

    ``factor`` va como campo del formulario (``Form``), en el mismo cuerpo
    ``multipart/form-data`` que la imagen.

    Args:
        file: Imagen subida.
        factor: Divisor del tamaño (2..16; fuera de rango -> 422).

    Returns:
        Response: El PNG redimensionado (``image/png``).

    Raises:
        HTTPException: 400 si no es una imagen o es más pequeña que el
            factor (saldría de 0 píxeles); 500 si falla ffmpeg.
    """
    datos, (ancho, alto) = _leer_imagen(file)
    # Con una imagen de 3x3 y factor 4 saldría de 0x0 y ffmpeg fallaría:
    # es un error del cliente, así que 400 en vez de un 500.
    if ancho < factor or alto < factor:
        raise HTTPException(
            status_code=400,
            detail=f"La imagen ({ancho}x{alto}) es demasiado pequeña para "
                   f"reducirla {factor} veces.",
        )
    # lambda: "congela" el factor y deja una función (entrada, salida).
    png = _procesar_con_ffmpeg(
        datos, lambda entrada, salida: resize(entrada, salida, factor))
    # Response con los bytes en memoria: simple y sin archivos que limpiar.
    return Response(content=png, media_type="image/png")


@router.post("/chroma", response_class=Response, responses=RESPUESTA_PNG)
def chroma_image(
    file: Annotated[UploadFile, File(description="Imagen a submuestrear "
                                                 "(JPEG, PNG...).")],
    mode: Annotated[ChromaMode, Form(description="Submuestreo de croma: "
                                                 "4:4:4, 4:2:2 o 4:2:0.")],
) -> Response:
    """Pasa la imagen por YUV con el submuestreo de croma elegido y la
    devuelve en PNG (RGB) para poder verla.

    Args:
        file: Imagen subida.
        mode: ``"4:4:4"``, ``"4:2:2"`` o ``"4:2:0"`` (otro valor -> 422).

    Returns:
        Response: El PNG resultante (``image/png``), del mismo tamaño que
        la imagen subida.

    Raises:
        HTTPException: 400 si no es una imagen; 500 si falla ffmpeg.
    """
    datos, _ = _leer_imagen(file)
    # mode.value es el texto ("4:2:0"), que es lo que espera el servicio.
    png = _procesar_con_ffmpeg(
        datos,
        lambda entrada, salida: subsample_chroma(entrada, salida, mode.value))
    return Response(content=png, media_type="image/png")
