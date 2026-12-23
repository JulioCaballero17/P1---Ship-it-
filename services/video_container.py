"""El contenedor de BBB: 1 vídeo + 3 audios en un solo MP4. S2, ex5.

Recorta el vídeo a 20 s (a partir de ``start``) y empaqueta en UN MP4:

====  =======  ================================================  =========
pista tipo     códec                                             bitrate
====  =======  ================================================  =========
0     vídeo    el H.264 original, **sin recodificar** (copia)    el mismo
1     audio    AAC, **mono** (``-ac 1``)                         64 kb/s
2     audio    MP3 (``libmp3lame``), **estéreo**                 96 kb/s
3     audio    AC-3 (Dolby Digital), estéreo                     192 kb/s
====  =======  ================================================  =========

Todo con **un solo comando** de ffmpeg::

    ffmpeg -y -ss <start> -i <entrada> -t 20
        -map 0:v:0 -map 0:a:0 -map 0:a:0 -map 0:a:0
        -c:v copy
        -c:a:0 aac        -ac:a:0 1 -b:a:0 64k
        -c:a:1 libmp3lame -ac:a:1 2 -b:a:1 96k
        -c:a:2 ac3        -ac:a:2 2 -b:a:2 192k
        -metadata:s:a:0 title=AAC mono -metadata:s:a:0 language=eng
        -metadata:s:a:1 title=MP3 estéreo 96 kb/s ...
        -metadata:s:a:2 title=AC3 estéreo 192 kb/s ...
        -disposition:a:0 default -disposition:a:1 0 -disposition:a:2 0
        <salida.mp4>

Cómo funciona:

- **Varios ``-map`` del mismo audio.** Cada ``-map`` crea UNA pista de
  salida. Mapear ``0:a:0`` tres veces crea tres pistas de audio a partir
  del mismo audio de entrada; ffmpeg lo decodifica una vez y lo manda a
  tres encoders distintos.
- **Opciones por pista** (``-c:a:N``, ``-b:a:N``, ``-ac:a:N``): el
  "stream specifier" ``a:N`` es "la N-ésima pista de audio DE SALIDA" (la
  1 es ``a:0``, porque la de vídeo no cuenta). ``-ac`` cambia el número
  de canales (2 -> 1 mezcla izquierda y derecha en mono).
- **``-c:v copy``**: los paquetes H.264 pasan tal cual, sin decodificar
  ni volver a codificar (cero pérdidas y casi instantáneo). Por eso el
  corte solo puede empezar en un fotograma clave (I): con ``-ss`` antes de
  ``-i`` ffmpeg salta al clave anterior a ``start``. En BBB hay uno cada
  0,5 s, así que un ``start`` entero es exacto.
- **``-t 20``** (después de ``-i``: opción de salida): 20 s de salida. Si
  desde ``start`` quedan menos de 20 s, sale más corto.
- **``-disposition``**: marca la pista AAC como la de por defecto (la que
  suena al abrir el vídeo) y las otras no; sin esto ffmpeg marca las tres.

MP4 puede llevar varias pistas de audio porque el **contenedor** no es el
**códec**: el MP4 (ISO BMFF) solo guarda pistas ("trak") con sus muestras
y sus tiempos; cada pista dice con qué códec está comprimida. Ver
``S2_RESULTS.md``.

Título de las pistas: en MP4, ffmpeg guarda ``title`` en la caja ``name``
de la pista (``ffprobe`` lo muestra como ``name``). Con títulos de 5 o más
letras, ffprobe avisa ``UDTA parsing failed retrying raw`` (primero lo lee
como texto 3GPP, falla, y lo relee en bruto): es un aviso del LECTOR, el
título se lee bien.

Este módulo no sabe nada de HTTP: el 400/500 lo decide
``app/routers/video.py``.

Fuentes:
    - ``-map`` y stream specifiers (``a:0``):
      https://ffmpeg.org/ffmpeg.html#Advanced-options
      https://ffmpeg.org/ffmpeg.html#Stream-specifiers
    - ``-c``, ``-b``, ``-ac``, ``-metadata``, ``-disposition``, ``-ss``,
      ``-t``: https://ffmpeg.org/ffmpeg.html#Main-options
    - Stream copy: https://ffmpeg.org/ffmpeg.html#Stream-copy
    - Recortar sin recodificar (fotogramas clave):
      https://trac.ffmpeg.org/wiki/Seeking
    - Encoders AAC, MP3 y AC-3:
      https://trac.ffmpeg.org/wiki/Encode/AAC
      https://trac.ffmpeg.org/wiki/Encode/MP3
      https://ffmpeg.org/ffmpeg-codecs.html#ac3-and-ac3_005ffixed
    - Opciones del muxer MP4 (títulos y metadatos):
      https://ffmpeg.org/ffmpeg-formats.html#mov_002c-mp4_002c-ismv
    - Códigos de idioma ISO 639-2:
      https://www.loc.gov/standards/iso639-2/php/code_list.php
"""

from pathlib import Path
from typing import Any

from services.ffmpeg_runner import (FFmpegError, FFmpegTimeoutError,
                                    run_ffmpeg)
from services.video_info import SinPistaDeVideoError, probe

# Duración fija del recorte (lo pide el enunciado: "a 20 seconds video").
DURACION_S = 20

# Idioma de las tres pistas de audio (ISO 639-2). BBB no tiene diálogos;
# "eng" es lo más simple y lo que entienden todos los reproductores.
IDIOMA = "eng"

