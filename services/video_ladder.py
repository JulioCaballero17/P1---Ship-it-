"""Encoding ladder: el mismo vídeo en varias resoluciones. P2, ex4.

======  ========  ==================  ============
Alto    Bitrate   Máximo (maxrate)    Búfer
======  ========  ==================  ============
1080p   4000 kb/s  4400 kb/s           8000 kb
720p    1800 kb/s  1980 kb/s           3600 kb
480p     800 kb/s   880 kb/s           1600 kb
360p     350 kb/s   385 kb/s            700 kb
======  ========  ==================  ============

Cada resolución está en un bitrate donde es la que más VMAF da (o empata).
La justificación, con medidas, está en ``P2/ex4/README.md``. Nunca se amplía:
los peldaños más altos que el original no se hacen.

Cómo está montado (composición, para no repetir código):

- Un :class:`Peldano` es una versión: alto y bitrate.
- Una :class:`Ladder` es un :class:`~services.video_convert.Codec` (el mismo
  tipo que usa ``/video/convert``) más una lista de peldaños.
- Los argumentos de cada salida salen de
  :func:`services.video_convert.argumentos_codec`, y el alto del original
  de :func:`services.video_info.get_video_info` (S2, ex4).

Todo va en UN comando: el vídeo se decodifica una vez y ``split`` reparte
los fotogramas entre los escalados.

Preparada para streaming (ex5): todas las versiones tienen un fotograma I
en los mismos instantes, cada ``SEGUNDOS_GOP``
(``-force_key_frames`` + ``-sc_threshold 0``), porque un reproductor solo
puede cambiar de calidad en un I.

Fuentes:
    - Ladder de referencia (H.264, 16:9):
      https://developer.apple.com/documentation/http-live-streaming/hls-authoring-specification-for-apple-devices
    - Varias salidas con ``split``:
      https://trac.ffmpeg.org/wiki/Creating%20multiple%20outputs
    - ``-maxrate`` y ``-bufsize``:
      https://trac.ffmpeg.org/wiki/Limiting%20the%20output%20bitrate
    - ``-force_key_frames``:
      https://ffmpeg.org/ffmpeg.html#Advanced-Video-options
"""

import json
import zipfile
from dataclasses import dataclass
from pathlib import Path

from services.ffmpeg_runner import run_ffmpeg
from services.video_convert import Codec, argumentos_codec
from services.video_info import get_video_info

SEGUNDOS_GOP = 2
MAXRATE = 1.1       # picos de hasta un 10 % sobre el bitrate medio
BUFSIZE = 2.0       # segundos de bitrate que puede acumular un pico

# H.264: es el códec que reproduce cualquier navegador, tele o móvil.
# -threads 2 por versión: x264 crea hilos según los núcleos que VE (en
# Docker, los de todo el ordenador) y cada hilo gasta memoria.
H264 = Codec("H.264", ("-c:v", "libx264", "-preset", "fast",
                       "-threads", "2"), "aac", "mp4", "video/mp4")


@dataclass(frozen=True)
class Peldano:
    """Una versión de la ladder: su alto en píxeles y su bitrate."""

    alto: int
    kbps: int

    @property
    def nombre(self) -> str:
        """Nombre corto, p. ej. ``720p``."""
        return f"{self.alto}p"


