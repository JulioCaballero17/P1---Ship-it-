"""Tests de services.video_resize (cambiar la resolución de un vídeo, S2).

Como en ``test_resize.py``: los primeros parchean ``subprocess.run`` para
comprobar EXACTAMENTE el comando sin ejecutar ffmpeg; los últimos usan
ffmpeg de verdad con un vídeo sintético y hacen skip si no está.

Fuentes:
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - ``skipif`` + ``shutil.which``:
      https://docs.pytest.org/en/stable/how-to/skipping.html
"""

import shutil
import subprocess
from pathlib import Path
from unittest import mock

import pytest

from services.ffmpeg_runner import FFmpegError
from services.video_resize import comprobar_video, resize_video
from tests.helpers import primer_fotograma, tiene_audio, video_sintetico

SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"

sin_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None,
                                reason="ffmpeg no está instalado")


def _proceso(returncode: int, stderr: str = "") -> subprocess.CompletedProcess:
    """Crea un resultado falso de subprocess.run con el código indicado."""
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout="", stderr=stderr)


# --- Comando (subprocess.run parcheado) -----------------------------------

@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_resize_video_construye_el_comando(mock_run, tmp_path):
    """scale=W:H + setsar=1, H.264 yuv420p, AAC y faststart."""
    entrada = tmp_path / "entrada"
    salida = tmp_path / "salida.mp4"
    resize_video(entrada, salida, 320, 240)
    mock_run.assert_called_once()
    assert mock_run.call_args.args[0] == [
        "ffmpeg", "-y", "-i", str(entrada),
        "-vf", "scale=320:240,setsar=1",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-movflags", "+faststart", str(salida),
    ]


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_resize_video_devuelve_la_ruta_de_salida(mock_run, tmp_path):
    """Devuelve la salida como Path aunque se pase como str."""
    salida = str(tmp_path / "salida.mp4")
    assert resize_video("entrada", salida, 64, 48) == Path(salida)


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(1, "Invalid data"))
def test_resize_video_lanza_error_si_ffmpeg_falla(mock_run, tmp_path):
    """ffmpeg != 0 -> FFmpegError con el código y el stderr."""
    with pytest.raises(FFmpegError, match="código 1") as info:
        resize_video("entrada", tmp_path / "salida.mp4", 64, 48)
    assert "Invalid data" in str(info.value)


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_comprobar_video_construye_el_comando(mock_run, tmp_path):
    """Decodifica solo el primer fotograma de vídeo y no guarda nada."""
    entrada = tmp_path / "entrada"
    comprobar_video(entrada)
    assert mock_run.call_args.args[0] == [
        "ffmpeg", "-v", "error", "-i", str(entrada), "-map", "0:v:0",
        "-frames:v", "1", "-f", "null", "-",
    ]


# --- ffmpeg de verdad ------------------------------------------------------

@sin_ffmpeg
@pytest.mark.parametrize("ancho, alto", [(32, 24), (128, 96), (48, 48)])
def test_resize_video_real(tmp_path, ancho, alto):
    """Un vídeo de 64x48 sale del tamaño pedido (también más grande o con
    otra proporción) y conserva el audio."""
    entrada = tmp_path / "entrada.mp4"
    entrada.write_bytes(video_sintetico(64, 48))
    salida = resize_video(entrada, tmp_path / "salida.mp4", ancho, alto)
    video = salida.read_bytes()
    assert video[4:8] == b"ftyp"                 # cabecera de un MP4
    assert primer_fotograma(video).size == (ancho, alto)
    assert tiene_audio(video)


@sin_ffmpeg
def test_comprobar_video_real_acepta_un_video(tmp_path):
    """Un MP4 de verdad pasa la comprobación sin error."""
    entrada = tmp_path / "entrada.mp4"
    entrada.write_bytes(video_sintetico())
    comprobar_video(entrada)


@sin_ffmpeg
@pytest.mark.parametrize("contenido", [b"esto no es un video",
                                       b"\x00\x00\x00\x18ftypmp42" * 4])
def test_comprobar_video_real_rechaza_basura(tmp_path, contenido):
    """Texto o un MP4 cortado -> FFmpegError."""
    entrada = tmp_path / "entrada"
    entrada.write_bytes(contenido)
    with pytest.raises(FFmpegError):
        comprobar_video(entrada)
