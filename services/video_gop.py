"""Explorador de GOP: tipo (I / P / B) y tamaño de cada fotograma, y
recodificar un vídeo con otro GOP. S2, ex9.

**Leer el GOP** (:func:`analyze_gop`). Ejecuta (con
:func:`services.ffmpeg_runner.run_ffprobe`)::

    ffprobe -v error -select_streams v:0 -show_frames
        -show_entries frame=pict_type,pkt_size,key_frame,
                            best_effort_timestamp_time
        -print_format json <entrada>

- ``-select_streams v:0``: solo la primera pista de vídeo (sin esto
  saldrían también los "fotogramas" de audio).
- ``-show_frames``: ffprobe DECODIFICA el vídeo y escribe una entrada por
  fotograma, en el orden en que se muestran (orden de presentación, no
  el de decodificación: un B sale entre los dos fotogramas que usa de
  referencia aunque en el archivo vaya después).
- ``-show_entries frame=...``: de cada fotograma solo estos campos:
  ``pict_type`` (``I``, ``P``, ``B``; ``?`` si el decoder no lo sabe),
  ``pkt_size`` (bytes del paquete comprimido que lo contiene, es decir,
  lo que ocupa ese fotograma en el archivo), ``key_frame`` (1 si se puede
  empezar a decodificar ahí) y ``best_effort_timestamp_time`` (el
  instante en segundos en que se muestra).

Con eso se monta la secuencia como texto (``"IPPPBBP..."``), la lista de
fotogramas y un resumen: cuántos hay de cada tipo y su tamaño medio,
las posiciones de los ``I`` y la longitud de cada GOP (de un ``I`` al
siguiente; el último, hasta el final del vídeo).

**Recodificar** (:func:`encode_gop`). Ejecuta::

    ffmpeg -y -i <entrada> -map 0:v:0 -map 0:a:0?
        -c:v libx264 -g <g> -bf <bf> -sc_threshold 0 -pix_fmt yuv420p
        -c:a aac <salida.mp4>

- ``-g``: tamaño MÁXIMO del GOP, en fotogramas: como mucho cada ``g``
  fotogramas hay un fotograma clave (IDR).
- ``-bf``: número MÁXIMO de fotogramas B seguidos. libx264 decide cuántos
  pone de verdad en cada sitio (``b-adapt``), así que puede haber menos.
  ``-bf 0`` = sin B.
- ``-sc_threshold 0``: desactiva la detección de cambios de escena. Por
  defecto (40) libx264 mete un I extra cuando la imagen cambia mucho
  (un corte de plano), aunque no toque por ``g``. Con 0 los I salen
  SOLO cada ``g`` fotogramas: el GOP es fijo y las combinaciones de
  ``g``/``bf`` se pueden comparar sin que los cortes de BBB lo enreden.

El resto como en el ex2: ``yuv420p`` y calidad por defecto de libx264
(CRF 23, preset medium), audio a AAC si lo hay.

Este módulo no sabe nada de HTTP: el 400/500 lo decide
``app/routers/video.py``.

Fuentes:
    - ffprobe (``-show_frames``, ``-show_entries``, ``-select_streams``):
      https://ffmpeg.org/ffprobe.html
    - Campos de un fotograma (``pict_type``, ``key_frame``,
      ``best_effort_timestamp``) en ``AVFrame``:
      https://ffmpeg.org/doxygen/trunk/structAVFrame.html
    - Opciones de codec ``-g``, ``-bf``, ``-sc_threshold``:
      https://ffmpeg.org/ffmpeg-codecs.html#Codec-Options
      https://ffmpeg.org/ffmpeg-codecs.html#libx264_002c-libx264rgb
    - Encoder ``libx264``: https://trac.ffmpeg.org/wiki/Encode/H.264
    - GOP y tipos de fotograma:
      https://en.wikipedia.org/wiki/Group_of_pictures
      https://en.wikipedia.org/wiki/Video_compression_picture_types
"""

