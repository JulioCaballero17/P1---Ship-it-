"""Información de un vídeo con ffprobe (salida JSON). S2, ex4.

Ejecuta (con :func:`services.ffmpeg_runner.run_ffprobe`)::

    ffprobe -v error -print_format json -show_format -show_streams <entrada>

y resume el JSON de ffprobe en un dict con lo más relevante:

- **Contenedor** (``format``): nombre del formato, duración, tamaño,
  bitrate total y número de pistas.
- **Vídeo** (la PRIMERA pista de vídeo): codec, profile, level, ancho,
  alto, fps, ``pix_fmt``, bitrate y número de fotogramas.
- **Audio** (la PRIMERA pista de audio, si hay): codec, frecuencia de
  muestreo, canales, layout y bitrate.

ffprobe escribe casi todos los números como TEXTO (``"duration":
"20.010667"``, ``"bit_rate": "656143"``) y omite los campos que no conoce
(p. ej. un MKV no guarda ``bit_rate`` ni ``nb_frames`` por pista). Aquí
se convierten a ``int``/``float`` y lo que falte (o valga ``"N/A"``) queda
como ``None`` (``null`` en el JSON de la API).

Los fps se calculan desde ``avg_frame_rate`` (fotogramas / duración, como
fracción: ``"24/1"``, ``"30000/1001"``), no desde ``r_frame_rate`` (la
"base" de tiempos más pequeña que representa bien todos los fotogramas;
en un vídeo de fps variable no es la media).

El ``level`` se devuelve tal cual lo da ffprobe: en H.264 es el nivel x10
(``13`` = nivel 1.3, ``31`` = 3.1). ffprobe pone ``-99`` cuando no lo sabe
(``FF_LEVEL_UNKNOWN``): eso se devuelve como ``None``.

Este módulo no sabe nada de HTTP: el 400/500 lo decide
``app/routers/video.py``.

Fuentes:
    - Documentación de ffprobe (``-print_format``/``-of``, ``-show_format``,
      ``-show_streams``, ``-v error``): https://ffmpeg.org/ffprobe.html
    - Wiki de FFmpeg, "FFprobe Tips":
      https://trac.ffmpeg.org/wiki/FFprobeTips
    - ``avg_frame_rate`` vs ``r_frame_rate`` (``AVStream`` de libavformat):
      https://ffmpeg.org/doxygen/trunk/structAVStream.html
    - ``FF_LEVEL_UNKNOWN`` (-99) y ``level`` en ``AVCodecParameters``:
      https://ffmpeg.org/doxygen/trunk/structAVCodecParameters.html
    - Perfiles y niveles de H.264:
      https://en.wikipedia.org/wiki/Advanced_Video_Coding#Profiles
      https://en.wikipedia.org/wiki/Advanced_Video_Coding#Levels
    - ``json``: https://docs.python.org/3/library/json.html
    - ``fractions.Fraction``:
      https://docs.python.org/3/library/fractions.html
"""

import json
from fractions import Fraction
from pathlib import Path
from typing import Any

from services.ffmpeg_runner import run_ffprobe

# Decimales de los fps (23.976 para 24000/1001) y de la duración.
DECIMALES_FPS = 3
DECIMALES_DURACION = 3
# Valor de "level" cuando ffprobe no lo sabe (FF_LEVEL_UNKNOWN).
NIVEL_DESCONOCIDO = -99


class SinPistaDeVideoError(ValueError):
    """ffprobe ha leído el archivo pero no tiene ninguna pista de vídeo
    (p. ej. un WAV o un MP3). El router lo convierte en un 400."""


def probe(input_path: str | Path) -> dict[str, Any]:
    """Ejecuta ffprobe y devuelve su JSON tal cual (como dict).

    Args:
        input_path: Ruta del archivo (de ``ffmpeg_work_dir()``).

    Returns:
        El JSON de ffprobe con las claves ``"streams"`` y ``"format"``.

    Raises:
        FFmpegError: Si ffprobe no puede leer el archivo (código != 0).
        FFmpegTimeoutError: (modo ``volume``) si el worker no responde.
        FileNotFoundError: (modo ``local``) si ffprobe no está instalado.
        json.JSONDecodeError: Si la salida no es JSON (no debería pasar).
    """
    args = [
        "-v", "error",              # solo errores en el stderr
        "-print_format", "json",    # salida en JSON (alias: -of json)
        "-show_format",             # el contenedor: "format": {...}
        "-show_streams",            # cada pista: "streams": [...]
        str(input_path),
    ]
    salida = run_ffprobe(args, context=f"al leer la información de "
                                       f"{input_path!s}")
    return json.loads(salida)


