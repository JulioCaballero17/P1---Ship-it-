"""Funciones de ayuda para los tests de los endpoints (ejercicio 7).

Van aquí y no en conftest.py porque conftest.py es para fixtures: pytest lo
carga él solo, y importarlo a mano desde un test ("from tests.conftest
import ...") lo cargaría dos veces.
Fuente (sección "conftest.py: sharing fixtures across multiple files"):
https://docs.pytest.org/en/stable/reference/fixtures.html
"""

import shutil
import subprocess
from io import BytesIO

import numpy as np
import pytest
from PIL import Image

from services.ffmpeg_runner import FFmpegError, ffmpeg_work_dir, run_ffmpeg
from services.video_histogram import ALTO_ESCALA, ALTO_GRAFICA, ANCHO_VIDEO


def imagen_a_bytes(img: Image.Image, formato: str = "PNG") -> bytes:
    """Guarda una imagen de Pillow en memoria y devuelve sus bytes, para
    subirla en un test como si fuera un archivo.

    Args:
        img: La imagen.
        formato: Formato de Pillow ("PNG" por defecto, sin pérdidas).

    Returns:
        Los bytes del archivo.
    """
    buffer = BytesIO()
    img.save(buffer, format=formato)
    return buffer.getvalue()


# --- Resultado falso de subprocess.run y tests que necesitan ffmpeg ---------

# Para saltarse un test si en esta máquina no hay ffmpeg (o ffprobe, que va
# en el mismo paquete): dentro del contenedor de la API no están.
hay_ffmpeg = pytest.mark.skipif(
    shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
    reason="ffmpeg/ffprobe no está instalado")


def proceso(returncode: int, stderr: str = "",
            stdout: str = "") -> subprocess.CompletedProcess:
    """Resultado falso de ``subprocess.run`` con el código indicado."""
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout=stdout, stderr=stderr)


# --- S2, ex2: vídeos sintéticos ---------------------------------------------
#
# Los tests NUNCA usan Big Buck Bunny: generan vídeos pequeños con las
# fuentes "lavfi" de ffmpeg (testsrc = carta de ajuste con un contador,
# sine = un pitido). Todo pasa por run_ffmpeg, así que funciona igual en
# local que dentro de "docker compose run api pytest" (allí la API no tiene
# ffmpeg y lo hace el worker, por eso las rutas salen de ffmpeg_work_dir).
# Fuentes:
#   - testsrc (fuentes de vídeo):
#     https://ffmpeg.org/ffmpeg-filters.html#Video-Sources
#   - sine: https://ffmpeg.org/ffmpeg-filters.html#sine
#   - lavfi: https://ffmpeg.org/ffmpeg-devices.html#lavfi


def generar_video(ancho: int = 64, alto: int = 48, segundos: int = 1,
                  audio: bool = True) -> bytes:
    """Genera un MP4 sintético (H.264 y, si ``audio``, AAC) y devuelve sus
    bytes.

    Args:
        ancho: Ancho en píxeles.
        alto: Alto en píxeles.
        segundos: Duración.
        audio: Si lleva una pista de audio (un seno de 440 Hz).

    Returns:
        Los bytes del MP4.
    """
    with ffmpeg_work_dir() as carpeta:
        salida = carpeta / "sintetico.mp4"
        args = ["-y", "-f", "lavfi", "-i",
                f"testsrc=size={ancho}x{alto}:rate=10:duration={segundos}"]
        if audio:
            args += ["-f", "lavfi", "-i",
                     f"sine=frequency=440:duration={segundos}"]
        args += ["-c:v", "libx264", "-pix_fmt", "yuv420p"]
        if audio:
            args += ["-c:a", "aac"]
        args.append(str(salida))
        run_ffmpeg(args, context="al generar el vídeo de test")
        return salida.read_bytes()


def tamano_del_video(mp4: bytes) -> tuple[int, int]:
    """Tamaño ``(ancho, alto)`` de un vídeo, sin ffprobe: ffmpeg saca el
    primer fotograma a PNG y Pillow lo mide.

    Args:
        mp4: Bytes del vídeo.

    Returns:
        ``(ancho, alto)`` en píxeles.
    """
    with ffmpeg_work_dir() as carpeta:
        entrada = carpeta / "video"
        fotograma = carpeta / "fotograma.png"
        entrada.write_bytes(mp4)
        run_ffmpeg(["-y", "-i", str(entrada), "-frames:v", "1",
                    str(fotograma)], context="al sacar un fotograma")
        with Image.open(fotograma) as img:
            return img.size


