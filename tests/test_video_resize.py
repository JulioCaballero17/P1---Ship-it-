"""Tests de services.video_resize (S2, ex2: cambiar la resolución).

Dos tipos, como en ``test_resize.py``:

- **Con ``subprocess.run`` parcheado**: comprueban EXACTAMENTE qué comando
  de ffmpeg se monta, sin necesitar ffmpeg.
- **Con ffmpeg de verdad** (skip si no está instalado): generan vídeos
  sintéticos con ``testsrc`` + ``sine`` (nunca Big Buck Bunny) y miran el
  resultado con ``ffmpeg -i`` (sin ffprobe: no está decidido cómo se
  ejecuta, ver CLAUDE.md).

Fuentes:
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - ``skipif`` + ``shutil.which``:
      https://docs.pytest.org/en/stable/how-to/skipping.html
    - ``ffmpeg -i`` sin salida describe los streams en el stderr:
      https://ffmpeg.org/ffmpeg.html#Main-options
"""

import re
import shutil
import subprocess
from pathlib import Path
from unittest import mock

import pytest

from services.ffmpeg_runner import FFmpegError
from services.video_resize import check_video, resize_video
from tests.helpers import generar_video, tamano_del_video

SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"

hay_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None,
                                reason="ffmpeg no está instalado")


def _proceso(returncode: int, stderr: str = "") -> subprocess.CompletedProcess:
    """Resultado falso de subprocess.run con el código indicado."""
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout="", stderr=stderr)


def _streams(ruta: Path) -> str:
    """Las líneas ``Stream #...`` que escribe ``ffmpeg -i`` en el stderr.

    ``ffmpeg -i archivo`` sin salida termina con código 1 ("At least one
    output file must be specified"), pero antes describe los streams. Es
    solo para los tests, en local; la API no lo usa.
    """
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(ruta)],
                       capture_output=True, text=True)
    return "\n".join(linea for linea in r.stderr.splitlines()
                     if "Stream #" in linea)


# --- Comando (sin ffmpeg) ----------------------------------------------------

@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_resize_video_construye_el_comando(mock_run, tmp_path):
    """El comando completo, argumento a argumento."""
    entrada = tmp_path / "entrada"
    salida = tmp_path / "salida.mp4"
    resize_video(entrada, salida, 640, 360)
    mock_run.assert_called_once()
    assert mock_run.call_args.args[0] == [
        "ffmpeg", "-y", "-i", str(entrada),
        "-map", "0:v:0", "-map", "0:a:0?",
        "-vf", "scale=640:360,setsar=1",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        str(salida),
    ]


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_resize_video_devuelve_la_ruta(mock_run, tmp_path):
    """Devuelve la ruta de salida como Path (aunque se pase como str)."""
    salida = str(tmp_path / "salida.mp4")
    assert resize_video("entrada", salida, 160, 90) == Path(salida)


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_check_video_construye_el_comando(mock_run, tmp_path):
    """check_video decodifica 1 fotograma de vídeo y lo tira (-f null)."""
    entrada = tmp_path / "entrada"
    check_video(entrada)
    assert mock_run.call_args.args[0] == [
        "ffmpeg", "-v", "error", "-i", str(entrada),
        "-map", "0:v:0", "-frames:v", "1", "-f", "null", "-",
    ]


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(1, "Invalid data found"))
def test_resize_video_lanza_error_si_ffmpeg_falla(mock_run, tmp_path):
    """Código != 0 -> FFmpegError con el código, el tamaño y el motivo."""
    with pytest.raises(FFmpegError, match="código 1") as info:
        resize_video("entrada", tmp_path / "salida.mp4", 640, 360)
    assert "640x360" in str(info.value)
    assert "Invalid data found" in str(info.value)


# --- Con ffmpeg de verdad ----------------------------------------------------

@pytest.fixture
def video_con_audio(tmp_path) -> Path:
    """MP4 sintético de 64x48 (4:3), 1 s, con audio."""
    ruta = tmp_path / "entrada.mp4"
    ruta.write_bytes(generar_video(64, 48, audio=True))
    return ruta


@hay_ffmpeg
@pytest.mark.parametrize("ancho, alto", [(32, 24), (128, 96), (160, 90)])
def test_resize_video_real_da_el_tamano_exacto(video_con_audio, tmp_path,
                                               ancho, alto):
    """Reducir, ampliar o cambiar la proporción: sale EXACTAMENTE WxH, en
    H.264 yuv420p, con AAC y píxeles cuadrados (SAR 1:1)."""
    salida = resize_video(video_con_audio, tmp_path / "salida.mp4",
                          ancho, alto)
    assert tamano_del_video(salida.read_bytes()) == (ancho, alto)
    streams = _streams(salida)
    assert re.search(rf"Video: h264 .*yuv420p.*{ancho}x{alto} \[SAR 1:1",
                     streams), streams
    assert "Audio: aac" in streams


@hay_ffmpeg
def test_sin_setsar_el_video_no_se_veria_deformado(
        video_con_audio, tmp_path):
    """Por qué hace falta ``setsar=1``: con solo ``scale``, 64x48 (4:3) ->
    64x64 deja el SAR en 4:3, así el reproductor lo vuelve a mostrar en
    4:3 (DAR 4:3) y no del tamaño pedido. Con setsar=1, DAR = 1:1."""
    sin_setsar = tmp_path / "sin_setsar.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i",
                    str(video_con_audio), "-vf", "scale=64:64",
                    "-c:v", "libx264", str(sin_setsar)], check=True)
    assert "SAR 4:3 DAR 4:3" in _streams(sin_setsar)

    con_setsar = resize_video(video_con_audio, tmp_path / "con.mp4", 64, 64)
    assert "SAR 1:1 DAR 1:1" in _streams(con_setsar)


@hay_ffmpeg
def test_resize_video_real_sin_audio(tmp_path):
    """Si la entrada no tiene audio, el "?" de ``-map 0:a:0?`` evita el
    error y la salida tampoco tiene audio."""
    entrada = tmp_path / "mudo.mp4"
    entrada.write_bytes(generar_video(64, 48, audio=False))
    salida = resize_video(entrada, tmp_path / "salida.mp4", 32, 24)
    streams = _streams(salida)
    assert "Video: h264" in streams
    assert "Audio" not in streams


@hay_ffmpeg
def test_libx264_rechaza_un_tamano_impar(video_con_audio, tmp_path):
    """Por qué la API exige ancho y alto pares: con yuv420p, libx264 no
    puede codificar un ancho impar (el croma va en bloques de 2x2)."""
    with pytest.raises(FFmpegError):
        resize_video(video_con_audio, tmp_path / "salida.mp4", 65, 48)


@hay_ffmpeg
def test_check_video_acepta_un_video(video_con_audio):
    """Un MP4 de verdad pasa la comprobación (no lanza nada)."""
    check_video(video_con_audio)


@hay_ffmpeg
@pytest.mark.parametrize("contenido", [b"esto no es un video", b"\x00" * 64],
                         ids=["texto", "ceros"])
def test_check_video_rechaza_lo_que_no_es_video(tmp_path, contenido):
    """Texto o basura -> FFmpegError (el router da 400)."""
    entrada = tmp_path / "entrada"
    entrada.write_bytes(contenido)
    with pytest.raises(FFmpegError):
        check_video(entrada)