# a_int y texto son públicas (sin "_") porque también las usa
# services/video_tracks.py (ex6): así no se duplica la conversión de los
# valores de ffprobe.

def a_int(valor: Any) -> int | None:
    """``"656143"`` o ``656143`` -> ``656143``; falta o ``"N/A"`` -> None."""
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None


def _a_float(valor: Any, decimales: int) -> float | None:
    """``"20.010667"`` -> ``20.011`` (redondeado); falta -> None."""
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return None
    # NaN o infinito no se pueden poner en JSON.
    if numero != numero or numero in (float("inf"), float("-inf")):
        return None
    return round(numero, decimales)


def _fps(fraccion: Any) -> float | None:
    """``"24/1"`` -> 24.0; ``"30000/1001"`` -> 29.97; ``"0/0"`` -> None.

    ffprobe escribe ``"0/0"`` cuando no sabe los fps (p. ej. en el
    audio), y ``Fraction`` no acepta denominador 0.
    """
    try:
        valor = Fraction(str(fraccion))
    except (ValueError, ZeroDivisionError):
        return None
    if valor <= 0:
        return None
    return round(float(valor), DECIMALES_FPS)


def texto(valor: Any) -> str | None:
    """Un texto de ffprobe, o None si falta, está vacío o es ``"N/A"``."""
    if valor is None:
        return None
    cadena = str(valor)
    return None if cadena in ("", "N/A", "unknown") else cadena


def _primera(streams: list[dict], tipo: str) -> dict | None:
    """La primera pista de ``codec_type == tipo`` (o None)."""
    return next((s for s in streams if s.get("codec_type") == tipo), None)


def summarize(datos: dict[str, Any]) -> dict[str, Any]:
    """Resume el JSON de ffprobe en los campos que devuelve la API.

    Función pura (sin ffprobe): se puede probar con un JSON escrito a mano.

    Args:
        datos: El dict de :func:`probe` (``{"streams": [...],
            "format": {...}}``).

    Returns:
        Un dict con ``container``, ``video`` y ``audio`` (``None`` si no
        hay audio); la forma exacta es ``VideoInfoOut`` de
        ``app/schemas.py``.

    Raises:
        SinPistaDeVideoError: Si no hay ninguna pista de vídeo.
    """
    streams = datos.get("streams") or []
    formato = datos.get("format") or {}

    video = _primera(streams, "video")
    if video is None:
        raise SinPistaDeVideoError("el archivo no tiene ninguna pista de "
                                   "vídeo")
    audio = _primera(streams, "audio")

    nivel = a_int(video.get("level"))
    if nivel == NIVEL_DESCONOCIDO:
        nivel = None

    return {
        "container": {
            "format_name": texto(formato.get("format_name")),
            "format_long_name": texto(formato.get("format_long_name")),
            "duration_s": _a_float(formato.get("duration"),
                                   DECIMALES_DURACION),
            "size_bytes": a_int(formato.get("size")),
            "bit_rate": a_int(formato.get("bit_rate")),
            # Si el formato no lo dice, contamos las pistas nosotros.
            "nb_streams": a_int(formato.get("nb_streams", len(streams))),
        },
        "video": {
            "codec_name": texto(video.get("codec_name")),
            "codec_long_name": texto(video.get("codec_long_name")),
            "profile": texto(video.get("profile")),
            "level": nivel,
            "width": a_int(video.get("width")),
            "height": a_int(video.get("height")),
            "fps": _fps(video.get("avg_frame_rate")),
            "pix_fmt": texto(video.get("pix_fmt")),
            "bit_rate": a_int(video.get("bit_rate")),
            "nb_frames": a_int(video.get("nb_frames")),
        },
        "audio": None if audio is None else {
            "codec_name": texto(audio.get("codec_name")),
            "sample_rate": a_int(audio.get("sample_rate")),
            "channels": a_int(audio.get("channels")),
            "channel_layout": texto(audio.get("channel_layout")),
            "bit_rate": a_int(audio.get("bit_rate")),
        },
    }


def get_video_info(input_path: str | Path) -> dict[str, Any]:
    """Ejecuta ffprobe sobre ``input_path`` y devuelve el resumen.

    Args:
        input_path: Ruta del vídeo (de ``ffmpeg_work_dir()``).

    Returns:
        El dict de :func:`summarize`.

    Raises:
        FFmpegError: Si ffprobe no puede leer el archivo.
        FFmpegTimeoutError: (modo ``volume``) si el worker no responde.
        FileNotFoundError: (modo ``local``) si ffprobe no está instalado.
        SinPistaDeVideoError: Si el archivo no tiene pista de vídeo.
    """
    return summarize(probe(input_path))
