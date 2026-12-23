"""Tests de services.video_histogram (S2, ex8: histograma YUV).

Como ``test_video_motion.py``:

- **Con ``subprocess.run`` parcheado**: comprueban EXACTAMENTE qué comando
  de ffmpeg se monta.
- **Con ffmpeg de verdad** (skip si no está instalado): vídeos sintéticos
  de UN solo color (``generar_video_de_color``), nunca Big Buck Bunny. Un
  color plano tiene un solo valor de Y, U y V, así que cada gráfica del
  histograma es UNA columna: mirando en qué columna está se sabe qué
  componente se ha dibujado (YUV o RGB).

Valores de referencia (BT.601, rango limitado, que es lo que usa ffmpeg
al pasar de RGB a YUV): rojo puro -> Y=81, U=90, V=240; gris #808080 ->
Y=126, U=V=128.

Fuentes:
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - ``skipif`` + ``shutil.which``:
      https://docs.pytest.org/en/stable/how-to/skipping.html
    - Filtro ``histogram``: https://ffmpeg.org/ffmpeg-filters.html#histogram
    - Conversión RGB -> YCbCr (BT.601):
      https://en.wikipedia.org/wiki/YCbCr#ITU-R_BT.601_conversion
"""

import shutil
import subprocess
from pathlib import Path
from unittest import mock

import numpy as np
import pytest

from services.ffmpeg_runner import FFmpegError
from services.video_histogram import (ALTO_ESCALA, ALTO_GRAFICA,
                                      ALTO_SALIDA, ANCHO_SALIDA,
                                      ANCHO_VIDEO, FILTRO_HISTOGRAMA,
                                      draw_yuv_histogram)
from tests.helpers import (ROJO_YUV, cerca, fotograma_gris, generar_video,
                           generar_video_de_color, picos_yuv,
                           tamano_del_video, tiene_audio)

SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"

hay_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None,
                                reason="ffmpeg no está instalado")

# Gris #808080 en YUV (BT.601, rango limitado). El rojo, en helpers.py.
GRIS_YUV = (126, 128, 128)


def _proceso(returncode: int, stderr: str = "") -> subprocess.CompletedProcess:
    """Resultado falso de subprocess.run con el código indicado."""
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout="", stderr=stderr)


# --- Comando (sin ffmpeg) ----------------------------------------------------

@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_comando_exacto(mock_run, tmp_path):
    """El comando completo, tal cual."""
    entrada = tmp_path / "entrada"
    salida = tmp_path / "salida.mp4"
    assert draw_yuv_histogram(entrada, salida) == salida
    mock_run.assert_called_once()
    assert mock_run.call_args.args[0] == [
        "ffmpeg", "-y",
        "-i", str(entrada),
        "-filter_complex", FILTRO_HISTOGRAMA,
        "-map", "[out]",
        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
        "-an",
        str(salida),
    ]


def test_filtro_pasa_a_yuv_antes_del_histograma():
    """``format=yuv...`` tiene que ir ANTES de ``histogram`` (si no, con
    una entrada RGB se dibujarían R, G y B) y el histograma se calcula
    sobre el original (``split`` antes de ``scale``)."""
    f = FILTRO_HISTOGRAMA
    assert f.startswith("[0:v:0]format=yuv420p|yuv422p|yuv444p,split=2")
    assert f.index("format=yuv420p|") < f.index("histogram=")
    assert "components=7" in f          # Y + U + V (sin alfa)
    assert "display_mode=stack" in f    # una debajo de otra


def test_alturas_cuadran_para_hstack():
    """hstack necesita la misma altura: 3 x (108 + 12) = 360."""
    assert 3 * (ALTO_GRAFICA + ALTO_ESCALA) == ALTO_SALIDA
    assert (ANCHO_SALIDA, ALTO_SALIDA) == (896, 360)
    assert ANCHO_SALIDA % 2 == 0 and ALTO_SALIDA % 2 == 0


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_devuelve_la_ruta_como_path(mock_run, tmp_path):
    """Devuelve un Path aunque la salida se pase como str."""
    salida = str(tmp_path / "salida.mp4")
    assert draw_yuv_histogram("entrada", salida) == Path(salida)


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(1, "Invalid data found"))
def test_lanza_error_si_ffmpeg_falla(mock_run, tmp_path):
    """Código != 0 -> FFmpegError con el motivo."""
    with pytest.raises(FFmpegError, match="código 1") as info:
        draw_yuv_histogram("entrada", tmp_path / "salida.mp4")
    assert "histograma YUV" in str(info.value)
    assert "Invalid data found" in str(info.value)