import json
from pathlib import Path
from typing import Any

from services.ffmpeg_runner import run_ffmpeg, run_ffprobe
from services.video_info import a_int, texto

# Los tipos que se resumen. Otros (``?``, ``S``, ``SI``, ``SP``, ``BI``)
# salen en la secuencia y en la lista, pero no en el resumen.
TIPOS = ("I", "P", "B")
# Decimales del instante de cada fotograma y del tamaño medio.
DECIMALES_TIEMPO = 6
DECIMALES_MEDIA = 1


class SinFotogramasError(ValueError):
    """ffprobe ha leído el archivo pero no hay ningún fotograma de vídeo
    (p. ej. un MP3). El router lo convierte en un 400."""


def _tiempo(valor: Any) -> float | None:
    """``"0.041667"`` -> ``0.041667``; falta o ``"N/A"`` -> None."""
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return None
    if numero != numero or numero in (float("inf"), float("-inf")):
        return None
    return round(numero, DECIMALES_TIEMPO)


def _fotograma(n: int, frame: dict) -> dict[str, Any]:
    """Un fotograma de ffprobe con la forma de ``GopFrameOut``.

    Args:
        n: Posición del fotograma (0 = el primero).
        frame: Un elemento de ``"frames"`` del JSON de ffprobe.

    Returns:
        ``{"n", "type", "size", "key_frame", "time"}``.
    """
    return {
        "n": n,
        # Sin tipo -> "?" (lo mismo que escribe ffprobe cuando no lo sabe).
        "type": texto(frame.get("pict_type")) or "?",
        "size": a_int(frame.get("pkt_size")) or 0,
        "key_frame": a_int(frame.get("key_frame")) == 1,
        "time": _tiempo(frame.get("best_effort_timestamp_time")),
    }


def _longitudes_gop(posiciones_i: list[int], total: int) -> list[int]:
    """Longitud de cada GOP: de un I al siguiente y, el último, hasta el
    final. Lo que haya antes del primer I no cuenta como GOP.

    >>> _longitudes_gop([0, 12, 24], 30)
    [12, 12, 6]
    """
    finales = posiciones_i[1:] + [total]
    return [fin - inicio for inicio, fin in zip(posiciones_i, finales)]


def _resumen_tipo(fotogramas: list[dict[str, Any]],
                  tipo: str) -> dict[str, Any]:
    """Cuántos fotogramas hay de un tipo y cuánto ocupan."""
    tamanos = [f["size"] for f in fotogramas if f["type"] == tipo]
    total = sum(tamanos)
    media = round(total / len(tamanos), DECIMALES_MEDIA) if tamanos else None
    return {"count": len(tamanos), "avg_size": media, "total_size": total}


def summarize_gop(datos: dict[str, Any]) -> dict[str, Any]:
    """Resume el JSON de ``ffprobe -show_frames``.

    Función pura (sin ffprobe): se puede probar con un JSON escrito a mano.

    Args:
        datos: El JSON de ffprobe (``{"frames": [...]}``).

    Returns:
        ``{"sequence": "IPPB...", "frames": [...], "summary": {...}}`` (la
        forma de ``VideoGopOut`` en ``app/schemas.py``).

    Raises:
        SinFotogramasError: Si no hay ningún fotograma.
    """
    frames = datos.get("frames") or []
    if not frames:
        raise SinFotogramasError("el archivo no tiene fotogramas de vídeo")
    fotogramas = [_fotograma(n, f) for n, f in enumerate(frames)]

    posiciones_i = [f["n"] for f in fotogramas if f["type"] == "I"]
    return {
        # Un carácter por fotograma; los tipos de 2 letras (SI, SP, BI)
        # se quedan con la primera para que cada carácter sea 1 fotograma.
        "sequence": "".join(f["type"][0] for f in fotogramas),
        "frames": fotogramas,
        "summary": {
            "total_frames": len(fotogramas),
            "total_size": sum(f["size"] for f in fotogramas),
            "by_type": {tipo: _resumen_tipo(fotogramas, tipo)
                        for tipo in TIPOS},
            "i_positions": posiciones_i,
            "gop_lengths": _longitudes_gop(posiciones_i, len(fotogramas)),
        },
    }


