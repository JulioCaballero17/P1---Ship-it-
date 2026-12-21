"""Tests de services.video_motion (S2, ex7: macroblocks y vectores de
movimiento).

Como ``test_video_resize.py``:

- **Con ``subprocess.run`` parcheado**: comprueban EXACTAMENTE qué comando
  de ffmpeg se monta (y que las opciones del decoder van ANTES de ``-i``).
- **Con ffmpeg de verdad** (skip si no está instalado): un vídeo sintético
  con un fondo gris quieto y un cuadrado que se mueve
  (``generar_video_con_movimiento``), nunca Big Buck Bunny. Se compara
  cada fotograma de la salida con el de la entrada para ver QUÉ se ha
  dibujado y DÓNDE.

Fuentes:
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - ``skipif`` + ``shutil.which``:
      https://docs.pytest.org/en/stable/how-to/skipping.html
    - Filtro ``codecview``: https://ffmpeg.org/ffmpeg-filters.html#codecview
"""

import shutil
import subprocess
from pathlib import Path
from unittest import mock

import numpy as np
import pytest

from services.ffmpeg_runner import FFmpegError
from services.video_motion import draw_motion_vectors
from tests.helpers import (fotograma_gris, generar_video_con_movimiento,
                           tamano_del_video, tiene_audio)

SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"

hay_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None,
                                reason="ffmpeg no está instalado")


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
    assert draw_motion_vectors(entrada, salida) == salida
    mock_run.assert_called_once()
    assert mock_run.call_args.args[0] == [
        "ffmpeg", "-y",
        "-flags2", "+export_mvs",
        "-export_side_data", "+venc_params",
        "-i", str(entrada),
        "-map", "0:v:0",
        "-vf", "codecview=mv=pf+bf+bb:block=1",
        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
        "-an",
        str(salida),
    ]


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_opciones_del_decoder_van_antes_de_la_entrada(mock_run):
    """``-flags2`` y ``-export_side_data`` son opciones de ENTRADA: si van
    después de ``-i`` ffmpeg no falla, pero no salen ni flechas ni
    rejilla (comprobado a mano, ver S2_RESULTS.md, ex7)."""
    draw_motion_vectors("entrada", "salida.mp4")
    args = mock_run.call_args.args[0]
    posicion_i = args.index("-i")
    assert args.index("-flags2") < posicion_i
    assert args.index("-export_side_data") < posicion_i


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_no_usa_la_opcion_vieja_vis_mb_type(mock_run):
    """``-debug vis_mb_type`` (el primer comando de la IA) ya no existe
    en FFmpeg moderno: no puede aparecer en el comando."""
    draw_motion_vectors("entrada", "salida.mp4")
    args = mock_run.call_args.args[0]
    assert "-debug" not in args
    assert not any("vis_mb" in a for a in args)


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_devuelve_la_ruta_como_path(mock_run, tmp_path):
    """Devuelve un Path aunque la salida se pase como str."""
    salida = str(tmp_path / "salida.mp4")
    assert draw_motion_vectors("entrada", salida) == Path(salida)


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(1, "Invalid data found"))
def test_lanza_error_si_ffmpeg_falla(mock_run, tmp_path):
    """Código != 0 -> FFmpegError con el motivo."""
    with pytest.raises(FFmpegError, match="código 1") as info:
        draw_motion_vectors("entrada", tmp_path / "salida.mp4")
    assert "vectores de movimiento" in str(info.value)
    assert "Invalid data found" in str(info.value)


# --- Con ffmpeg de verdad ----------------------------------------------------

@pytest.fixture
def entrada_y_salida(tmp_path) -> tuple[bytes, bytes]:
    """(vídeo sintético con movimiento, el mismo con codecview)."""
    if shutil.which("ffmpeg") is None:
        pytest.skip("ffmpeg no está instalado")
    original = generar_video_con_movimiento()
    entrada = tmp_path / "entrada"
    salida = tmp_path / "salida.mp4"
    entrada.write_bytes(original)
    draw_motion_vectors(entrada, salida)
    return original, salida.read_bytes()


def _no_rejilla(diferencia: np.ndarray) -> np.ndarray:
    """Quita de la máscara los bordes de los bloques de 16x16 (donde
    ``codecview`` dibuja la rejilla) y deja solo el interior."""
    m = diferencia.copy()
    m[:, [x for x in range(m.shape[1]) if x % 16 in (0, 15)]] = False
    m[[y for y in range(m.shape[0]) if y % 16 in (0, 15)], :] = False
    return m


def _por_bloque(mascara: np.ndarray) -> np.ndarray:
    """Cuántos píxeles marcados hay en cada bloque de 16x16."""
    alto, ancho = mascara.shape
    return mascara.reshape(alto // 16, 16, ancho // 16, 16).sum(axis=(1, 3))


@hay_ffmpeg
def test_real_salida_es_mp4_h264_del_mismo_tamano_sin_audio(
        entrada_y_salida):
    """MP4 válido, 160x96 como la entrada, H.264 y sin audio."""
    _, salida = entrada_y_salida
    assert salida[4:8] == b"ftyp"
    assert tamano_del_video(salida) == (160, 96)
    assert not tiene_audio(salida)


@hay_ffmpeg
def test_real_dibuja_la_rejilla_de_macroblocks(entrada_y_salida):
    """En el fotograma 0 (I) los bordes de los bloques de 16 px salen
    mucho más oscuros que en la entrada; el centro de cada bloque no."""
    original, salida = entrada_y_salida
    dif = (fotograma_gris(salida, 0).astype(int)
           - fotograma_gris(original, 0).astype(int))
    # Filas 70..90: solo fondo gris (el cuadrado va de y=32 a y=64).
    columnas = dif[70:90].mean(axis=0)
    assert all(columnas[x] < -15 for x in range(0, 160, 16))
    assert all(abs(columnas[x]) < 10 for x in range(8, 160, 16))


@hay_ffmpeg
def test_real_fotograma_i_no_tiene_vectores(entrada_y_salida):
    """En un I todo es intra: fuera de la rejilla no se dibuja nada."""
    original, salida = entrada_y_salida
    dif = np.abs(fotograma_gris(salida, 0).astype(int)
                 - fotograma_gris(original, 0).astype(int)) > 40
    assert _no_rejilla(dif).sum() == 0


@hay_ffmpeg
def test_real_flechas_donde_se_mueve_y_puntos_en_el_fondo(entrada_y_salida):
    """Fotograma 12 (P, t = 0,5 s): el cuadrado está en x = 32..64,
    y = 32..64 (bloques de las columnas 2-3, filas 2-3). Ahí hay flechas
    (varios píxeles por bloque); en el fondo quieto de la derecha
    (columnas 6-9) el vector es cero y solo se pinta un punto."""
    original, salida = entrada_y_salida
    dif = np.abs(fotograma_gris(salida, 12).astype(int)
                 - fotograma_gris(original, 12).astype(int)) > 40
    bloques = _por_bloque(_no_rejilla(dif))
    assert bloques[2:4, 2:4].min() >= 2, bloques
    assert bloques[:, 6:].max() <= 1, bloques
