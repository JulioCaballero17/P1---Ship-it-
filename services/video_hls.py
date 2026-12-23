"""Empaquetar la encoding ladder en HLS para verla en streaming. P2, ex5.

Cada stream es una carpeta con este contenido::

    <id>/
      master.m3u8            qué versiones hay, su bitrate y su resolución
      1080p/index.m3u8       los trozos de esa versión, en orden
      1080p/seg_000.ts ...   trozos de 2 s
      720p/ ...

El reproductor baja ``master.m3u8``, mide su conexión y en cada trozo
decide de qué versión lo pide. Puede cambiar porque todas tienen un
fotograma I en los mismos instantes (``SEGUNDOS_GOP`` de la ladder) y cada
trozo empieza en uno.

No se recodifica: la ladder la hace
:func:`services.video_ladder.encode_ladder` (ex4) y aquí solo se corta y se
cambia de contenedor (``-c copy``), que es casi instantáneo.

Trozos de 2 s: Apple recomienda 6. Más cortos, el cambio de calidad se nota
antes, a cambio de más peticiones. Para vídeos de prueba de 20 s, con 6
habría solo 4 trozos.

Los streams se guardan en la carpeta compartida (volumen ``shared-data`` en
Docker) y se conservan los ``MAX_STREAMS`` últimos.

Fuentes:
    - HLS (RFC 8216): https://www.rfc-editor.org/rfc/rfc8216
    - Muxer ``hls`` (``-var_stream_map``, ``-master_pl_name``):
      https://ffmpeg.org/ffmpeg-formats.html#hls-2
    - Recomendaciones de Apple:
      https://developer.apple.com/documentation/http-live-streaming/hls-authoring-specification-for-apple-devices
"""

import re
import shutil
import tempfile
import uuid
from pathlib import Path

from services.ffmpeg_runner import get_mode, get_shared_dir, run_ffmpeg
from services.video_info import get_video_info
from services.video_ladder import SEGUNDOS_GOP, Ladder, encode_ladder

MAX_STREAMS = 5
MASTER = "master.m3u8"
# Lo único que hay (y que se puede pedir) dentro de un stream.
ARCHIVO_VALIDO = re.compile(
    r"master\.m3u8|\d{1,4}p/(index\.m3u8|seg_\d{3,5}\.ts)")
ID_VALIDO = re.compile(r"[0-9a-f]{32}")


def get_streams_dir() -> Path:
    """Carpeta donde se guardan los streams: en el volumen compartido
    (modo ``volume``) o en la temporal del sistema (modo ``local``)."""
    if get_mode() == "volume":
        return get_shared_dir() / "streams"
    return Path(tempfile.gettempdir()) / "practice1-streams"


def list_streams() -> list[str]:
    """Ids de los streams terminados, el más nuevo primero."""
    carpeta = get_streams_dir()
    if not carpeta.is_dir():
        return []
    maestros = [d / MASTER for d in carpeta.iterdir()
                if ID_VALIDO.fullmatch(d.name) and (d / MASTER).is_file()]
    maestros.sort(key=lambda m: m.stat().st_mtime_ns, reverse=True)
    return [m.parent.name for m in maestros]


def find_stream_file(stream_id: str, ruta: str) -> Path | None:
    """Ruta en disco de un archivo de un stream, o ``None`` si no existe.

    Solo acepta los nombres que crea este módulo, así que no se puede
    salir de la carpeta con ``..``.
    """
    if not (ID_VALIDO.fullmatch(stream_id) and ARCHIVO_VALIDO.fullmatch(ruta)):
        return None
    archivo = get_streams_dir() / stream_id / ruta
    return archivo if archivo.is_file() else None


def package_hls(ladder: Ladder, videos_dir: Path, output_dir: Path) -> None:
    """Empaqueta en ``output_dir`` los vídeos de la ladder.

    Args:
        ladder: La ladder ya codificada (la que devuelve ``encode_ladder``).
        videos_dir: Carpeta donde están sus vídeos.
        output_dir: Carpeta del stream (tiene que existir).

    Raises:
        FFmpegError: Si ffmpeg falla (o el worker no responde).
        FileNotFoundError: (modo ``local``) si ffmpeg no está instalado.
    """
    rutas = [ladder.ruta(p, videos_dir) for p in ladder.peldanos]
    con_audio = get_video_info(rutas[0])["audio"] is not None
    args = ["-y"]
    for ruta in rutas:
        args += ["-i", str(ruta)]
    variantes = []
    for i, peldano in enumerate(ladder.peldanos):
        (output_dir / peldano.nombre).mkdir()
        args += ["-map", f"{i}:v:0"]
        if con_audio:
            args += ["-map", f"{i}:a:0"]
        pistas = f"v:{i},a:{i}" if con_audio else f"v:{i}"
        variantes.append(f"{pistas},name:{peldano.nombre}")
    args += [
        "-c", "copy",
        "-f", "hls",
        "-hls_time", str(SEGUNDOS_GOP),
        "-hls_playlist_type", "vod",
        # Cada trozo se puede decodificar solo: empieza en un I.
        "-hls_flags", "independent_segments",
        "-master_pl_name", MASTER,
        "-var_stream_map", " ".join(variantes),
        "-hls_segment_filename", str(output_dir / "%v" / "seg_%03d.ts"),
        str(output_dir / "%v" / "index.m3u8"),
    ]
    run_ffmpeg(args, context="al empaquetar en HLS")


def make_stream(input_path: str | Path) -> dict:
    """Crea la ladder del vídeo, la empaqueta y la guarda.

    Args:
        input_path: Ruta del vídeo de entrada, en su carpeta de trabajo.

    Returns:
        ``{"id": ..., "renditions": [{"name", "height", "target_kbps"}]}``.

    Raises:
        Las mismas excepciones que :func:`package_hls` y ``encode_ladder``.
    """
    entrada = Path(input_path)
    ladder = encode_ladder(entrada, entrada.parent)
    stream_id = uuid.uuid4().hex
    carpeta = get_streams_dir() / stream_id
    carpeta.mkdir(parents=True)
    try:
        package_hls(ladder, entrada.parent, carpeta)
    except BaseException:
        shutil.rmtree(carpeta, ignore_errors=True)
        raise
    for viejo in list_streams()[MAX_STREAMS:]:
        shutil.rmtree(get_streams_dir() / viejo, ignore_errors=True)
    return {"id": stream_id,
            "renditions": [{"name": p.nombre, "height": p.alto,
                            "target_kbps": p.kbps}
                           for p in ladder.peldanos]}
