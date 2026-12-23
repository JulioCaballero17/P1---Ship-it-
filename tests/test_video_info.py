"""Tests de services.video_info (S2, ex4: información de un vídeo).

- **Con la salida de ffprobe simulada**: ``summarize`` es una función pura
  y se prueba con JSON escritos a mano (el de ``media/bbb_20s.mp4``
  recortado, uno sin audio, uno de MKV sin bitrates...). ``probe`` se
  prueba parcheando ``subprocess.run`` para ver el comando exacto.
- **Con ffprobe de verdad** (skip si no está): vídeo sintético
  (``testsrc`` + ``sine``), nunca Big Buck Bunny.

Fuentes:
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - ``skipif`` + ``shutil.which``:
      https://docs.pytest.org/en/stable/how-to/skipping.html
    - ``pytest.approx``:
      https://docs.pytest.org/en/stable/reference/reference.html#pytest-approx
"""

import json
import shutil
import subprocess
from unittest import mock

import pytest

from services.ffmpeg_runner import FFmpegError
from services.video_info import (SinPistaDeVideoError, get_video_info, probe,
                                 summarize)
from tests.helpers import generar_video

SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"

hay_ffprobe = pytest.mark.skipif(shutil.which("ffprobe") is None,
                                 reason="ffprobe no está instalado")

# Lo que da ffprobe con media/bbb_20s.mp4 (recortado a lo que se usa).
# Fíjate en que casi todos los números son TEXTO.
FFPROBE_BBB = {
    "streams": [
        {"index": 0, "codec_name": "h264",
         "codec_long_name": "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10",
         "profile": "Constrained Baseline", "codec_type": "video",
         "width": 320, "height": 180, "pix_fmt": "yuv420p", "level": 13,
         "r_frame_rate": "24/1", "avg_frame_rate": "24/1",
         "duration": "20.000000", "bit_rate": "656143",
         "nb_frames": "480"},
        {"index": 1, "codec_name": "aac", "profile": "LC",
         "codec_type": "audio", "sample_fmt": "fltp",
         "sample_rate": "48000", "channels": 2,
         "channel_layout": "stereo", "r_frame_rate": "0/0",
         "avg_frame_rate": "0/0", "bit_rate": "160874",
         "nb_frames": "938"},
    ],
    "format": {"nb_streams": 2, "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
               "format_long_name": "QuickTime / MOV",
               "duration": "20.010667", "size": "2054511",
               "bit_rate": "821366"},
}


def _proceso(returncode: int, stdout: str = "",
             stderr: str = "") -> subprocess.CompletedProcess:
    """Resultado falso de subprocess.run."""
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout=stdout, stderr=stderr)


# --- summarize (sin ffprobe) -------------------------------------------------

def test_summarize_bbb():
    """Los textos de ffprobe se convierten a int/float y cada campo sale
    de donde toca."""
    assert summarize(FFPROBE_BBB) == {
        "container": {
            "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
            "format_long_name": "QuickTime / MOV",
            "duration_s": 20.011,
            "size_bytes": 2054511,
            "bit_rate": 821366,
            "nb_streams": 2,
        },
        "video": {
            "codec_name": "h264",
            "codec_long_name": "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10",
            "profile": "Constrained Baseline",
            "level": 13,
            "width": 320,
            "height": 180,
            "fps": 24.0,
            "pix_fmt": "yuv420p",
            "bit_rate": 656143,
            "nb_frames": 480,
        },
        "audio": {
            "codec_name": "aac",
            "sample_rate": 48000,
            "channels": 2,
            "channel_layout": "stereo",
            "bit_rate": 160874,
        },
    }


@pytest.mark.parametrize("fraccion, fps", [
    ("24/1", 24.0),
    ("30000/1001", 29.97),
    ("24000/1001", 23.976),
    ("25/2", 12.5),
    ("0/0", None),          # ffprobe no lo sabe
    ("0/1", None),
    ("N/A", None),
    (None, None),
])
def test_fps_desde_avg_frame_rate(fraccion, fps):
    """fps = la fracción avg_frame_rate en decimal (3 decimales)."""
    datos = {"streams": [{"codec_type": "video",
                          "avg_frame_rate": fraccion,
                          "r_frame_rate": "50/1"}],
             "format": {}}
    assert summarize(datos)["video"]["fps"] == fps


def test_campos_que_faltan_son_none():
    """Un MKV no guarda bitrate ni nb_frames por pista; level -99 =
    desconocido; "N/A" = no lo sabe. Todo eso -> None, sin errores."""
    datos = {
        "streams": [{"codec_type": "video", "codec_name": "vp9",
                     "width": 64, "height": 48, "level": -99,
                     "avg_frame_rate": "10/1", "bit_rate": "N/A"},
                    {"codec_type": "audio", "codec_name": "opus",
                     "sample_rate": "48000", "channels": 1}],
        "format": {"format_name": "matroska,webm", "duration": "1.000000"},
    }
    info = summarize(datos)
    assert info["video"]["level"] is None
    assert info["video"]["profile"] is None
    assert info["video"]["pix_fmt"] is None
    assert info["video"]["bit_rate"] is None
    assert info["video"]["nb_frames"] is None
    assert info["audio"]["bit_rate"] is None
    assert info["audio"]["channel_layout"] is None
    assert info["container"]["size_bytes"] is None
    assert info["container"]["bit_rate"] is None
    # nb_streams no viene en "format": se cuentan las pistas.
    assert info["container"]["nb_streams"] == 2