def tiene_audio(mp4: bytes) -> bool:
    """Dice si el vídeo tiene audio: ffmpeg falla si se le pide el primer
    stream de audio (``-map 0:a:0``, SIN ``?``) y no existe.

    Args:
        mp4: Bytes del vídeo.

    Returns:
        ``True`` si tiene al menos un stream de audio.
    """
    with ffmpeg_work_dir() as carpeta:
        entrada = carpeta / "video"
        entrada.write_bytes(mp4)
        try:
            run_ffmpeg(["-v", "error", "-i", str(entrada), "-map", "0:a:0",
                        "-f", "null", "-"], context="al buscar el audio")
        except FFmpegError:
            return False
        return True


# --- S2, ex3: croma de un vídeo ---------------------------------------------

def bytes_por_pixel(mp4: bytes) -> float:
    """Bytes por píxel del primer fotograma SIN comprimir, en el formato
    de píxel con el que está codificado el vídeo.

    ffmpeg decodifica 1 fotograma y lo guarda en crudo (``-f rawvideo``);
    sin ``-pix_fmt`` se queda en el formato del vídeo (yuv444p, yuv422p o
    yuv420p). Dividiendo su tamaño por ancho x alto salen 3, 2 o 1,5
    bytes por píxel. Así se sabe el croma sin ffprobe, y pasa por
    ``run_ffmpeg`` (funciona también con el worker de Docker).

    Args:
        mp4: Bytes del vídeo.

    Returns:
        Bytes por píxel (3.0 = 4:4:4, 2.0 = 4:2:2, 1.5 = 4:2:0).
    """
    ancho, alto = tamano_del_video(mp4)
    with ffmpeg_work_dir() as carpeta:
        entrada = carpeta / "video"
        crudo = carpeta / "fotograma.yuv"
        entrada.write_bytes(mp4)
        run_ffmpeg(["-y", "-i", str(entrada), "-frames:v", "1",
                    "-f", "rawvideo", str(crudo)],
                   context="al sacar un fotograma en crudo")
        return crudo.stat().st_size / (ancho * alto)


# --- S2, ex6: vídeo con varias pistas de audio ------------------------------

def generar_video_con_audios(audios: int = 2, segundos: int = 1) -> bytes:
    """Genera un MP4 sintético con 1 pista de vídeo (H.264, 32x24) y
    ``audios`` pistas de audio: la primera en AAC (seno de 440 Hz) y las
    demás en AC3 (senos de 880, 1320... Hz), cada una con su idioma.

    Cada audio es una entrada ``lavfi`` distinta y se mete con su propio
    ``-map``; ``-c:a:N`` elige el códec de la pista de audio N.

    Args:
        audios: Número de pistas de audio (>= 1).
        segundos: Duración.

    Returns:
        Los bytes del MP4.
    """
    idiomas = ["spa", "eng", "cat", "fra"]
    with ffmpeg_work_dir() as carpeta:
        salida = carpeta / "pistas.mp4"
        args = ["-y", "-f", "lavfi", "-i",
                f"testsrc=size=32x24:rate=10:duration={segundos}"]
        for n in range(audios):
            args += ["-f", "lavfi", "-i",
                     f"sine=frequency={440 * (n + 1)}:duration={segundos}"]
        args += ["-map", "0:v"]
        for n in range(audios):
            args += ["-map", f"{n + 1}:a"]
        args += ["-c:v", "libx264", "-pix_fmt", "yuv420p"]
        for n in range(audios):
            args += [f"-c:a:{n}", "aac" if n == 0 else "ac3",
                     f"-metadata:s:a:{n}",
                     f"language={idiomas[n % len(idiomas)]}"]
        args.append(str(salida))
        run_ffmpeg(args, context="al generar el vídeo de test con audios")
        return salida.read_bytes()


# --- S2, ex7: vídeo con movimiento -----------------------------------------

def generar_video_con_movimiento(segundos: int = 1) -> bytes:
    """Genera un MP4 sintético (H.264 Constrained Baseline, como Big Buck
    Bunny, 160x96, 24 fps) con un fondo gris QUIETO y un cuadrado de
    ``testsrc`` de 32x32 que se mueve hacia la derecha a 48 px/s (2 px por
    fotograma). Así hay vectores de movimiento en el cuadrado y vectores
    cero en el fondo.

    Args:
        segundos: Duración.

    Returns:
        Los bytes del MP4.
    """
    with ffmpeg_work_dir() as carpeta:
        salida = carpeta / "movimiento.mp4"
        args = ["-y",
                "-f", "lavfi", "-i",
                f"color=c=gray:size=160x96:rate=24:duration={segundos}",
                "-f", "lavfi", "-i",
                f"testsrc=size=32x32:rate=24:duration={segundos}",
                # overlay: el cuadrado en x = 8 + 48*t, y = 32.
                "-filter_complex", "[0][1]overlay=x='8+48*t':y=32",
                "-c:v", "libx264", "-profile:v", "baseline",
                "-pix_fmt", "yuv420p", str(salida)]
        run_ffmpeg(args, context="al generar el vídeo de test con "
                                 "movimiento")
        return salida.read_bytes()


