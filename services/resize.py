"""Redimensionar una imagen con FFmpeg vía ``run_ffmpeg``. Ejercicio 4 del S1.

En el S1 la función ``resize`` estaba (sin querer) indentada dentro de
``ColorTranslator``, escribía siempre en ``img_1_<factor>.png`` en la carpeta
actual y no miraba si ffmpeg había fallado. Aquí es una función normal del
módulo que recibe rutas y comprueba el código de salida de ffmpeg.

El filtro es el mismo que en el S1: ``scale=iw/N:ih/N`` (ancho y alto de
entrada divididos entre N). FFmpeg escala con bicúbico por defecto.

Ejercicio 5: ya no llama a ``subprocess.run`` directamente, sino a
``services.ffmpeg_runner.run_ffmpeg``, que ejecuta ffmpeg en local o a
través del contenedor de FFmpeg según ``FFMPEG_MODE``. El filtro y los
argumentos son los mismos. ``FFmpegError`` se movió a ``ffmpeg_runner``;
aquí se re-exporta para que ``from services.resize import FFmpegError``
siga funcionando (router y tests).

Fuentes:
    - Filtro ``scale`` de FFmpeg:
      https://ffmpeg.org/ffmpeg-filters.html#scale-1
    - ``__all__`` (qué nombres exporta un módulo):
      https://docs.python.org/3/tutorial/modules.html#importing-from-a-package
"""

from pathlib import Path

# FFmpegError se importa aquí para RE-EXPORTARLA: es la misma clase que
# services.ffmpeg_runner.FFmpegError, no una copia. Al ponerla en __all__,
# flake8 sabe que el import se usa a propósito (no da F401).
from services.ffmpeg_runner import FFmpegError, run_ffmpeg

__all__ = ["FFmpegError", "resize"]


def resize(input_path: str | Path, output_path: str | Path,
           factor: int) -> Path:
    """Reduce una imagen ``factor`` veces en ancho y alto usando FFmpeg.

    Ejecuta (en una sola línea)::

        ffmpeg -y -i <input_path> -vf scale=iw/<factor>:ih/<factor>
            <output_path>

    Args:
        input_path: Ruta de la imagen de entrada.
        output_path: Ruta donde se guarda la imagen redimensionada (el
            formato lo decide ffmpeg por la extensión, p. ej. ``.png``).
        factor: Divisor del tamaño (2 = mitad, 4 = cuarta parte...).

    Returns:
        La ruta de salida como ``Path``.

    Raises:
        FFmpegError: Si ffmpeg devuelve un código distinto de 0 (archivo de
            entrada que no existe, factor inválido...). El mensaje incluye
            el final del stderr de ffmpeg.
        FileNotFoundError: Si el ejecutable ``ffmpeg`` no está instalado
            (modo ``local``; lo lanza ``subprocess.run`` dentro de
            ``run_ffmpeg``).
        FFmpegTimeoutError: (modo ``volume``) si el worker del contenedor
            de FFmpeg no responde a tiempo (es un ``FFmpegError``).
    """
    # Mismo filtro que en el S1: "scale=iw/N:ih/N".
    scale = "scale=iw/" + str(factor) + ":ih/" + str(factor)
    # Argumentos de ffmpeg como lista (sin shell y SIN "ffmpeg" delante:
    # el programa lo pone run_ffmpeg). Cada elemento es un argumento, así
    # no hay problemas con espacios en las rutas.
    # "-y" = sobrescribir la salida si ya existe (igual que en el S1).
    args = ["-y", "-i", str(input_path), "-vf", scale, str(output_path)]
    # Arreglo R16 (en el S1 no se miraba el return code): run_ffmpeg lanza
    # FFmpegError si ffmpeg devuelve != 0, con el código, este contexto y
    # las últimas líneas del stderr (el mismo mensaje que en el ex4).
    run_ffmpeg(args, context=f"al redimensionar {input_path!s} -> "
                             f"{output_path!s}")
    return Path(output_path)
