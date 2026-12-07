"""Redimensionar una imagen con FFmpeg vía ``subprocess``. Ejercicio 4 del S1.

En el S1 la función ``resize`` estaba (sin querer) indentada dentro de
``ColorTranslator``, escribía siempre en ``img_1_<factor>.png`` en la carpeta
actual y no miraba si ffmpeg había fallado. Aquí es una función normal del
módulo que recibe rutas y comprueba el código de salida de ffmpeg.

El filtro es el mismo que en el S1: ``scale=iw/N:ih/N`` (ancho y alto de
entrada divididos entre N). FFmpeg escala con bicúbico por defecto.

Fuentes:
    - ``subprocess.run``:
      https://docs.python.org/3/library/subprocess.html#subprocess.run
    - Filtro ``scale`` de FFmpeg:
      https://ffmpeg.org/ffmpeg-filters.html#scale-1
"""

import subprocess
from pathlib import Path


class FFmpegError(RuntimeError):
    """FFmpeg ha terminado con un código de salida distinto de 0.

    Hereda de ``RuntimeError``; tener un tipo propio permite capturar solo
    los fallos de ffmpeg (por ejemplo, para devolver un error claro desde
    la API en el ejercicio 4).
    """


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
            (lo lanza el propio ``subprocess.run``).
    """
    # Mismo filtro que en el S1: "scale=iw/N:ih/N".
    scale = "scale=iw/" + str(factor) + ":ih/" + str(factor)
    # Montamos el comando como lista (sin shell): cada elemento es un
    # argumento, así no hay problemas con espacios en las rutas.
    # "-y" = sobrescribir la salida si ya existe (igual que en el S1).
    cmd = ["ffmpeg", "-y", "-i", str(input_path), "-vf", scale,
           str(output_path)]
    # capture_output=True guarda stdout/stderr en vez de llenar la terminal,
    # y text=True los devuelve como str. Así podemos poner el error de
    # ffmpeg en el mensaje de la excepción.
    resultado = subprocess.run(cmd, capture_output=True, text=True)
    # Arreglo R16: en el S1 no se miraba el return code. 0 = todo bien.
    if resultado.returncode != 0:
        # Las últimas líneas del stderr suelen decir el motivo real.
        ultimas = "\n".join(resultado.stderr.strip().splitlines()[-5:])
        raise FFmpegError(
            f"ffmpeg falló (código {resultado.returncode}) al redimensionar "
            f"{input_path!s} -> {output_path!s}:\n{ultimas}"
        )
    return Path(output_path)
