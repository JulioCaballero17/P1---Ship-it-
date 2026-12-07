"""Tests de services.resize (resize con ffmpeg, ex4 del S1).

Casi todos mockean ``subprocess.run``: así no hace falta tener ffmpeg y
podemos comprobar EXACTAMENTE qué comando se habría ejecutado. Solo hay un
test real, que hace skip si ffmpeg no está instalado.

Fuentes:
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - Dónde parchear ("where to patch"):
      https://docs.python.org/3/library/unittest.mock.html#where-to-patch
    - ``subprocess.CompletedProcess``:
      https://docs.python.org/3/library/subprocess.html#subprocess.CompletedProcess
    - ``skipif`` + ``shutil.which``:
      https://docs.pytest.org/en/stable/how-to/skipping.html
"""

import shutil
import subprocess
from pathlib import Path
from unittest import mock

import numpy as np
import pytest
from PIL import Image

from services.color import ColorTranslator
from services.resize import FFmpegError, resize


# Ex5: subprocess.run ya no se llama desde este servicio, sino desde
# services/ffmpeg_runner.py (run_ffmpeg, modo "local"). Parcheamos el nombre
# tal y como lo ve el módulo que lo usa ("where to patch" en la doc de
# unittest.mock). El comando que se comprueba es el mismo que en el ex4.
SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"


def _proceso(returncode: int, stderr: str = "") -> subprocess.CompletedProcess:
    """Crea un resultado falso de subprocess.run con el código indicado."""
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout="", stderr=stderr)


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
@pytest.mark.parametrize("factor", [2, 4, 8])
def test_construye_el_comando_ffmpeg(mock_run, factor, tmp_path):
    """El comando es el mismo que en el S1 (filtro scale=iw/N:ih/N), pero
    con las rutas que le pasamos en vez de un nombre fijo."""
    entrada = tmp_path / "foto.jpeg"
    salida = tmp_path / "salida.png"
    resize(entrada, salida, factor)
    # Se ha llamado una sola vez a subprocess.run...
    mock_run.assert_called_once()
    # ...y el primer argumento posicional es la lista del comando.
    cmd = mock_run.call_args.args[0]
    assert cmd == ["ffmpeg", "-y", "-i", str(entrada), "-vf",
                   f"scale=iw/{factor}:ih/{factor}", str(salida)]


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_devuelve_la_ruta_de_salida(mock_run, tmp_path):
    """Devuelve la ruta de salida como Path (aunque se pase como str)."""
    salida = str(tmp_path / "salida.png")
    assert resize("entrada.jpeg", salida, 2) == Path(salida)


@mock.patch(SUBPROCESS_RUN,
            return_value=_proceso(1, "entrada.jpeg: No such file or "
                                     "directory"))
def test_lanza_error_si_ffmpeg_falla(mock_run, tmp_path):
    """Regresión R16: si ffmpeg devuelve != 0 se lanza FFmpegError con el
    código y el motivo (antes el fallo pasaba en silencio)."""
    with pytest.raises(FFmpegError, match="código 1") as info:
        resize("entrada.jpeg", tmp_path / "salida.png", 2)
    assert "No such file or directory" in str(info.value)


def test_ffmpeg_error_es_runtime_error():
    """FFmpegError hereda de RuntimeError (se puede capturar como tal)."""
    assert issubclass(FFmpegError, RuntimeError)


def test_resize_es_una_funcion_del_modulo():
    """Regresión R2 (antes xfail T8): resize estaba indentada dentro de
    ColorTranslator sin querer. Ahora es una función normal del módulo."""
    assert callable(resize)
    assert "resize" not in vars(ColorTranslator)


@pytest.mark.skipif(shutil.which("ffmpeg") is None,
                    reason="ffmpeg no está instalado")
@pytest.mark.parametrize("factor, tamano_esperado", [
    (2, (32, 24)), (4, (16, 12)), (8, (8, 6)),
])
def test_resize_real_con_ffmpeg(tmp_path, factor, tamano_esperado):
    """Con ffmpeg de verdad: una imagen de 64x48 se reduce a 64/N x 48/N."""
    entrada = tmp_path / "entrada.png"
    # Imagen sintética de 64x48 (alto x ancho = 48 x 64) en gris.
    Image.fromarray(np.zeros((48, 64), dtype=np.uint8)).save(entrada)
    salida = resize(entrada, tmp_path / "salida.png", factor)
    assert salida.exists()
    with Image.open(salida) as img:
        assert img.size == tamano_esperado    # Pillow da (ancho, alto)


@pytest.mark.skipif(shutil.which("ffmpeg") is None,
                    reason="ffmpeg no está instalado")
def test_resize_real_entrada_inexistente(tmp_path):
    """Con ffmpeg de verdad: una entrada que no existe da FFmpegError."""
    with pytest.raises(FFmpegError):
        resize(tmp_path / "no_existe.png", tmp_path / "salida.png", 2)