# --- Con ffmpeg de verdad ----------------------------------------------------

def _histograma(tmp_path: Path, video: bytes) -> bytes:
    """Ejecuta ``draw_yuv_histogram`` de verdad y devuelve el MP4."""
    entrada = tmp_path / "entrada"
    salida = tmp_path / "salida.mp4"
    entrada.write_bytes(video)
    draw_yuv_histogram(entrada, salida)
    return salida.read_bytes()


@hay_ffmpeg
def test_real_mp4_896x360_sin_audio(tmp_path):
    """MP4 válido de 896x360 y sin audio, aunque la entrada lo tenga."""
    salida = _histograma(tmp_path, generar_video(64, 48, audio=True))
    assert salida[4:8] == b"ftyp"
    assert tamano_del_video(salida) == (896, 360)
    assert not tiene_audio(salida)


@hay_ffmpeg
def test_real_rojo_dibuja_y_u_v(tmp_path):
    """Rojo en yuv420p -> picos en Y=81, U=90, V=240."""
    salida = _histograma(tmp_path, generar_video_de_color("red"))
    assert cerca(picos_yuv(salida), ROJO_YUV), picos_yuv(salida)


@hay_ffmpeg
def test_real_entrada_rgb_tambien_dibuja_yuv(tmp_path):
    """Rojo guardado en RGB (FFV1 ``gbrp``): sin el ``format`` saldrían
    los planos G, B, R (0, 0, 255); con él, los mismos Y, U, V que en
    el test anterior."""
    video = generar_video_de_color("red", codec="ffv1", pix_fmt="gbrp",
                                   extension="mkv")
    salida = _histograma(tmp_path, video)
    assert cerca(picos_yuv(salida), ROJO_YUV), picos_yuv(salida)


@hay_ffmpeg
def test_real_gris_tiene_u_y_v_en_128(tmp_path):
    """Un color sin saturación (gris) tiene U = V = 128: el "cero" de la
    croma."""
    salida = _histograma(tmp_path, generar_video_de_color("#808080"))
    assert cerca(picos_yuv(salida), GRIS_YUV), picos_yuv(salida)


@hay_ffmpeg
def test_real_video_a_la_izquierda_con_bandas(tmp_path):
    """Entrada 4:3 (64x48) -> se escala a 480x360 y se centra en los
    640x360: en el centro está el rojo y en los laterales, negro.

    OJO: ``fotograma_gris`` saca ``gray``, que es de rango COMPLETO
    (0..255), y ffmpeg estira la Y de rango limitado (16..235): el rojo
    (Y = 81) sale como (81 - 16) * 255 / 219 = 76 y el negro (16), 0."""
    salida = _histograma(tmp_path, generar_video_de_color("red"))
    gris = fotograma_gris(salida, 0).astype(int)
    assert abs(gris[180, 320] - 76) <= 3
    assert gris[180, 30] <= 5 and gris[180, 610] <= 5


@hay_ffmpeg
def test_real_tamano_impar_en_444(tmp_path):
    """Entrada de tamaño impar (65x49, yuv444p): sale igual 896x360 (par)
    y con los picos de YUV bien."""
    video = generar_video_de_color("red", ancho=65, alto=49,
                                   pix_fmt="yuv444p")
    salida = _histograma(tmp_path, video)
    assert tamano_del_video(salida) == (896, 360)
    assert cerca(picos_yuv(salida), ROJO_YUV), picos_yuv(salida)


@hay_ffmpeg
def test_real_cada_fotograma_tiene_su_histograma(tmp_path):
    """La carta de ajuste (testsrc) tiene muchos colores: la gráfica de
    Y no es una sola columna, hay barras en muchos valores."""
    salida = _histograma(tmp_path, generar_video(64, 48, audio=False))
    gris = fotograma_gris(salida, 0).astype(float)
    y = gris[:ALTO_GRAFICA, ANCHO_VIDEO:ANCHO_VIDEO + 256].mean(axis=0)
    assert (y > 40).sum() >= 5, np.flatnonzero(y > 40)
