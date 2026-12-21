"""Cambiar la resolución de un vídeo con FFmpeg vía ``run_ffmpeg``. S2.

Dos funciones:

- :func:`comprobar_video`: decodifica el primer fotograma de vídeo y lo
  tira (``-f null -``). Si ffmpeg no puede, el archivo no es un vídeo o
  está corrupto: es culpa del cliente (400), no del servidor. Se hace con
  ``ffmpeg`` y no con ``ffprobe`` porque ``run_ffmpeg`` y el worker solo
  ejecutan ``ffmpeg`` (cómo usar ``ffprobe`` está sin decidir).
- :func:`resize_video`: re-codifica el vídeo a ``ancho x alto`` con el
  filtro ``scale`` y lo guarda en MP4 (H.264 + AAC), que se reproduce en
  casi cualquier sitio.

Decisiones:

- ``scale=W:H`` a secas: el vídeo sale EXACTAMENTE del tamaño pedido,
  aunque se deforme si la proporción no es la del original. Es lo que pide
  el enunciado (anchura y altura de salida).
- ``setsar=1``: píxeles cuadrados. Si no, ffmpeg ajusta la proporción de
  aspecto del píxel (SAR) para que el reproductor lo muestre con la
  proporción original y el cambio de tamaño "no se vería".
- ``-pix_fmt yuv420p``: croma 4:2:0, la que entienden todos los
  reproductores. Obliga a que ancho y alto sean pares (lo valida el
  router).
- ``-c:a aac``: el audio se re-codifica a AAC en vez de copiarlo, porque
  no todos los códecs de audio caben en un MP4.
- ``-movflags +faststart``: el índice (``moov``) va al principio, así el
  navegador puede empezar a reproducir antes de descargarlo entero.

Fuentes:
    - Filtro ``scale``: https://ffmpeg.org/ffmpeg-filters.html#scale-1
    - Filtro ``setsar``:
      https://ffmpeg.org/ffmpeg-filters.html#setdar_002c-setsar
    - Codificar en H.264 (libx264, ``yuv420p``, ``+faststart``):
      https://trac.ffmpeg.org/wiki/Encode/H.264
    - Formato de salida ``null`` (decodificar sin guardar nada):
      https://ffmpeg.org/ffmpeg-formats.html#null
    - ``-map`` y ``-frames``: https://ffmpeg.org/ffmpeg.html
"""

from pathlib import Path

from services.ffmpeg_runner import run_ffmpeg

__all__ = ["comprobar_video", "resize_video"]


def comprobar_video(input_path: str | Path) -> None:
    """Comprueba que ffmpeg puede decodificar un fotograma de vídeo.

    Ejecuta (en una sola línea)::

        ffmpeg -v error -i <input_path> -map 0:v:0 -frames:v 1 -f null -

    ``-map 0:v:0`` exige que haya al menos una pista de vídeo (un MP3, por
    ejemplo, falla aquí).

    Args:
        input_path: Ruta del archivo a comprobar.

    Raises:
        FFmpegError: Si no es un vídeo que ffmpeg sepa leer.
        FFmpegTimeoutError: (modo ``volume``) si el worker no responde.
        FileNotFoundError: (modo ``local``) si ffmpeg no está instalado.
    """
    args = ["-v", "error", "-i", str(input_path), "-map", "0:v:0",
            "-frames:v", "1", "-f", "null", "-"]
    run_ffmpeg(args, context=f"al comprobar el vídeo {input_path!s}")


def resize_video(input_path: str | Path, output_path: str | Path,
                 width: int, height: int) -> Path:
    """Cambia la resolución de un vídeo a ``width x height`` con FFmpeg.

    Ejecuta (en una sola línea)::

        ffmpeg -y -i <input_path> -vf scale=<width>:<height>,setsar=1
            -c:v libx264 -pix_fmt yuv420p -c:a aac -movflags +faststart
            <output_path>

    Args:
        input_path: Ruta del vídeo de entrada.
        output_path: Ruta del vídeo de salida (``.mp4``).
        width: Anchura de salida en píxeles (par).
        height: Altura de salida en píxeles (par).

    Returns:
        La ruta de salida como ``Path``.

    Raises:
        FFmpegError: Si ffmpeg devuelve un código distinto de 0.
        FFmpegTimeoutError: (modo ``volume``) si el worker no responde.
        FileNotFoundError: (modo ``local``) si ffmpeg no está instalado.
    """
    filtro = f"scale={width}:{height},setsar=1"
    args = ["-y", "-i", str(input_path), "-vf", filtro,
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-movflags", "+faststart", str(output_path)]
    run_ffmpeg(args, context=f"al redimensionar el vídeo {input_path!s} "
                             f"-> {output_path!s}")
    return Path(output_path)