def fotograma_gris(mp4: bytes, numero: int) -> np.ndarray:
    """El fotograma ``numero`` (0 = el primero) en escala de grises, como
    matriz de numpy, sacado con ffmpeg en crudo (``-pix_fmt gray``).

    Args:
        mp4: Bytes del vídeo.
        numero: Índice del fotograma.

    Returns:
        Matriz ``alto x ancho`` de ``uint8``.
    """
    ancho, alto = tamano_del_video(mp4)
    with ffmpeg_work_dir() as carpeta:
        entrada = carpeta / "video"
        crudo = carpeta / "fotograma.gray"
        entrada.write_bytes(mp4)
        run_ffmpeg(["-y", "-i", str(entrada),
                    "-vf", f"select=eq(n\\,{numero})", "-frames:v", "1",
                    "-pix_fmt", "gray", "-f", "rawvideo", str(crudo)],
                   context="al sacar un fotograma en gris")
        datos = np.frombuffer(crudo.read_bytes(), dtype=np.uint8)
    return datos.reshape(alto, ancho)


# --- S2, ex8: vídeo de un solo color e histograma -------------------------

def generar_video_de_color(color: str = "red", ancho: int = 64,
                           alto: int = 48, codec: str = "libx264",
                           pix_fmt: str = "yuv420p",
                           extension: str = "mp4") -> bytes:
    """Genera un vídeo de 1 s de un solo color (fuente ``color``), con el
    códec y el formato de píxel pedidos. Un color plano da un histograma
    con UN pico por componente, fácil de comprobar.

    Para un vídeo en RGB: ``codec="ffv1", pix_fmt="gbrp",
    extension="mkv"`` (FFV1 sin pérdidas, planos G, B, R).

    Args:
        color: Nombre o ``#RRGGBB`` de ffmpeg.
        ancho: Ancho en píxeles.
        alto: Alto en píxeles.
        codec: Encoder de vídeo.
        pix_fmt: Formato de píxel.
        extension: Extensión de la salida (elige el contenedor).

    Returns:
        Los bytes del vídeo.
    """
    with ffmpeg_work_dir() as carpeta:
        salida = carpeta / f"color.{extension}"
        run_ffmpeg(["-y", "-f", "lavfi", "-i",
                    f"color=c={color}:size={ancho}x{alto}:rate=10:"
                    "duration=1",
                    "-c:v", codec, "-pix_fmt", pix_fmt, str(salida)],
                   context="al generar el vídeo de test de un color")
        return salida.read_bytes()


# Rojo puro en YUV (BT.601, rango limitado, como convierte ffmpeg).
# Fuente: https://en.wikipedia.org/wiki/YCbCr#ITU-R_BT.601_conversion
ROJO_YUV = (81, 90, 240)


def picos_yuv(mp4: bytes) -> list[int]:
    """Columna más alta de cada una de las 3 gráficas (Y, U, V) del
    primer fotograma: el valor (0..255) más frecuente de cada componente.

    El histograma ocupa las columnas ``ANCHO_VIDEO..ANCHO_VIDEO+255``; la
    gráfica k va de la fila ``k*(108+12)`` a ``k*(108+12)+107`` (debajo
    está su barra de escala, que no se mira).

    Args:
        mp4: Bytes del vídeo que devuelve ``draw_yuv_histogram``.

    Returns:
        ``[pico_Y, pico_U, pico_V]``.
    """
    gris = fotograma_gris(mp4, 0).astype(float)
    histograma = gris[:, ANCHO_VIDEO:ANCHO_VIDEO + 256]
    resultado = []
    for k in range(3):
        inicio = k * (ALTO_GRAFICA + ALTO_ESCALA)
        grafica = histograma[inicio:inicio + ALTO_GRAFICA]
        resultado.append(int(grafica.mean(axis=0).argmax()))
    return resultado


def cerca(obtenido: list[int], esperado: tuple[int, ...],
          margen: int = 3) -> bool:
    """Cada valor a como mucho ``margen`` del esperado (x264 y el
    redondeo de la conversión pueden mover el pico 1-2 valores)."""
    return all(abs(o - e) <= margen for o, e in zip(obtenido, esperado))
