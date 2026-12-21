"""Cambiar la resolución de un vídeo con FFmpeg vía ``run_ffmpeg``.

A diferencia de ``services/resize.py`` (imágenes, divide entre un factor),
aquí se pide el tamaño de salida exacto: ``scale=<ancho>:<alto>``.

La salida es siempre MP4 con H.264 (``libx264``) y, si el vídeo tiene
audio, AAC. Decisiones:

- ``-map 0:v:0 -map 0:a:0?``: solo la primera pista de vídeo y (si existe,
  por eso el ``?``) la primera de audio. Así un MKV con subtítulos o pistas
  de datos no hace fallar al muxer de MP4.
- El audio se recodifica a AAC en vez de copiarlo (``-c:a copy``) porque
  no todos los códecs de audio caben en un MP4 (p. ej. PCM de un .mov).
- ``-pix_fmt yuv420p``: lo que reproduce cualquier navegador/reproductor.
  Con 4:2:0 el ancho y el alto tienen que ser PARES; eso lo comprueba el
  router antes de llamar aquí.
- ``-preset veryfast``: el worker tiene un timeout (``FFMPEG_TIMEOUT``) y
  1 CPU en el compose; preferimos tardar poco a comprimir un poco más.
- ``-movflags +faststart``: el índice del MP4 va al principio, así el
  vídeo se puede empezar a reproducir antes de descargarlo entero.

Fuentes:
    - Filtro ``scale``: https://ffmpeg.org/ffmpeg-filters.html#scale-1
    - ``-map`` (y el ``?`` de pista opcional):
      https://ffmpeg.org/ffmpeg.html#Advanced-options
    - H.264 con libx264 (preset, yuv420p, faststart):
      https://trac.ffmpeg.org/wiki/Encode/H.264
    - AAC: https://trac.ffmpeg.org/wiki/Encode/AAC
"""

from pathlib import Path

from services.ffmpeg_runner import FFmpegError, run_ffmpeg

__all__ = ["FFmpegError", "VideoInvalidoError", "resize_video"]

# Trozos del stderr de ffmpeg que significan "la ENTRADA no vale" (culpa
# del cliente), no "ffmpeg/el servidor ha fallado":
#   - "Invalid data found when processing input": no es un formato que
#     ffmpeg sepa leer (un .txt, un archivo cortado...).
#   - "matches no streams": el archivo se lee, pero no tiene pista de
#     vídeo (p. ej. un MP3), así que "-map 0:v:0" no encuentra nada.
MARCAS_ENTRADA_INVALIDA = (
    "Invalid data found when processing input",
    "matches no streams",
)


class VideoInvalidoError(FFmpegError):
    """ffmpeg no ha podido leer el vídeo de entrada (no es un vídeo o no
    tiene pista de vídeo). El router la convierte en un 400."""


def resize_video(input_path: str | Path, output_path: str | Path,
                 width: int, height: int) -> Path:
    """Reescala un vídeo a ``width`` x ``height`` y lo guarda en MP4.

    Ejecuta (en una sola línea)::

        ffmpeg -y -i <input_path> -map 0:v:0 -map 0:a:0?
            -vf scale=<width>:<height> -c:v libx264 -preset veryfast
            -pix_fmt yuv420p -c:a aac -movflags +faststart <output_path>

    Args:
        input_path: Ruta del vídeo de entrada (cualquier formato que lea
            ffmpeg).
        output_path: Ruta del MP4 de salida.
        width: Ancho de salida en píxeles (par).
        height: Alto de salida en píxeles (par).

    Returns:
        La ruta de salida como ``Path``.

    Raises:
        VideoInvalidoError: Si ffmpeg no puede leer la entrada o no tiene
            pista de vídeo.
        FFmpegError: Si ffmpeg falla por otro motivo.
        FFmpegTimeoutError: (modo ``volume``) si el worker no responde.
        FileNotFoundError: (modo ``local``) si ``ffmpeg`` no está instalado.
    """
    args = [
        "-y", "-i", str(input_path),
        "-map", "0:v:0", "-map", "0:a:0?",
        "-vf", f"scale={width}:{height}",
        "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-movflags", "+faststart",
        str(output_path),
    ]
    try:
        run_ffmpeg(args, context=f"al reescalar el vídeo {input_path!s} a "
                                 f"{width}x{height}")
    except FFmpegError as error:
        # FFmpegTimeoutError también es FFmpegError, pero su mensaje no
        # lleva stderr de ffmpeg, así que nunca coincide con las marcas.
        if any(marca in str(error) for marca in MARCAS_ENTRADA_INVALIDA):
            raise VideoInvalidoError(str(error)) from error
        raise
    return Path(output_path)
