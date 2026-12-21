"""Tests de services.video_chroma (S2, ex3: croma de un vídeo).

Como ``test_video_resize.py``:

- **Con ``subprocess.run`` parcheado**: comprueban EXACTAMENTE qué comando
  de ffmpeg se monta en cada modo, sin necesitar ffmpeg.
- **Con ffmpeg de verdad** (skip si no está instalado): vídeos sintéticos
  con ``testsrc`` + ``sine`` (nunca Big Buck Bunny); el ``pix_fmt`` y el
  perfil de H.264 se leen con ``ffmpeg -i`` (sin ffprobe, ver CLAUDE.md).

Fuentes:
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - ``skipif`` + ``shutil.which``:
      https://docs.pytest.org/en/stable/how-to/skipping.html
    - ``pytest.mark.parametrize``:
      https://docs.pytest.org/en/stable/how-to/parametrize.html
"""

import shutil
import subprocess
from pathlib import Path
from unittest import mock

import pytest

from services.ffmpeg_runner import FFmpegError
from services.video_chroma import change_video_chroma
from tests.helpers import bytes_por_pixel, generar_video

SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"

hay_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None,
                                reason="ffmpeg no está instalado")

# modo -> (pix_fmt, perfil de H.264 que elige libx264, bytes por píxel)
MODOS = {
    "4:4:4": ("yuv444p", "High 4:4:4 Predictive", 3.0),
    "4:2:2": ("yuv422p", "High 4:2:2", 2.0),
    "4:2:0": ("yuv420p", "High", 1.5),
}


def _proceso(returncode: int, stderr: str = "") -> subprocess.CompletedProcess:
    """Resultado falso de subprocess.run con el código indicado."""
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout="", stderr=stderr)


def _stream_de_video(ruta: Path) -> str:
    """La línea ``Stream #...: Video:`` que escribe ``ffmpeg -i``, p. ej.
    ``Video: h264 (High 4:4:4 Predictive) (avc1 / ...), yuv444p(...)``."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(ruta)],
                       capture_output=True, text=True)
    return next(linea for linea in r.stderr.splitlines()
                if "Stream #" in linea and "Video:" in linea)


# --- Comando (sin ffmpeg) ----------------------------------------------------

@pytest.mark.parametrize("modo", list(MODOS))
@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_comando_igual_en_los_tres_modos_salvo_pix_fmt(mock_run, tmp_path,
                                                       modo):
    """Mismo encoder y mismos ajustes; solo cambia ``-pix_fmt``."""
    entrada = tmp_path / "entrada"
    salida = tmp_path / "salida.mp4"
    assert change_video_chroma(entrada, salida, modo) == salida
    mock_run.assert_called_once()
    assert mock_run.call_args.args[0] == [
        "ffmpeg", "-y", "-i", str(entrada),
        "-map", "0:v:0", "-map", "0:a:0?",
        "-c:v", "libx264", "-preset", "medium", "-crf", "23",
        "-pix_fmt", MODOS[modo][0],
        "-c:a", "aac",
        str(salida),
    ]


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_devuelve_la_ruta_como_path(mock_run, tmp_path):
    """Devuelve un Path aunque la salida se pase como str."""
    salida = str(tmp_path / "salida.mp4")
    assert change_video_chroma("entrada", salida, "4:2:0") == Path(salida)


@pytest.mark.parametrize("modo", ["4:1:1", "420", "", "yuv420p"])
@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_modo_invalido_da_value_error_sin_llamar_a_ffmpeg(mock_run, modo):
    """Un modo que no es de los tres -> ValueError y ffmpeg ni se llama."""
    with pytest.raises(ValueError, match="modo de croma no válido"):
        change_video_chroma("entrada", "salida.mp4", modo)
    mock_run.assert_not_called()


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(1, "Invalid data found"))
def test_lanza_error_si_ffmpeg_falla(mock_run, tmp_path):
    """Código != 0 -> FFmpegError con el modo y el motivo."""
    with pytest.raises(FFmpegError, match="código 1") as info:
        change_video_chroma("entrada", tmp_path / "salida.mp4", "4:2:2")
    assert "4:2:2 (yuv422p)" in str(info.value)
    assert "Invalid data found" in str(info.value)


# --- Con ffmpeg de verdad ----------------------------------------------------

@pytest.fixture
def video_con_audio(tmp_path) -> Path:
    """MP4 sintético de 64x48, 1 s, con audio (yuv420p, como BBB)."""
    ruta = tmp_path / "entrada.mp4"
    ruta.write_bytes(generar_video(64, 48, audio=True))
    return ruta


@hay_ffmpeg
@pytest.mark.parametrize("modo", list(MODOS))
def test_real_pix_fmt_perfil_y_audio(video_con_audio, tmp_path, modo):
    """Cada modo sale con su pix_fmt y su perfil de H.264, con audio."""
    pix_fmt, perfil, bpp = MODOS[modo]
    salida = change_video_chroma(video_con_audio, tmp_path / "salida.mp4",
                                 modo)
    video = _stream_de_video(salida)
    assert f"Video: h264 ({perfil})" in video, video
    assert pix_fmt in video
    assert bytes_por_pixel(salida.read_bytes()) == bpp


@hay_ffmpeg
def test_real_sin_audio(tmp_path):
    """Sin audio en la entrada, el "?" de ``-map 0:a:0?`` evita el error."""
    entrada = tmp_path / "mudo.mp4"
    entrada.write_bytes(generar_video(64, 48, audio=False))
    salida = change_video_chroma(entrada, tmp_path / "salida.mp4", "4:4:4")
    assert "yuv444p" in _stream_de_video(salida)


@hay_ffmpeg
def test_real_4_2_0_es_el_que_menos_ocupa(tmp_path):
    """Con los mismos ajustes, 4:2:0 es el MP4 más pequeño. Entre 4:4:4 y
    4:2:2 no hay un orden fijo: con este testsrc el 4:4:4 ocupa MENOS que
    el 4:2:2 (12080 vs 12690 bytes en el Mac). En H.264 el tamaño no
    sigue el 3 : 2 : 1,5 de los crudos (ver S2_RESULTS.md, ex3)."""
    entrada = tmp_path / "entrada.mp4"
    entrada.write_bytes(generar_video(320, 240, segundos=2, audio=False))
    tamanos = [
        change_video_chroma(entrada, tmp_path / f"{i}.mp4", modo)
        .stat().st_size
        for i, modo in enumerate(MODOS)
    ]
    assert tamanos[2] < min(tamanos[0], tamanos[1])


@hay_ffmpeg
def test_real_tamano_impar(tmp_path):
    """Ancho impar: 4:4:4 funciona (no hay bloques de croma), pero 4:2:0
    no se puede (el croma va en bloques de 2x2) -> FFmpegError."""
    entrada = tmp_path / "impar.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                    "testsrc=size=63x48:rate=10:duration=1",
                    "-c:v", "libx264", "-pix_fmt", "yuv444p", str(entrada)],
                   check=True)
    change_video_chroma(entrada, tmp_path / "ok.mp4", "4:4:4")
    with pytest.raises(FFmpegError):
        change_video_chroma(entrada, tmp_path / "mal.mp4", "4:2:0")
