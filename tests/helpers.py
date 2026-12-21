"""Funciones de ayuda para los tests de los endpoints (ejercicio 7).

Van aquí y no en conftest.py porque conftest.py es para fixtures: pytest lo
carga él solo, y importarlo a mano desde un test ("from tests.conftest
import ...") lo cargaría dos veces.
Fuente (sección "conftest.py: sharing fixtures across multiple files"):
https://docs.pytest.org/en/stable/reference/fixtures.html
"""

from io import BytesIO

from PIL import Image

from services.ffmpeg_runner import (FFmpegError, ffmpeg_work_dir,
                                    run_ffmpeg)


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


def video_sintetico(ancho: int = 64, alto: int = 48,
                    segundos: int = 1) -> bytes:
    """Genera un MP4 pequeño (``testsrc`` + tono ``sine``) con ffmpeg y
    devuelve sus bytes (S2).

    Va por ``run_ffmpeg`` y ``ffmpeg_work_dir``, no por ``subprocess``: así
    también funciona dentro de ``docker compose run api pytest``, donde la
    API no tiene ffmpeg y lo ejecuta el contenedor de FFmpeg.
    Fuentes ``testsrc`` y ``sine``: https://ffmpeg.org/ffmpeg-filters.html

    Args:
        ancho: Anchura del vídeo en píxeles (par).
        alto: Altura del vídeo en píxeles (par).
        segundos: Duración.

    Returns:
        Los bytes del MP4 (H.264 + AAC).
    """
    with ffmpeg_work_dir() as carpeta:
        salida = carpeta / "sintetico.mp4"
        run_ffmpeg(["-y",
                    "-f", "lavfi", "-i",
                    f"testsrc=size={ancho}x{alto}:rate=10:"
                    f"duration={segundos}",
                    "-f", "lavfi", "-i",
                    f"sine=frequency=440:duration={segundos}",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-shortest", str(salida)],
                   context="al generar el vídeo sintético de los tests")
        return salida.read_bytes()


def primer_fotograma(video: bytes) -> Image.Image:
    """Saca el primer fotograma de un vídeo como imagen de Pillow (S2).

    Sirve para medir la resolución de un vídeo sin ``ffprobe``.

    Args:
        video: Bytes del vídeo.

    Returns:
        El primer fotograma (ya cargado en memoria).
    """
    with ffmpeg_work_dir() as carpeta:
        entrada = carpeta / "video"
        salida = carpeta / "fotograma.png"
        entrada.write_bytes(video)
        run_ffmpeg(["-y", "-i", str(entrada), "-frames:v", "1",
                    str(salida)],
                   context="al sacar el primer fotograma en los tests")
        with Image.open(salida) as img:
            img.load()
            return img.copy()


def tiene_audio(video: bytes) -> bool:
    """Dice si el vídeo tiene al menos una pista de audio (S2).

    ``-map 0:a:0`` hace fallar a ffmpeg si no hay ninguna.

    Args:
        video: Bytes del vídeo.

    Returns:
        ``True`` si ffmpeg encuentra una pista de audio.
    """
    with ffmpeg_work_dir() as carpeta:
        entrada = carpeta / "video"
        entrada.write_bytes(video)
        try:
            run_ffmpeg(["-v", "error", "-i", str(entrada), "-map", "0:a:0",
                        "-f", "null", "-"],
                       context="al buscar audio en los tests")
        except FFmpegError:
            return False
        return True