def test_sin_audio_audio_es_none():
    """Sin pista de audio -> "audio": None."""
    datos = {"streams": [FFPROBE_BBB["streams"][0]],
             "format": FFPROBE_BBB["format"]}
    assert summarize(datos)["audio"] is None


def test_usa_la_primera_pista_de_cada_tipo():
    """Con dos pistas de vídeo y dos de audio, se usa la primera."""
    datos = {"streams": [
        {"codec_type": "audio", "codec_name": "aac"},
        {"codec_type": "video", "codec_name": "h264"},
        {"codec_type": "subtitle", "codec_name": "mov_text"},
        {"codec_type": "video", "codec_name": "mjpeg"},
        {"codec_type": "audio", "codec_name": "mp3"},
    ], "format": {}}
    info = summarize(datos)
    assert info["video"]["codec_name"] == "h264"
    assert info["audio"]["codec_name"] == "aac"


@pytest.mark.parametrize("datos", [
    {"streams": [{"codec_type": "audio", "codec_name": "pcm_s16le"}],
     "format": {"format_name": "wav"}},
    {"streams": [], "format": {}},
    {},
], ids=["solo-audio", "sin-pistas", "vacio"])
def test_sin_pista_de_video(datos):
    """Sin pista de vídeo -> SinPistaDeVideoError (el router da 400)."""
    with pytest.raises(SinPistaDeVideoError, match="pista de vídeo"):
        summarize(datos)


def test_sin_pista_de_video_es_value_error():
    """Es un ValueError (el archivo no vale para este endpoint)."""
    assert issubclass(SinPistaDeVideoError, ValueError)


def test_duracion_infinita_o_nan_es_none():
    """NaN/inf no se pueden poner en JSON -> None."""
    for valor in ["nan", "inf"]:
        datos = {"streams": [{"codec_type": "video"}],
                 "format": {"duration": valor}}
        assert summarize(datos)["container"]["duration_s"] is None


# --- probe (comando, sin ffprobe) --------------------------------------------

@mock.patch(SUBPROCESS_RUN,
            return_value=_proceso(0, stdout=json.dumps(FFPROBE_BBB)))
def test_probe_comando_y_json(mock_run, tmp_path):
    """Ejecuta ffprobe con -v error -print_format json -show_format
    -show_streams y devuelve el JSON como dict."""
    entrada = tmp_path / "entrada"
    assert probe(entrada) == FFPROBE_BBB
    assert mock_run.call_args.args[0] == [
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(entrada),
    ]


@mock.patch(SUBPROCESS_RUN,
            return_value=_proceso(0, stdout=json.dumps(FFPROBE_BBB)))
def test_get_video_info_con_salida_simulada(mock_run, tmp_path):
    """get_video_info = probe + summarize."""
    info = get_video_info(tmp_path / "entrada")
    assert info == summarize(FFPROBE_BBB)


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(
    1, stderr="entrada: Invalid data found when processing input"))
def test_probe_archivo_ilegible(mock_run, tmp_path):
    """ffprobe falla -> FFmpegError (el router da 400)."""
    with pytest.raises(FFmpegError, match="ffprobe falló"):
        get_video_info(tmp_path / "entrada")


# --- Con ffprobe de verdad ---------------------------------------------------

@hay_ffprobe
def test_real_video_sintetico(tmp_path):
    """MP4 sintético de 64x48, 2 s, 10 fps con audio: ffprobe de verdad."""
    entrada = tmp_path / "entrada"
    entrada.write_bytes(generar_video(64, 48, segundos=2, audio=True))
    info = get_video_info(entrada)

    assert "mp4" in info["container"]["format_name"]
    assert info["container"]["duration_s"] == pytest.approx(2, abs=0.1)
    assert info["container"]["size_bytes"] == entrada.stat().st_size
    assert info["container"]["nb_streams"] == 2

    video = info["video"]
    assert video["codec_name"] == "h264"
    assert (video["width"], video["height"]) == (64, 48)
    assert video["fps"] == 10.0
    assert video["pix_fmt"] == "yuv420p"
    assert video["nb_frames"] == 20
    assert video["profile"] == "High"      # libx264 + yuv420p
    assert isinstance(video["level"], int)
    assert video["bit_rate"] > 0

    audio = info["audio"]
    assert audio["codec_name"] == "aac"
    assert audio["channels"] == 1           # sine = mono
    assert audio["sample_rate"] == 44100    # frecuencia por defecto de sine


@hay_ffprobe
def test_real_sin_audio(tmp_path):
    """Sin audio -> audio None y una sola pista."""
    entrada = tmp_path / "entrada"
    entrada.write_bytes(generar_video(32, 24, audio=False))
    info = get_video_info(entrada)
    assert info["audio"] is None
    assert info["container"]["nb_streams"] == 1


@hay_ffprobe
def test_real_archivo_que_no_es_video(tmp_path):
    """Texto -> ffprobe falla -> FFmpegError."""
    entrada = tmp_path / "entrada"
    entrada.write_bytes(b"esto no es un video")
    with pytest.raises(FFmpegError, match="ffprobe falló"):
        get_video_info(entrada)