def probe_frames(input_path: str | Path) -> dict[str, Any]:
    """Ejecuta ``ffprobe -show_frames`` y devuelve su JSON (como dict).

    Args:
        input_path: Ruta del archivo (de ``ffmpeg_work_dir()``).

    Returns:
        El JSON de ffprobe, con la clave ``"frames"``.

    Raises:
        FFmpegError: Si ffprobe no puede leer el archivo.
        FFmpegTimeoutError: (modo ``volume``) si el worker no responde.
        FileNotFoundError: (modo ``local``) si ffprobe no está instalado.
    """
    args = [
        "-v", "error",                  # solo errores en el stderr
        "-select_streams", "v:0",       # solo la primera pista de vídeo
        "-show_frames",                 # una entrada por fotograma
        "-show_entries",
        "frame=pict_type,pkt_size,key_frame,best_effort_timestamp_time",
        "-print_format", "json",
        str(input_path),
    ]
    salida = run_ffprobe(args, context=f"al leer los fotogramas de "
                                       f"{input_path!s}")
    return json.loads(salida)


def analyze_gop(input_path: str | Path) -> dict[str, Any]:
    """Tipo y tamaño de cada fotograma del vídeo, y resumen del GOP.

    Args:
        input_path: Ruta del vídeo (de ``ffmpeg_work_dir()``).

    Returns:
        El dict de :func:`summarize_gop`.

    Raises:
        FFmpegError: Si ffprobe no puede leer el archivo.
        FFmpegTimeoutError: (modo ``volume``) si el worker no responde.
        FileNotFoundError: (modo ``local``) si ffprobe no está instalado.
        SinFotogramasError: Si no tiene fotogramas de vídeo.
    """
    return summarize_gop(probe_frames(input_path))


def encode_gop(input_path: str | Path, output_path: str | Path,
               g: int, bf: int) -> Path:
    """Recodifica el vídeo con libx264, GOP de ``g`` fotogramas como
    mucho y hasta ``bf`` fotogramas B seguidos.

    Ejecuta (en una sola línea)::

        ffmpeg -y -i <input_path> -map 0:v:0 -map 0:a:0?
            -c:v libx264 -g <g> -bf <bf> -sc_threshold 0
            -pix_fmt yuv420p -c:a aac <output_path>

    Args:
        input_path: Ruta del vídeo de entrada.
        output_path: Ruta del MP4 de salida.
        g: Tamaño máximo del GOP (fotogramas entre dos I).
        bf: Máximo de fotogramas B consecutivos (0 = sin B).

    Returns:
        La ruta de salida como ``Path``.

    Raises:
        FFmpegError: Si ffmpeg devuelve un código distinto de 0.
        FFmpegTimeoutError: (modo ``volume``) si el worker no responde a
            tiempo (es un ``FFmpegError``).
        FileNotFoundError: (modo ``local``) si ffmpeg no está instalado.
    """
    args = [
        "-y",
        "-i", str(input_path),
        # El primer vídeo y, si existe, el primer audio (como en el ex2).
        "-map", "0:v:0",
        "-map", "0:a:0?",
        "-c:v", "libx264",
        "-g", str(g),                   # GOP máximo: un I cada g
        "-bf", str(bf),                 # hasta bf B seguidos
        # Sin I extra en los cambios de escena: I solo cada g fotogramas.
        "-sc_threshold", "0",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        str(output_path),
    ]
    run_ffmpeg(args, context=f"al recodificar con g={g} bf={bf} "
                             f"{input_path!s} -> {output_path!s}")
    return Path(output_path)
