"""Tests de services.video_tracks (S2, ex6: contador de pistas).

- **Con la salida de ffprobe simulada**: ``summarize_tracks`` es una
  función pura y se prueba con JSON escritos a mano (el del MP4 del ex5
  recortado, uno de MKV con etiquetas en mayúsculas, uno vacío...).
- **Con ffprobe de verdad** (skip si no está): vídeos sintéticos
  (``testsrc`` + ``sine``), nunca Big Buck Bunny.

Fuentes:
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - ``skipif`` + ``shutil.which``:
      https://docs.pytest.org/en/stable/how-to/skipping.html
"""

import json
import shutil
import subprocess
from unittest import mock

import pytest

from services.ffmpeg_runner import FFmpegError, ffmpeg_work_dir
from services.video_tracks import (SinPistasError, count_tracks,
                                   summarize_tracks)
from tests.helpers import generar_video, generar_video_con_audios

SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"

hay_ffprobe = pytest.mark.skipif(shutil.which("ffprobe") is None,
                                 reason="ffprobe no está instalado")

# Lo que da ffprobe con media/bbb_container.mp4 (ex5), recortado.
# Fíjate en que el título sale como "name" (MP4) y el vídeo con "und".
FFPROBE_CONTENEDOR = {
    "streams": [
        {"index": 0, "codec_name": "h264",
         "codec_long_name": "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10",
         "codec_type": "video", "width": 320, "height": 180,
         "tags": {"language": "und", "handler_name": "VideoHandler"}},
        {"index": 1, "codec_name": "aac",
         "codec_long_name": "AAC (Advanced Audio Coding)",
         "codec_type": "audio", "channels": 1,
         "tags": {"language": "eng", "name": "AAC mono"}},
        {"index": 2, "codec_name": "mp3",
         "codec_long_name": "MP3 (MPEG audio layer 3)",
         "codec_type": "audio", "channels": 2,
         "tags": {"language": "eng", "name": "MP3 estéreo 96 kb/s"}},
        {"index": 3, "codec_name": "ac3",
         "codec_long_name": "ATSC A/52A (AC-3)",
         "codec_type": "audio", "channels": 2,
         "tags": {"language": "eng", "name": "AC3 estéreo 192 kb/s"}},
    ],
    "format": {"nb_streams": 4},
}


def _proceso(returncode: int, stdout: str = "",
             stderr: str = "") -> subprocess.CompletedProcess:
    """Resultado falso de subprocess.run."""
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout=stdout, stderr=stderr)


# --- summarize_tracks (sin ffprobe) ------------------------------------------

def test_contenedor_del_ex5_tiene_4_pistas():
    """1 vídeo h264 + 3 audios (aac, mp3, ac3), con título e idioma."""
    resultado = summarize_tracks(FFPROBE_CONTENEDOR)
    assert resultado["total"] == 4
    assert resultado["by_type"] == {"video": 1, "audio": 3}
    assert [p["codec"] for p in resultado["tracks"]] == ["h264", "aac",
                                                         "mp3", "ac3"]
    assert resultado["tracks"][0] == {
        "index": 0, "type": "video", "codec": "h264",
        "codec_long_name": "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10",
        "language": None,           # "und" -> None
        "title": None,
        "channels": None,           # el vídeo no tiene canales
        "width": 320, "height": 180,
    }
    assert resultado["tracks"][1] == {
        "index": 1, "type": "audio", "codec": "aac",
        "codec_long_name": "AAC (Advanced Audio Coding)",
        "language": "eng", "title": "AAC mono", "channels": 1,
        "width": None, "height": None,   # el audio no tiene tamaño
    }


