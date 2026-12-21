"""Cambiar la resolución de un vídeo con FFmpeg vía ``run_ffmpeg``. S2, ex2.

La salida es SIEMPRE un MP4 de exactamente ``width`` x ``height`` píxeles,
con vídeo H.264 (``libx264``, ``yuv420p``) y, si la entrada tiene audio, el
primer audio recodificado a AAC.

Relación de aspecto: el filtro ``scale=W:H`` estira el vídeo a ese tamaño
EXACTO, sin recortar ni añadir bandas negras. Si la proporción pedida no es
la del original (por ejemplo 640x640 a partir de un 16:9), la imagen se
**deforma**: es lo que pide el ejercicio y está bien así. Para que esa
deformación se vea de verdad se añade ``setsar=1``: sin él, ``scale``
pondría un SAR (forma de cada píxel) no cuadrado para que el reproductor
lo volviera a mostrar con la proporción original, y el vídeo no se vería
del tamaño pedido.

Por qué hay que recodificar: con ``-c copy`` ffmpeg copia los paquetes
comprimidos tal cual, sin decodificarlos; los filtros (``-vf``) trabajan
sobre fotogramas decodificados, así que un cambio de resolución obliga a
decodificar, escalar y volver a codificar.

Por qué ancho y alto pares: en ``yuv420p`` el croma (U y V) tiene la mitad
de ancho y la mitad de alto que la luma (4:2:0, un valor de color para cada
bloque de 2x2 píxeles). Con un tamaño impar, ``libx264`` se niega a
codificar ("width not divisible by 2"). La API ya lo garantiza con
``multiple_of=2`` (422 si no).

Este módulo no comprueba nada de HTTP: lo hace ``app/routers/video.py``.

Fuentes:
    - Filtro ``scale``: https://ffmpeg.org/ffmpeg-filters.html#scale-1
    - Filtro ``setsar``:
      https://ffmpeg.org/ffmpeg-filters.html#setdar_002c-setsar
    - Opción ``-map`` (y el ``?`` para que sea opcional):
      https://ffmpeg.org/ffmpeg.html#Advanced-options
    - Stream copy y por qué no se puede filtrar:
      https://ffmpeg.org/ffmpeg.html#Stream-copy
    - Encoder ``libx264``: https://trac.ffmpeg.org/wiki/Encode/H.264
    - Encoder AAC nativo: https://trac.ffmpeg.org/wiki/Encode/AAC
    - Salida ``-f null``: https://ffmpeg.org/ffmpeg-formats.html#null
"""

from pathlib import Path

from services.ffmpeg_runner import run_ffmpeg


def check_video(input_path: str | Path) -> None:
    """Comprueba con ffmpeg que el archivo es un vídeo que se puede leer.

    Decodifica SOLO el primer fotograma del primer stream de vídeo y lo
    tira (``-f null -``). Es rápido y no escribe nada. Si el archivo no es
    un contenedor que ffmpeg entienda, o no tiene vídeo, ffmpeg termina con
    error. Se usa ffmpeg (no ffprobe) porque ``run_ffmpeg`` y el worker
    solo saben ejecutar ffmpeg.

    Ejecuta (en una sola línea)::

        ffmpeg -v error -i <input_path> -map 0:v:0 -frames:v 1 -f null -

    Args:
        input_path: Ruta del archivo subido.

    Raises:
        FFmpegError: Si no es un vídeo (o no tiene stream de vídeo). El
            router lo convierte en un 400.
        FFmpegTimeoutError: (modo ``volume``) si el worker no responde.
        FileNotFoundError: (modo ``local``) si ffmpeg no está instalado.
    """
    args = ["-v", "error", "-i", str(input_path),
            "-map", "0:v:0", "-frames:v", "1", "-f", "null", "-"]
    run_ffmpeg(args, context=f"al comprobar el vídeo {input_path!s}")


def resize_video(input_path: str | Path, output_path: str | Path,
                 width: int, height: int) -> Path:
    """Recodifica el vídeo a ``width`` x ``height`` en MP4 (H.264 + AAC).

    Ejecuta (en una sola línea)::

        ffmpeg -y -i <input_path> -map 0:v:0 -map 0:a:0?
            -vf scale=<width>:<height>,setsar=1
            -c:v libx264 -pix_fmt yuv420p -c:a aac <output_path>

    Si la proporción ``width:height`` no es la del original, el vídeo
    sale deformado (estirado o aplastado): ver el docstring del módulo.

    Args:
        input_path: Ruta del vídeo de entrada (cualquier formato que lea
            ffmpeg).
        output_path: Ruta del MP4 de salida (la extensión ``.mp4`` hace
            que ffmpeg elija el contenedor MP4).
        width: Ancho de salida en píxeles (par).
        height: Alto de salida en píxeles (par).

    Returns:
        La ruta de salida como ``Path``.

    Raises:
        FFmpegError: Si ffmpeg devuelve un código distinto de 0.
        FFmpegTimeoutError: (modo ``volume``) si el worker no responde a
            tiempo (es un ``FFmpegError``).
        FileNotFoundError: (modo ``local``) si ffmpeg no está instalado.
    """
    args = [
        "-y",                       # sobrescribir la salida si ya existe
        "-i", str(input_path),
        # Qué streams van a la salida: el primer vídeo y, SI EXISTE, el
        # primer audio (el "?" final lo hace opcional: sin audio no falla).
        # Así no se cuelan subtítulos ni datos que MP4 no admite.
        "-map", "0:v:0",
        "-map", "0:a:0?",
        # Escalar a W:H exactos y dejar los píxeles cuadrados (SAR 1:1).
        "-vf", f"scale={width}:{height},setsar=1",
        # Vídeo: H.264 con libx264 y croma 4:2:0 de 8 bits (el que reproduce
        # cualquier navegador o móvil). Calidad: la de libx264 por defecto
        # (CRF 23, preset medium).
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        # Audio: AAC (el encoder nativo de ffmpeg, 128 kb/s por defecto).
        "-c:a", "aac",
        str(output_path),
    ]
    run_ffmpeg(args, context=f"al cambiar la resolución {input_path!s} -> "
                             f"{output_path!s} ({width}x{height})")
    return Path(output_path)
