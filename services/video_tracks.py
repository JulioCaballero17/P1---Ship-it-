"""Contador de pistas de un archivo multimedia con ffprobe. S2, ex6.

Reutiliza :func:`services.video_info.probe` (ex4), que ejecuta::

    ffprobe -v error -print_format json -show_format -show_streams <entrada>

y de su JSON se queda solo con ``"streams"``: la lista de pistas
(*streams*) que hay dentro del contenedor. Por cada pista devuelve:

- ``index``: posición en el contenedor (0, 1, 2...), la que se usa en
  ``-map 0:N`` de ffmpeg.
- ``type``: ``codec_type`` de ffprobe (``video``, ``audio``, ``subtitle``,
  ``data`` o ``attachment``).
- ``codec`` y ``codec_long_name``: el códec con el que está comprimida.
- ``language`` y ``title``: de las etiquetas (``tags``) de la pista.
- ``channels`` (solo audio) y ``width``/``height`` (solo vídeo).

Y además ``total`` (número de pistas) y ``by_type`` (cuántas de cada
tipo, p. ej. ``{"video": 1, "audio": 3}``).

Dos detalles de las etiquetas:

- **Título**: en MKV ffprobe lo da como ``title``; en MP4, ffmpeg guarda
  ``-metadata:s:a:N title=...`` en la caja ``udta/name`` de la pista y
  ffprobe lo devuelve como ``name`` (ver el ex5). Por eso se mira
  ``title`` y, si no está, ``name``.
- **Idioma**: ``und`` (*undetermined*, ISO 639-2) significa "sin idioma";
  se devuelve como ``None``. Las claves de las etiquetas se comparan en
  minúsculas (algunos MKV las escriben en mayúsculas: ``LANGUAGE``).

Este módulo no sabe nada de HTTP: el 400/500 lo decide
``app/routers/video.py``.

Fuentes:
    - Documentación de ffprobe (``-show_streams``, ``-print_format``):
      https://ffmpeg.org/ffprobe.html
    - Streams y ``codec_type`` (``AVMediaType``):
      https://ffmpeg.org/doxygen/trunk/group__lavu__misc.html
    - Metadatos por pista (``-metadata:s``):
      https://ffmpeg.org/ffmpeg.html#Main-options
    - Códigos de idioma ISO 639-2 (``und``):
      https://www.loc.gov/standards/iso639-2/php/code_list.php
    - ``collections.Counter``:
      https://docs.python.org/3/library/collections.html#collections.Counter
"""

from collections import Counter
from pathlib import Path
from typing import Any

from services.video_info import a_int, probe, texto

# Idioma "sin determinar" de ISO 639-2: no dice nada, se devuelve None.
IDIOMA_DESCONOCIDO = "und"


class SinPistasError(ValueError):
    """ffprobe ha leído el archivo pero no tiene ninguna pista. El router
    lo convierte en un 400."""


def _etiquetas(stream: dict) -> dict[str, Any]:
    """Las etiquetas de la pista con las claves en minúsculas."""
    tags = stream.get("tags") or {}
    return {str(clave).lower(): valor for clave, valor in tags.items()}


def _pista(stream: dict) -> dict[str, Any]:
    """Resume una pista de ffprobe.

    Args:
        stream: Un elemento de ``"streams"`` del JSON de ffprobe.

    Returns:
        Un dict con la forma de ``TrackOut`` (``app/schemas.py``).
    """
    tags = _etiquetas(stream)
    idioma = texto(tags.get("language"))
    if idioma == IDIOMA_DESCONOCIDO:
        idioma = None
    tipo = texto(stream.get("codec_type"))
    return {
        "index": a_int(stream.get("index")),
        "type": tipo,
        "codec": texto(stream.get("codec_name")),
        "codec_long_name": texto(stream.get("codec_long_name")),
        "language": idioma,
        "title": texto(tags.get("title")) or texto(tags.get("name")),
        # Solo donde aplica: el audio no tiene ancho ni el vídeo canales.
        "channels": (a_int(stream.get("channels"))
                     if tipo == "audio" else None),
        "width": a_int(stream.get("width")) if tipo == "video" else None,
        "height": a_int(stream.get("height")) if tipo == "video" else None,
    }


def summarize_tracks(datos: dict[str, Any]) -> dict[str, Any]:
    """Cuenta y describe las pistas del JSON de ffprobe.

    Función pura (sin ffprobe): se puede probar con un JSON escrito a mano.

    Args:
        datos: El dict de :func:`services.video_info.probe`.

    Returns:
        ``{"total": N, "by_type": {...}, "tracks": [...]}`` (la forma de
        ``VideoTracksOut`` en ``app/schemas.py``).

    Raises:
        SinPistasError: Si no hay ninguna pista.
    """
    streams = datos.get("streams") or []
    if not streams:
        raise SinPistasError("el archivo no tiene ninguna pista")
    pistas = [_pista(stream) for stream in streams]
    # Counter cuenta cuántas veces sale cada tipo; si ffprobe no lo dice,
    # se cuenta como "unknown".
    por_tipo = Counter(pista["type"] or "unknown" for pista in pistas)
    return {"total": len(pistas), "by_type": dict(por_tipo),
            "tracks": pistas}


def count_tracks(input_path: str | Path) -> dict[str, Any]:
    """Ejecuta ffprobe sobre ``input_path`` y devuelve sus pistas.

    Args:
        input_path: Ruta del archivo (de ``ffmpeg_work_dir()``).

    Returns:
        El dict de :func:`summarize_tracks`.

    Raises:
        FFmpegError: Si ffprobe no puede leer el archivo.
        FFmpegTimeoutError: (modo ``volume``) si el worker no responde.
        FileNotFoundError: (modo ``local``) si ffprobe no está instalado.
        SinPistasError: Si el archivo no tiene ninguna pista.
    """
    return summarize_tracks(probe(input_path))
