"""Medir y normalizar el volumen de un vídeo (LUFS). P2, ex7.

Medidas (EBU R 128 / ITU-R BS.1770, filtro ``ebur128``):

- **LUFS integrados**: el volumen medio tal y como se percibe.
- **LRA** (LU): cuánto cambia el volumen a lo largo del vídeo.
- **Pico real** (dBTP): el máximo de la onda reconstruida, que puede quedar
  entre dos muestras y por encima de ellas.

Normalizar es llevar los LUFS a un objetivo (-14, el de las plataformas de
streaming) sin que el pico pase de ``PICO_MAXIMO``:

- Si con subir o bajar el volumen basta, solo se hace eso (``volume``). No
  toca la dinámica: es mover el fader.
- Si al subirlo se pasaría del pico, se añade un limitador (``alimiter``),
  que solo toca los momentos que se pasan.

Antes se usaba ``loudnorm`` en una pasada. Con un audio flojo y un golpe se
quedaba hasta 16 LU por debajo de lo pedido (lo vio la revisión de
CodeRabbit), y en dos pasadas fallaba con otros (``P2/ex7/README.md``).

Se mezcla a estéreo ANTES de medir y de normalizar. Al revés, con un 5.1,
sumar los canales después volvía a subir el pico hasta +1,4 dBTP.

La imagen no se recodifica (``-c:v copy``), así que el contenedor depende
del códec que traiga: ver :func:`contenedor_para`.

Se mide con ffprobe y no con ffmpeg porque es el único programa del que el
worker devuelve la salida (``services/ffmpeg_runner.py``). La fuente
``amovie`` de ``lavfi`` le deja pasar el audio por un filtro.

Fuentes:
    - ``ebur128``: https://ffmpeg.org/ffmpeg-filters.html#ebur128-1
    - ``alimiter``: https://ffmpeg.org/ffmpeg-filters.html#alimiter
    - ``amovie``: https://ffmpeg.org/ffmpeg-filters.html#movie-1
    - Escapar textos en un filtro:
      https://ffmpeg.org/ffmpeg-filters.html#Notes-on-filtergraph-escaping
    - EBU R 128: https://tech.ebu.ch/publications/r128
"""

import json
import math
from dataclasses import dataclass
from pathlib import Path

from services.ffmpeg_runner import run_ffmpeg, run_ffprobe
from services.video_info import get_video_info

LUFS_STREAMING = -14.0
PICO_MAXIMO = -1.0
# Al comprimir a AAC u Opus el pico sube unas décimas: se deja margen.
MARGEN_PICO = 0.5
# Lo que puede desviarse del objetivo (LU) y cuántas veces se intenta.
TOLERANCIA = 0.5
MAX_INTENTOS = 3
# Lo que da ebur128 si no hay nada por encima de su puerta de silencio.
LUFS_SILENCIO = -70.0
ESTEREO = "aformat=channel_layouts=stereo"


class SinAudioError(ValueError):
    """El vídeo no tiene pista de audio."""


class SilencioError(ValueError):
    """El audio es silencio, o dura demasiado poco para medirlo."""


@dataclass(frozen=True)
class Volumen:
    """Las tres medidas de un audio."""

    lufs: float
    lra: float
    pico_dbtp: float


@dataclass(frozen=True)
class Contenedor:
    """Dónde cabe la imagen sin recodificarla, y con qué audio."""

    extension: str
    media_type: str
    audio: str


@dataclass(frozen=True)
class Normalizado:
    """Un vídeo normalizado y lo que mide de verdad."""

    ruta: Path
    contenedor: Contenedor
    volumen: Volumen


MP4 = Contenedor("mp4", "video/mp4", "aac")
WEBM = Contenedor("webm", "video/webm", "libopus")
MKV = Contenedor("mkv", "video/x-matroska", "aac")
CONTENEDORES = {"h264": MP4, "hevc": MP4, "av1": MP4, "mpeg4": MP4,
                "vp8": WEBM, "vp9": WEBM}


def contenedor_para(codec: str | None) -> Contenedor:
    """El contenedor para una imagen en ``codec``. MKV admite casi todo,
    así que es el de los que no están en la tabla."""
    return CONTENEDORES.get(codec, MKV)


def _escapar(texto: str) -> str:
    """Prepara un texto para ser el valor de una opción de un filtro.

    Se escapa dos veces porque se lee dos veces: primero el grafo separa
    los filtros (``[],;``) y luego cada filtro separa sus opciones (``:``).
    """
    for especiales in ("\\':", "\\'[],;"):
        texto = "".join("\\" + c if c in especiales else c for c in texto)
    return texto