@dataclass(frozen=True)
class Ladder:
    """Un códec y sus peldaños, de mayor a menor."""

    codec: Codec
    peldanos: tuple[Peldano, ...]

    def para(self, alto: int) -> "Ladder":
        """La ladder sin los peldaños más altos que ``alto``.

        Si el original es más pequeño que todos, queda uno solo con su
        tamaño (redondeado a par) y el bitrate más bajo.
        """
        caben = tuple(p for p in self.peldanos if p.alto <= alto)
        if not caben:
            caben = (Peldano(alto // 2 * 2, self.peldanos[-1].kbps),)
        return Ladder(self.codec, caben)

    def argumentos(self, entrada: Path, carpeta: Path) -> list[str]:
        """El comando de ffmpeg (sin ``ffmpeg``) que crea todas las
        versiones en ``carpeta``."""
        n = len(self.peldanos)
        copias = "".join(f"[c{i}]" for i in range(n))
        # -2: el ancho que mantiene la proporción, redondeado a par.
        escalas = [f"[c{i}]scale=-2:{p.alto},setsar=1[v{i}]"
                   for i, p in enumerate(self.peldanos)]
        args = ["-y", "-i", str(entrada), "-filter_complex",
                ";".join([f"[0:v:0]split={n}{copias}", *escalas])]
        for i, p in enumerate(self.peldanos):
            args += [
                "-map", f"[v{i}]", "-map", "0:a:0?",
                *argumentos_codec(self.codec, p.kbps),
                "-maxrate", f"{round(p.kbps * MAXRATE)}k",
                "-bufsize", f"{round(p.kbps * BUFSIZE)}k",
                "-force_key_frames", f"expr:gte(t,n_forced*{SEGUNDOS_GOP})",
                "-sc_threshold", "0",
                str(self.ruta(p, carpeta)),
            ]
        return args

    def ruta(self, peldano: Peldano, carpeta: Path) -> Path:
        """Archivo de un peldaño, p. ej. ``carpeta/720p.mp4``."""
        return carpeta / f"{peldano.nombre}.{self.codec.extension}"


LADDER = Ladder(H264, (Peldano(1080, 4000), Peldano(720, 1800),
                       Peldano(480, 800), Peldano(360, 350)))


def encode_ladder(input_path: str | Path, output_dir: str | Path,
                  ladder: Ladder = LADDER) -> Ladder:
    """Codifica en ``output_dir`` los peldaños que caben en el original.

    Args:
        input_path: Ruta del vídeo de entrada.
        output_dir: Carpeta donde se escriben (tiene que existir).
        ladder: Ladder completa (por defecto, :data:`LADDER`).

    Returns:
        La ladder que se ha hecho, sin los peldaños que no caben.

    Raises:
        SinPistaDeVideoError: Si el archivo no tiene vídeo.
        FFmpegError: Si ffprobe o ffmpeg fallan.
        FFmpegTimeoutError: (modo ``volume``) si el worker no responde a
            tiempo (es un ``FFmpegError``).
        FileNotFoundError: (modo ``local``) si ffmpeg no está instalado.
    """
    alto = get_video_info(input_path)["video"]["height"]
    recortada = ladder.para(alto)
    run_ffmpeg(recortada.argumentos(Path(input_path), Path(output_dir)),
               context=f"al crear la ladder de {input_path!s}", largo=True)
    return recortada


def make_ladder_zip(input_path: str | Path, output_path: str | Path) -> Path:
    """Crea la ladder y la guarda en un ZIP, con un ``ladder.json`` que
    dice qué es cada archivo.

    Args:
        input_path: Ruta del vídeo de entrada.
        output_path: Ruta del ZIP. Los vídeos se crean en su carpeta.

    Returns:
        La ruta del ZIP como ``Path``.

    Raises:
        Las mismas excepciones que :func:`encode_ladder`.
    """
    salida = Path(output_path)
    ladder = encode_ladder(input_path, salida.parent)
    resumen = []
    # ZIP_STORED: el vídeo ya está comprimido, comprimirlo otra vez solo
    # gasta tiempo.
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_STORED) as archivo:
        for peldano in ladder.peldanos:
            ruta = ladder.ruta(peldano, salida.parent)
            archivo.write(ruta, ruta.name)
            resumen.append({"file": ruta.name, "height": peldano.alto,
                            "target_kbps": peldano.kbps,
                            "size_bytes": ruta.stat().st_size})
        archivo.writestr("ladder.json", json.dumps(
            {"codec": ladder.codec.nombre, "keyframe_seconds": SEGUNDOS_GOP,
             "renditions": resumen}, indent=2))
    return salida
