"""Tests de services.video_convert (P2, ex2: conversor de códecs).

Con ``subprocess.run`` parcheado se comprueba el comando; con ffmpeg de
verdad (skip si no está), el códec de la salida y las entradas raras que
fallaban al principio: tamaño impar y audio 5.1.
"""

import json
import shutil
import subprocess
from pathlib import Path
from unittest import mock

import pytest

from services.ffmpeg_runner import FFmpegError, run_ffmpeg, run_ffprobe
from services.video_convert import CODECS, RECORTE_A_PAR, convert_video
from tests.helpers import generar_video

SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"

hay_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None,
                                reason="ffmpeg no está instalado")

# códec -> (argumentos del encoder, audio)
COMANDOS = {
    "vp8": (["-c:v", "libvpx", "-deadline", "good", "-cpu-used", "2"],
            "libopus"),
    "vp9": (["-c:v", "libvpx-vp9", "-deadline", "good", "-cpu-used", "4",
             "-row-mt", "1"], "libopus"),
    "h265": (["-c:v", "libx265", "-preset", "medium", "-tag:v", "hvc1"],
             "aac"),
    "av1": (["-c:v", "libsvtav1", "-preset", "8", "-svtav1-params",
             "lp=1"], "libopus"),
}

# códec -> (codec_name de ffprobe para vídeo y audio)
FFPROBE = {"vp8": ("vp8", "opus"), "vp9": ("vp9", "opus"),
           "h265": ("hevc", "aac"), "av1": ("av1", "opus")}


def _proceso(returncode: int, stderr: str = "") -> subprocess.CompletedProcess:
    """Resultado falso de subprocess.run con el código indicado."""
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout="", stderr=stderr)


def _pistas(ruta: Path) -> list[dict]:
    """Las pistas del archivo según ffprobe."""
    return json.loads(run_ffprobe(["-v", "error", "-print_format", "json",
                                   "-show_streams", str(ruta)]))["streams"]


# --- Comando (sin ffmpeg) ----------------------------------------------------

@pytest.mark.parametrize("codec", list(COMANDOS))
@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_comando_de_cada_codec(mock_run, tmp_path, codec):
    """Solo cambian el encoder y el audio; el resto es igual."""
    entrada, salida = tmp_path / "entrada", tmp_path / "salida.x"
    video, audio = COMANDOS[codec]
    assert convert_video(entrada, salida, codec, 700) == salida
    assert mock_run.call_args.args[0] == [
        "ffmpeg", "-y", "-i", str(entrada),
        "-map", "0:v:0", "-map", "0:a:0?",
        "-vf", RECORTE_A_PAR, *video,
        "-b:v", "700k", "-pix_fmt", "yuv420p",
        "-c:a", audio, "-ac", "2", str(salida),
    ]


@pytest.mark.parametrize("codec", ["h264", "VP9", ""])
@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_codec_invalido_no_llama_a_ffmpeg(mock_run, codec):
    """Un códec que no está en CODECS -> ValueError."""
    with pytest.raises(ValueError, match="códec no válido"):
        convert_video("entrada", "salida.mp4", codec, 500)
    mock_run.assert_not_called()


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(1, "Unknown encoder"))
def test_error_de_ffmpeg_dice_el_codec(mock_run):
    """Código != 0 -> FFmpegError con el códec y el motivo."""
    with pytest.raises(FFmpegError, match="AV1") as info:
        convert_video("entrada", "salida.webm", "av1", 500)
    assert "Unknown encoder" in str(info.value)


# --- Con ffmpeg de verdad ----------------------------------------------------

@hay_ffmpeg
@pytest.mark.parametrize("codec", list(CODECS))
def test_real_codec_tamano_y_audio(tmp_path, codec):
    """La salida lleva el códec pedido, el mismo tamaño y audio."""
    entrada = tmp_path / "entrada"
    entrada.write_bytes(generar_video(128, 96))
    salida = tmp_path / f"salida.{CODECS[codec].extension}"
    video, audio = _pistas(convert_video(entrada, salida, codec, 200))
    assert (video["codec_name"], audio["codec_name"]) == FFPROBE[codec]
    assert (video["width"], video["height"]) == (128, 96)
    assert video["pix_fmt"] == "yuv420p"
    if codec == "h265":
        assert video["codec_tag_string"] == "hvc1"


@hay_ffmpeg
@pytest.mark.parametrize("codec", list(CODECS))
def test_real_tamano_impar_y_audio_5_1(tmp_path, codec):
    """129x97 en 4:4:4 con AC3 5.1: sale 128x96, yuv420p y estéreo."""
    entrada = tmp_path / "raro.mkv"
    run_ffmpeg(["-y", "-f", "lavfi", "-i",
                "testsrc=size=129x97:rate=10:duration=1",
                "-f", "lavfi", "-i", "sine=duration=1",
                "-c:v", "libx264", "-pix_fmt", "yuv444p",
                "-c:a", "ac3", "-ac", "6", str(entrada)])
    salida = tmp_path / f"salida.{CODECS[codec].extension}"
    video, audio = _pistas(convert_video(entrada, salida, codec, 200))
    assert (video["width"], video["height"]) == (128, 96)
    assert video["pix_fmt"] == "yuv420p"
    assert audio["channels"] == 2


@hay_ffmpeg
def test_real_sin_audio(tmp_path):
    """Sin audio en la entrada, la salida solo tiene el vídeo."""
    entrada = tmp_path / "entrada"
    entrada.write_bytes(generar_video(128, 96, audio=False))
    salida = convert_video(entrada, tmp_path / "s.webm", "vp8", 200)
    assert [p["codec_type"] for p in _pistas(salida)] == ["video"]