def measure_loudness(input_path: str | Path,
                     estereo: bool = False) -> Volumen:
    """Mide el primer audio del vídeo.

    Args:
        input_path: Ruta del vídeo.
        estereo: Si es ``True``, mide la mezcla a estéreo en vez de los
            canales originales.

    Returns:
        Las medidas.

    Raises:
        SinAudioError: Si no tiene audio.
        SilencioError: Si es silencio o dura menos de 0,4 s.
        FFmpegError: Si ffprobe falla (o el worker no responde).
        FileNotFoundError: (modo ``local``) si ffprobe no está instalado.
    """
    entrada = Path(input_path)
    if get_video_info(entrada)["audio"] is None:
        raise SinAudioError("el vídeo no tiene audio")
    # s=a:0, el primer audio: sin esto, amovie coge el que esté marcado
    # como predeterminado, que puede ser otro.
    filtros = [f"amovie={_escapar(entrada.as_posix())}:s={_escapar('a:0')}"]
    if estereo:
        filtros.append(ESTEREO)
    # ebur128 da las medidas cada 0,1 s y no cuenta el trozo final si no
    # llega: con 0,1 s de silencio detrás, un golpe al final sí cuenta.
    filtros += ["apad=pad_dur=0.1", "ebur128=metadata=1:peak=true"]
    claves = [f"lavfi.r128.{c}" for c in ("I", "LRA", "true_peak")]
    salida = run_ffprobe(
        ["-v", "error", "-f", "lavfi", "-i", ",".join(filtros),
         "-show_entries", f"frame_tags={','.join(claves)}",
         "-print_format", "json"],
        context=f"al medir el volumen de {entrada!s}", largo=True)
    # Cada bloque lleva la medida acumulada hasta ese momento: vale la
    # última. El bloque final puede venir sin medidas si está incompleto.
    medidas = [f["tags"] for f in json.loads(salida).get("frames", [])
               if claves[0] in f.get("tags", {})]
    if not medidas or float(medidas[-1][claves[0]]) <= LUFS_SILENCIO:
        raise SilencioError("el audio es silencio o demasiado corto")
    lufs, lra, pico = (float(medidas[-1][c]) for c in claves)
    return Volumen(round(lufs, 1), round(lra, 1),
                   round(20 * math.log10(pico), 1))


def filtro_para(volumen: Volumen, cambio: float,
                margen: float = MARGEN_PICO) -> str:
    """El filtro que sube ``cambio`` dB un audio que mide ``volumen``, con
    limitador solo si el pico no cabe. ``margen`` son los dB que se dejan
    por debajo de ``PICO_MAXIMO``."""
    filtro = f"{ESTEREO},volume={cambio:.2f}dB"
    techo = PICO_MAXIMO - margen
    if volumen.pico_dbtp + cambio <= techo:
        return filtro
    # El limitador mira muestras: a 192 kHz ve también los picos que quedan
    # entre dos. level=disabled: que no vuelva a subir el volumen él solo.
    limite = 10 ** (techo / 20)
    return (f"{filtro},aresample=192000,"
            f"alimiter=limit={limite:.4f}:level=disabled:latency=1,"
            "aresample=48000")


def normalize_loudness(input_path: str | Path, output_dir: str | Path,
                       objetivo: float = LUFS_STREAMING) -> Normalizado:
    """Lleva el audio a ``objetivo`` LUFS sin tocar la imagen.

    El limitador quita volumen al recortar los picos. Por eso se mide el
    resultado y, si no ha llegado, se repite con lo que falta. Si hay un
    golpe muy fuerte puede ser imposible llegar: se devuelve el intento más
    cercano, con sus medidas.

    Args:
        input_path: Ruta del vídeo.
        output_dir: Carpeta donde se escribe el resultado.
        objetivo: LUFS integrados que se quieren.

    Returns:
        El vídeo, su contenedor y cómo suena de verdad.

    Raises:
        Las mismas excepciones que :func:`measure_loudness`.
    """
    entrada = Path(input_path)
    volumen = measure_loudness(entrada, estereo=True)
    contenedor = contenedor_para(
        get_video_info(entrada)["video"]["codec_name"])
    cambio, margen = objetivo - volumen.lufs, MARGEN_PICO
    intentos = []
    for n in range(MAX_INTENTOS):
        salida = Path(output_dir) / f"normalizado{n}.{contenedor.extension}"
        run_ffmpeg(
            ["-y", "-i", str(entrada), "-map", "0:v:0", "-map", "0:a:0",
             "-c:v", "copy", "-af", filtro_para(volumen, cambio, margen),
             "-c:a", contenedor.audio, "-b:a", "192k", str(salida)],
            context=f"al normalizar el volumen de {entrada!s}", largo=True)
        final = measure_loudness(salida)
        intentos.append(Normalizado(salida, contenedor, final))
        falta = objetivo - final.lufs
        exceso = max(0.0, final.pico_dbtp - PICO_MAXIMO)
        if abs(falta) <= TOLERANCIA and not exceso:
            break
        cambio += falta
        if exceso:      # AAC ha subido el pico más de lo previsto
            margen += exceso + 0.1
    # Primero, que no se pase de pico; después, el más cercano.
    return min(intentos, key=lambda i: (
        max(0.0, i.volumen.pico_dbtp - PICO_MAXIMO),
        abs(objetivo - i.volumen.lufs)))
