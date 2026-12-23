"""Cambiar el submuestreo de croma de un vídeo con FFmpeg. S2, ex3.

La salida es SIEMPRE un MP4 con vídeo H.264 (``libx264``) en el formato de
píxel del modo pedido y, si la entrada tiene audio, el primer audio
recodificado a AAC:

======  ===========  =====================================================
Modo    ``pix_fmt``  Croma (U y V) respecto a la luma (Y)
======  ===========  =====================================================
4:4:4   yuv444p      resolución completa: 3 muestras por píxel
4:2:2   yuv422p      mitad de ancho, mismo alto: 2 muestras por píxel
4:2:0   yuv420p      mitad de ancho y de alto: 1,5 muestras por píxel
======  ===========  =====================================================

Los formatos son los mismos que en ``POST /image/chroma`` (P1, ex4), así
que se reutiliza su tabla :data:`services.chroma.PIX_FMTS`.

Comparación justa: en los tres modos el comando es IDÉNTICO salvo
``-pix_fmt``. Mismo encoder (``libx264``), mismo preset (``medium``) y
misma calidad (``-crf 23``, los valores por defecto de libx264, puestos a
mano para que se vea que son iguales). Así la diferencia de tamaño solo
viene del croma.

Perfiles de H.264: el perfil (qué herramientas puede usar el decodificador)
depende del croma. ``yuv420p`` -> High; ``yuv422p`` -> High 4:2:2;
``yuv444p`` -> High 4:4:4 Predictive. libx264 elige el perfil solo según
el ``pix_fmt``. Los dos últimos son perfiles "profesionales": la mayoría de
navegadores y móviles (que decodifican por hardware solo 4:2:0) NO los
reproducen. VLC o ffplay sí.

Tamaños impares: en 4:2:0 (y en 4:2:2 para el ancho) el croma va en
bloques de 2 píxeles, así que libx264 no codifica un vídeo de ancho o alto
impar en esos modos: ffmpeg falla y la API da 500. No se recorta ni se
escala para no tocar nada más que el croma (ver ``PROMPTS.md``, ex3,
Decisiones).

Este módulo no comprueba nada de HTTP: lo hace ``app/routers/video.py``.
Para saber si el archivo es un vídeo se usa ``check_video`` del ex2
(``services/video_resize.py``).

Fuentes:
    - Formatos de píxel y croma:
      https://trac.ffmpeg.org/wiki/Chroma%20Subsampling
    - Opción ``-pix_fmt``:
      https://ffmpeg.org/ffmpeg.html#Advanced-Video-options
    - Encoder ``libx264`` (``-crf``, ``-preset``, perfiles):
      https://trac.ffmpeg.org/wiki/Encode/H.264
    - Perfiles de H.264 (High 4:2:2, High 4:4:4 Predictive):
      https://en.wikipedia.org/wiki/Advanced_Video_Coding#Profiles
    - Submuestreo de croma: https://en.wikipedia.org/wiki/Chroma_subsampling
    - Opción ``-map`` (y el ``?``):
      https://ffmpeg.org/ffmpeg.html#Advanced-options
    - Encoder AAC nativo: https://trac.ffmpeg.org/wiki/Encode/AAC
"""

from pathlib import Path

from services.chroma import PIX_FMTS
from services.ffmpeg_runner import run_ffmpeg

# Ajustes de libx264, IGUALES en los tres modos (los de por defecto).
PRESET = "medium"
CRF = "23"


def change_video_chroma(input_path: str | Path, output_path: str | Path,
                        mode: str) -> Path:
    """Recodifica el vídeo en H.264 con el submuestreo de croma ``mode``.

    Ejecuta (en una sola línea)::

        ffmpeg -y -i <input_path> -map 0:v:0 -map 0:a:0?
            -c:v libx264 -preset medium -crf 23 -pix_fmt <pix_fmt>
            -c:a aac <output_path>

    Args:
        input_path: Ruta del vídeo de entrada (cualquier formato que lea
            ffmpeg).
        output_path: Ruta del MP4 de salida (la extensión ``.mp4`` hace
            que ffmpeg elija el contenedor MP4).
        mode: ``"4:4:4"``, ``"4:2:2"`` o ``"4:2:0"`` (claves de
            :data:`services.chroma.PIX_FMTS`).

    Returns:
        La ruta de salida como ``Path``.

    Raises:
        ValueError: Si ``mode`` no es uno de los tres modos (se comprueba
            antes de llamar a ffmpeg).
        FFmpegError: Si ffmpeg devuelve un código distinto de 0 (por
            ejemplo, un vídeo de tamaño impar en 4:2:0).
        FFmpegTimeoutError: (modo ``volume``) si el worker no responde a
            tiempo (es un ``FFmpegError``).
        FileNotFoundError: (modo ``local``) si ffmpeg no está instalado.
    """
    if mode not in PIX_FMTS:
        raise ValueError(
            f"modo de croma no válido: {mode!r} "
            f"(usa uno de {', '.join(PIX_FMTS)})"
        )
    pix_fmt = PIX_FMTS[mode]
    args = [
        "-y",                       # sobrescribir la salida si ya existe
        "-i", str(input_path),
        # El primer vídeo y, SI EXISTE, el primer audio (como en el ex2).
        "-map", "0:v:0",
        "-map", "0:a:0?",
        # Vídeo: H.264, mismos ajustes en los tres modos...
        "-c:v", "libx264",
        "-preset", PRESET,
        "-crf", CRF,
        # ...y lo ÚNICO que cambia: el submuestreo de croma. ffmpeg
        # convierte los fotogramas decodificados a este formato (swscale)
        # antes de dárselos a libx264, que elige el perfil según él.
        "-pix_fmt", pix_fmt,
        # Audio: AAC (128 kb/s por defecto); no influye en la comparación
        # porque es igual en los tres modos.
        "-c:a", "aac",
        str(output_path),
    ]
    run_ffmpeg(args, context=f"al cambiar el croma a {mode} ({pix_fmt}) "
                             f"{input_path!s} -> {output_path!s}")
    return Path(output_path)
