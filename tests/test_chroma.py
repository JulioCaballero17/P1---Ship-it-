"""Tests de services.chroma (submuestreo de croma con ffmpeg, ex3 del S1).

Mismo estilo que ``test_resize.py``: casi todos mockean ``subprocess.run``
para comprobar EXACTAMENTE qué comando se ejecutaría sin necesitar ffmpeg.
Los tests reales hacen skip si ffmpeg no está instalado.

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

from services.chroma import PIX_FMTS, subsample_chroma
from services.resize import FFmpegError

# Marca reutilizable para los tests que necesitan ffmpeg de verdad.
necesita_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None,
                                     reason="ffmpeg no está instalado")


# Ex5: subprocess.run ya no se llama desde este servicio, sino desde
# services/ffmpeg_runner.py (run_ffmpeg, modo "local"). Parcheamos el nombre
# tal y como lo ve el módulo que lo usa ("where to patch" en la doc de
# unittest.mock). El comando que se comprueba es el mismo que en el ex4.
SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"


def _proceso(returncode: int, stderr: str = "") -> subprocess.CompletedProcess:
    """Crea un resultado falso de subprocess.run con el código indicado."""
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout="", stderr=stderr)


def _rayas(alto: int, ancho: int, horizontales: bool) -> np.ndarray:
    """Imagen RGB de rayas de 1 píxel alternando rojo puro y azul puro.

    Es el peor caso para el submuestreo: el color cambia en cada píxel.
    ``horizontales=True`` -> una fila roja, una azul... (el color cambia
    en vertical); ``False`` -> columnas alternas (cambia en horizontal).
    """
    img = np.zeros((alto, ancho, 3), dtype=np.uint8)
    if horizontales:
        img[0::2, :, 0] = 255    # filas pares en rojo
        img[1::2, :, 2] = 255    # filas impares en azul
    else:
        img[:, 0::2, 0] = 255    # columnas pares en rojo
        img[:, 1::2, 2] = 255    # columnas impares en azul
    return img


def _error_medio(original: np.ndarray, ruta: Path) -> float:
    """Error absoluto medio (0..255) entre la imagen original y un PNG."""
    with Image.open(ruta) as img:
        salida = np.array(img.convert("RGB")).astype(float)
    return float(np.abs(salida - original.astype(float)).mean())


def test_tabla_de_formatos():
    """Cada modo corresponde a su formato de píxel planar de FFmpeg."""
    assert PIX_FMTS == {"4:4:4": "yuv444p", "4:2:2": "yuv422p",
                        "4:2:0": "yuv420p"}


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
@pytest.mark.parametrize("modo, pix_fmt", [
    ("4:4:4", "yuv444p"), ("4:2:2", "yuv422p"), ("4:2:0", "yuv420p"),
])
def test_construye_el_comando_ffmpeg(mock_run, modo, pix_fmt, tmp_path):
    """El comando fuerza el paso por el YUV submuestreado y vuelve a RGB
    con dos filtros ``format`` (ver el docstring de services/chroma.py)."""
    entrada = tmp_path / "foto.jpeg"
    salida = tmp_path / "salida.png"
    subsample_chroma(entrada, salida, modo)
    mock_run.assert_called_once()
    cmd = mock_run.call_args.args[0]
    assert cmd == ["ffmpeg", "-y", "-i", str(entrada), "-vf",
                   f"format={pix_fmt},format=rgb24", str(salida)]


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_devuelve_la_ruta_de_salida(mock_run, tmp_path):
    """Devuelve la ruta de salida como Path (aunque se pase como str)."""
    salida = str(tmp_path / "salida.png")
    assert subsample_chroma("entrada.jpeg", salida, "4:2:0") == Path(salida)


@mock.patch(SUBPROCESS_RUN)
@pytest.mark.parametrize("modo", ["4:1:1", "420", "yuv420p", ""])
def test_modo_invalido_lanza_value_error(mock_run, modo, tmp_path):
    """Un modo que no está en la tabla da ValueError y ffmpeg ni se llama."""
    with pytest.raises(ValueError, match="modo de croma no válido"):
        subsample_chroma("entrada.jpeg", tmp_path / "salida.png", modo)
    mock_run.assert_not_called()


@mock.patch(SUBPROCESS_RUN,
            return_value=_proceso(1, "entrada.jpeg: Invalid data found "
                                     "when processing input"))
def test_lanza_error_si_ffmpeg_falla(mock_run, tmp_path):
    """Si ffmpeg devuelve != 0 se lanza FFmpegError (la misma excepción de
    services.resize) con el código, el modo y el motivo."""
    with pytest.raises(FFmpegError, match="código 1") as info:
        subsample_chroma("entrada.jpeg", tmp_path / "salida.png", "4:2:2")
    assert "4:2:2" in str(info.value)
    assert "Invalid data found" in str(info.value)


@mock.patch(SUBPROCESS_RUN,
            side_effect=FileNotFoundError("ffmpeg"))
def test_sin_ffmpeg_lanza_file_not_found(mock_run, tmp_path):
    """Si el ejecutable no existe, subprocess.run lanza FileNotFoundError y
    se deja pasar tal cual (igual que en resize)."""
    with pytest.raises(FileNotFoundError):
        subsample_chroma("entrada.jpeg", tmp_path / "salida.png", "4:4:4")


@necesita_ffmpeg
@pytest.mark.parametrize("modo", ["4:4:4", "4:2:2", "4:2:0"])
def test_real_mantiene_tamano_con_dimensiones_impares(tmp_path, modo):
    """Con ffmpeg de verdad: una imagen de 63x47 (ancho y alto impares)
    sale como PNG RGB del mismo tamaño en los tres modos."""
    entrada = tmp_path / "entrada.png"
    Image.fromarray(_rayas(47, 63, horizontales=True)).save(entrada)
    salida = subsample_chroma(entrada, tmp_path / "salida.png", modo)
    with Image.open(salida) as img:
        assert img.format == "PNG"
        assert img.mode == "RGB"
        assert img.size == (63, 47)    # Pillow da (ancho, alto)


@necesita_ffmpeg
@pytest.mark.parametrize("horizontales, modo, se_conserva", [
    # Rayas horizontales: el color cambia de una fila a la siguiente.
    (True, "4:4:4", True),     # croma completa: se conserva
    (True, "4:2:2", True),     # solo se reduce el ancho: se conserva
    (True, "4:2:0", False),    # se reduce también el alto: se pierde
    # Rayas verticales: el color cambia de una columna a la siguiente.
    (False, "4:4:4", True),
    (False, "4:2:2", False),   # se reduce el ancho: se pierde
    (False, "4:2:0", False),
])
def test_real_el_submuestreo_ocurre_de_verdad(tmp_path, horizontales, modo,
                                              se_conserva):
    """Con ffmpeg de verdad: la imagen devuelta ha pasado por el
    submuestreo (no solo por un cambio de formato).

    Con rayas rojo/azul de 1 píxel, si la croma se submuestrea en la
    dirección en la que cambia el color, rojo y azul se promedian y el
    error es enorme; si no, el error es casi 0 (solo redondeos de la
    conversión RGB -> YUV -> RGB en 8 bits).
    """
    original = _rayas(32, 32, horizontales)
    entrada = tmp_path / "entrada.png"
    Image.fromarray(original).save(entrada)
    salida = subsample_chroma(entrada, tmp_path / "salida.png", modo)
    error = _error_medio(original, salida)
    if se_conserva:
        assert error < 5
    else:
        assert error > 40


@necesita_ffmpeg
def test_real_entrada_que_no_es_imagen(tmp_path):
    """Con ffmpeg de verdad: un archivo que no es una imagen da
    FFmpegError (la API lo valida antes, pero el servicio no se fía)."""
    entrada = tmp_path / "no_es_imagen.png"
    entrada.write_text("hola, no soy una imagen")
    with pytest.raises(FFmpegError):
        subsample_chroma(entrada, tmp_path / "salida.png", "4:2:0")