# Las tres pistas de audio, en orden (a:0, a:1, a:2):
# (encoder, canales, bitrate, título).
PISTAS_AUDIO = [
    ("aac", 1, "64k", "AAC mono"),
    ("libmp3lame", 2, "96k", "MP3 estéreo 96 kb/s"),
    ("ac3", 2, "192k", "AC3 estéreo 192 kb/s"),
]


class VideoIlegibleError(ValueError):
    """ffprobe no ha podido leer el archivo: no es un vídeo o está
    corrupto. El router lo convierte en un 400 (en cambio, si falla el
    ffmpeg del final, el archivo sí era un vídeo: 500)."""


class SinPistaDeAudioError(ValueError):
    """El vídeo no tiene ninguna pista de audio: no hay nada que exportar
    a AAC, MP3 y AC3. El router lo convierte en un 400."""


class InicioFueraDelVideoError(ValueError):
    """``start`` es igual o mayor que la duración del vídeo: el recorte
    saldría vacío. El router lo convierte en un 400."""


def build_container_args(input_path: str | Path, output_path: str | Path,
                         start: float = 0) -> list[str]:
    """Monta los argumentos de ffmpeg (sin ``"ffmpeg"`` delante).

    Función pura: se puede probar sin ffmpeg.

    Args:
        input_path: Ruta del vídeo de entrada.
        output_path: Ruta del MP4 de salida (``.mp4`` -> muxer MP4).
        start: Segundo en el que empieza el recorte (>= 0).

    Returns:
        La lista de argumentos.
    """
    args = [
        "-y",                       # sobrescribir la salida si ya existe
        # -ss ANTES de -i: salta directamente (rápido) al fotograma clave
        # anterior a "start". Con 3 decimales: ffmpeg no entiende "1e-05".
        "-ss", f"{start:.3f}",
        "-i", str(input_path),
        # -t DESPUÉS de -i: duración de la SALIDA.
        "-t", str(DURACION_S),
        # 4 pistas: el primer vídeo y TRES veces el primer audio.
        "-map", "0:v:0",
        "-map", "0:a:0",
        "-map", "0:a:0",
        "-map", "0:a:0",
        # Vídeo: copiar los paquetes H.264 tal cual (sin recodificar).
        "-c:v", "copy",
    ]
    # Opciones de cada pista de audio de salida (a:0, a:1, a:2).
    for n, (encoder, canales, bitrate, titulo) in enumerate(PISTAS_AUDIO):
        args += [
            f"-c:a:{n}", encoder,
            f"-ac:a:{n}", str(canales),
            f"-b:a:{n}", bitrate,
            f"-metadata:s:a:{n}", f"title={titulo}",
            f"-metadata:s:a:{n}", f"language={IDIOMA}",
            # Solo la primera es la de "por defecto"; "0" quita la marca.
            f"-disposition:a:{n}", "default" if n == 0 else "0",
        ]
    args.append(str(output_path))
    return args


def _duracion(datos: dict[str, Any]) -> float | None:
    """La duración en segundos, o ``None`` si ffprobe no la sabe."""
    try:
        return float((datos.get("format") or {}).get("duration"))
    except (TypeError, ValueError):
        return None


def _comprobar_entrada(input_path: str | Path, start: float) -> None:
    """Lanza la excepción que toque si de este vídeo no se puede sacar el
    recorte (ver el ``Raises`` de :func:`make_bbb_container`)."""
    try:
        datos = probe(input_path)
    except FFmpegTimeoutError:
        raise                       # el worker no responde: no es culpa
    except FFmpegError as error:    # del archivo
        raise VideoIlegibleError("ffprobe no puede leer el archivo") \
            from error
    tipos = [s.get("codec_type") for s in datos.get("streams") or []]
    if "video" not in tipos:
        raise SinPistaDeVideoError("el archivo no tiene ninguna pista de "
                                   "vídeo")
    if "audio" not in tipos:
        raise SinPistaDeAudioError("el vídeo no tiene ninguna pista de "
                                   "audio")

    # Si ffprobe no sabe la duración, no se comprueba (ffmpeg lo intenta).
    duracion = _duracion(datos)
    if duracion is not None and start >= duracion:
        raise InicioFueraDelVideoError(
            f"start={start} s está fuera del vídeo (dura {duracion:.3f} s)")


def make_bbb_container(input_path: str | Path, output_path: str | Path,
                       start: float = 0) -> Path:
    """Comprueba el vídeo con ffprobe y crea el MP4 de 4 pistas.

    1. ffprobe (``services.video_info.probe``): ¿tiene vídeo? ¿y audio?
       ¿``start`` cae dentro del vídeo?
    2. ffmpeg con los argumentos de :func:`build_container_args`.

    Args:
        input_path: Ruta del vídeo (de ``ffmpeg_work_dir()``).
        output_path: Ruta del MP4 de salida.
        start: Segundo en el que empieza el recorte de 20 s (>= 0).

    Returns:
        La ruta de salida como ``Path``.

    Raises:
        VideoIlegibleError: Si ffprobe no puede leer el archivo (no es un
            vídeo o está corrupto).
        FFmpegError: Si ffmpeg falla al crear el MP4.
        FFmpegTimeoutError: (modo ``volume``) si el worker no responde.
        FileNotFoundError: (modo ``local``) si ffmpeg/ffprobe no está
            instalado.
        SinPistaDeVideoError: Si no tiene pista de vídeo.
        SinPistaDeAudioError: Si no tiene pista de audio.
        InicioFueraDelVideoError: Si ``start`` >= duración.
    """
    _comprobar_entrada(input_path, start)
    run_ffmpeg(build_container_args(input_path, output_path, start),
               context=f"al crear el contenedor {input_path!s} -> "
                       f"{output_path!s} (start={start})")
    return Path(output_path)
