"""Convertir un vídeo a VP8, VP9, H.265 o AV1 con FFmpeg. P2, ex2.

======  ==============  ==========  =======  ============================
Códec   Encoder         Contenedor  Audio    Velocidad
======  ==============  ==========  =======  ============================
vp8     ``libvpx``      WebM        Opus     ``good``, ``-cpu-used 2``
vp9     ``libvpx-vp9``  WebM        Opus     ``good``, ``-cpu-used 4``
h265    ``libx265``     MP4         AAC      ``-preset medium``
av1     ``libsvtav1``   WebM        Opus     ``-preset 8``
======  ==============  ==========  =======  ============================

Contenedor: WebM solo admite VP8, VP9 y AV1 con Vorbis u Opus, así que
H.265 va en MP4 con AAC. ``-tag:v hvc1`` es la etiqueta que piden QuickTime
y Safari (con ``hev1``, la de ffmpeg por defecto, no lo abren).

Bitrate: los cuatro códecs reciben el MISMO ``-b:v`` (una pasada). Así se
pueden comparar a igual bitrate (ex3). Es un objetivo, no un valor exacto:
en vídeos cortos el encoder se puede desviar.

Velocidad: medida con 1 CPU (como el contenedor de FFmpeg), 20 s sintéticos
de 320x180 a 500 kb/s: VP8 9,3 s, VP9 16,5 s, H.265 8,9 s, AV1 5,2 s. VP9
con ``-cpu-used 2`` tardaba 28,5 s. Desde el ex4 es un trabajo ``largo``
(300 s de espera al worker), así que también cabe un vídeo en 1080p.

Para que valga cualquier entrada (los dos primeros fallaban sin esto):

- Tamaño impar: libx265 no lo codifica en 4:2:0. ``crop`` quita como mucho
  1 píxel por lado (si ya es par, no hace nada).
- Audio 5.1: libopus rechaza el orden ``5.1(side)`` típico del AC3.
  ``-ac 2`` lo mezcla a estéreo.
- 10 bits, 4:2:2, RGB...: ``-pix_fmt yuv420p``, 4:2:0 de 8 bits.

Límite conocido: libsvtav1 no codifica vídeos de menos de 64 píxeles de
lado (ffmpeg falla y la API da 500).

Este módulo no sabe nada de HTTP: lo hace ``app/routers/video.py``.

Fuentes:
    - VP8: https://trac.ffmpeg.org/wiki/Encode/VP8
    - VP9: https://trac.ffmpeg.org/wiki/Encode/VP9
    - H.265 (y ``hvc1``): https://trac.ffmpeg.org/wiki/Encode/H.265
    - AV1 (SVT-AV1): https://trac.ffmpeg.org/wiki/Encode/AV1
    - Códecs que admite WebM: https://www.webmproject.org/docs/container/
    - Filtro ``crop``: https://ffmpeg.org/ffmpeg-filters.html#crop
"""

from dataclasses import dataclass
from pathlib import Path

from services.ffmpeg_runner import run_ffmpeg

# Quita la última columna o fila si el ancho o el alto son impares.
RECORTE_A_PAR = "crop=trunc(iw/2)*2:trunc(ih/2)*2"


@dataclass(frozen=True)
class Codec:
    """Cómo se codifica un códec de salida.

    Attributes:
        nombre: Nombre para personas (mensajes, tablas).
        video: Argumentos del encoder de vídeo, sin el bitrate.
        audio: Encoder de audio que admite el contenedor.
        extension: Extensión de la salida (elige el contenedor).
        media_type: Tipo MIME de la salida.
    """

    nombre: str
    video: tuple[str, ...]
    audio: str
    extension: str
    media_type: str


CODECS: dict[str, Codec] = {
    "vp8": Codec("VP8", ("-c:v", "libvpx", "-deadline", "good",
                         "-cpu-used", "2"),
                 "libopus", "webm", "video/webm"),
    "vp9": Codec("VP9", ("-c:v", "libvpx-vp9", "-deadline", "good",
                         "-cpu-used", "4", "-row-mt", "1"),
                 "libopus", "webm", "video/webm"),
    "h265": Codec("H.265", ("-c:v", "libx265", "-preset", "medium",
                            "-tag:v", "hvc1"),
                  "aac", "mp4", "video/mp4"),
    # lp=1: SVT-AV1 reparte el trabajo según los núcleos que VE, y en
    # Docker ve los de todo el ordenador aunque solo pueda usar 1 CPU. Con
    # lp=1 gasta menos memoria y no tarda más.
    "av1": Codec("AV1", ("-c:v", "libsvtav1", "-preset", "8",
                         "-svtav1-params", "lp=1"),
                 "libopus", "webm", "video/webm"),
}


def argumentos_codec(codec: Codec, bitrate_kbps: int) -> list[str]:
    """Argumentos de ffmpeg para codificar UNA salida con ``codec``: vídeo,
    bitrate, 4:2:0 de 8 bits y audio estéreo. Los comparten el conversor y
    la ladder (``services/video_ladder.py``)."""
    return [*codec.video, "-b:v", f"{bitrate_kbps}k",
            "-pix_fmt", "yuv420p", "-c:a", codec.audio, "-ac", "2"]


def convert_video(input_path: str | Path, output_path: str | Path,
                  codec: str, bitrate_kbps: int) -> Path:
    """Convierte el vídeo al códec pedido.

    Ejecuta (en una sola línea)::

        ffmpeg -y -i <input_path> -map 0:v:0 -map 0:a:0?
            -vf crop=trunc(iw/2)*2:trunc(ih/2)*2 <encoder> -b:v <N>k
            -pix_fmt yuv420p -c:a <audio> -ac 2 <output_path>

    Args:
        input_path: Ruta del vídeo de entrada (cualquier formato que lea
            ffmpeg).
        output_path: Ruta de salida, con la extensión del códec
            (:attr:`Codec.extension`).
        codec: Clave de :data:`CODECS`.
        bitrate_kbps: Bitrate objetivo del vídeo, en kb/s.

    Returns:
        La ruta de salida como ``Path``.

    Raises:
        ValueError: Si ``codec`` no está en :data:`CODECS` (se comprueba
            antes de llamar a ffmpeg).
        FFmpegError: Si ffmpeg devuelve un código distinto de 0.
        FFmpegTimeoutError: (modo ``volume``) si el worker no responde a
            tiempo (es un ``FFmpegError``).
        FileNotFoundError: (modo ``local``) si ffmpeg no está instalado.
    """
    if codec not in CODECS:
        raise ValueError(f"códec no válido: {codec!r} "
                         f"(usa uno de {', '.join(CODECS)})")
    elegido = CODECS[codec]
    args = [
        "-y",
        "-i", str(input_path),
        # El primer vídeo y, SI EXISTE, el primer audio.
        "-map", "0:v:0",
        "-map", "0:a:0?",
        "-vf", RECORTE_A_PAR,
        *argumentos_codec(elegido, bitrate_kbps),
        str(output_path),
    ]
    run_ffmpeg(args, context=f"al convertir a {elegido.nombre} "
                             f"{input_path!s} -> {output_path!s}",
               largo=True)
    return Path(output_path)
