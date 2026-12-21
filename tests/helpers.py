"""Funciones de ayuda para los tests de los endpoints (ejercicio 7).

Van aquí y no en conftest.py porque conftest.py es para fixtures: pytest lo
carga él solo, y importarlo a mano desde un test ("from tests.conftest
import ...") lo cargaría dos veces.
Fuente (sección "conftest.py: sharing fixtures across multiple files"):
https://docs.pytest.org/en/stable/reference/fixtures.html
"""

from io import BytesIO

from PIL import Image

from services.ffmpeg_runner import FFmpegError, ffmpeg_work_dir, run_ffmpeg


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