def test_mkv_con_title_y_etiquetas_en_mayusculas():
    """En MKV el título es "title" (gana a "name") y las claves pueden ir
    en mayúsculas; los subtítulos también cuentan."""
    datos = {"streams": [
        {"index": 0, "codec_type": "video", "codec_name": "vp9",
         "width": 64, "height": 48},
        {"index": 1, "codec_type": "audio", "codec_name": "opus",
         "channels": 6,
         "tags": {"LANGUAGE": "spa", "TITLE": "Castellano 5.1",
                  "name": "otro"}},
        {"index": 2, "codec_type": "subtitle", "codec_name": "subrip",
         "tags": {"language": "cat"}},
    ]}
    resultado = summarize_tracks(datos)
    assert resultado["by_type"] == {"video": 1, "audio": 1, "subtitle": 1}
    audio = resultado["tracks"][1]
    assert (audio["language"], audio["title"]) == ("spa", "Castellano 5.1")
    assert audio["channels"] == 6
    sub = resultado["tracks"][2]
    assert (sub["type"], sub["codec"], sub["language"]) == \
        ("subtitle", "subrip", "cat")
    assert sub["width"] is None and sub["channels"] is None


def test_campos_que_faltan_salen_como_none():
    """Una pista de datos sin casi nada; sin tipo se cuenta "unknown"."""
    datos = {"streams": [{"index": 0, "codec_type": "data"}, {"index": 1}]}
    resultado = summarize_tracks(datos)
    assert resultado["total"] == 2
    assert resultado["by_type"] == {"data": 1, "unknown": 1}
    assert resultado["tracks"][0]["codec"] is None
    assert resultado["tracks"][1]["type"] is None


@pytest.mark.parametrize("datos", [{}, {"streams": []},
                                   {"streams": None}])
def test_sin_pistas_lanza_error(datos):
    """Sin pistas -> SinPistasError (el router da 400)."""
    with pytest.raises(SinPistasError):
        summarize_tracks(datos)


# --- count_tracks con subprocess parcheado -----------------------------------

def test_count_tracks_llama_a_ffprobe_con_show_streams(tmp_path):
    """Usa el mismo probe del ex4: ffprobe en JSON con -show_streams."""
    salida = json.dumps(FFPROBE_CONTENEDOR)
    with mock.patch(SUBPROCESS_RUN,
                    return_value=_proceso(0, stdout=salida)) as run:
        resultado = count_tracks(tmp_path / "entrada")
    comando = run.call_args.args[0]
    assert comando[0] == "ffprobe"
    assert "-show_streams" in comando
    assert comando[comando.index("-print_format") + 1] == "json"
    assert comando[-1] == str(tmp_path / "entrada")
    assert resultado["total"] == 4


def test_count_tracks_propaga_el_error_de_ffprobe(tmp_path):
    """ffprobe falla -> FFmpegError (el router da 400)."""
    with mock.patch(SUBPROCESS_RUN,
                    return_value=_proceso(1, stderr="Invalid data")):
        with pytest.raises(FFmpegError):
            count_tracks(tmp_path / "entrada")


# --- Con ffprobe de verdad ---------------------------------------------------

def _contar(mp4: bytes) -> dict:
    """Guarda los bytes en ffmpeg_work_dir() y cuenta sus pistas."""
    with ffmpeg_work_dir() as carpeta:
        entrada = carpeta / "entrada"
        entrada.write_bytes(mp4)
        return count_tracks(entrada)


@hay_ffprobe
def test_video_con_dos_audios_de_verdad():
    """1 vídeo h264 + 2 audios (aac y ac3) con su idioma."""
    resultado = _contar(generar_video_con_audios(audios=2))
    assert resultado["total"] == 3
    assert resultado["by_type"] == {"video": 1, "audio": 2}
    video, aac, ac3 = resultado["tracks"]
    assert (video["codec"], video["width"], video["height"]) == \
        ("h264", 32, 24)
    assert [p["index"] for p in resultado["tracks"]] == [0, 1, 2]
    assert (aac["codec"], aac["language"], aac["channels"]) == \
        ("aac", "spa", 1)
    assert (ac3["codec"], ac3["language"]) == ("ac3", "eng")


@hay_ffprobe
def test_video_sin_audio_de_verdad():
    """Solo vídeo -> 1 pista."""
    resultado = _contar(generar_video(32, 24, audio=False))
    assert resultado["total"] == 1
    assert resultado["by_type"] == {"video": 1}
    assert resultado["tracks"][0]["type"] == "video"
