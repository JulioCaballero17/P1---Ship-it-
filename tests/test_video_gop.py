"""Tests de services.video_gop (S2, ex9: explorador de GOP).

- **Con la salida de ffprobe simulada**: ``summarize_gop`` es una función
  pura y se prueba con JSON escritos a mano.
- **Con el comando parcheado**: se mira que ``-g``, ``-bf`` y
  ``-sc_threshold 0`` llegan a ffmpeg.
- **Con ffmpeg/ffprobe de verdad** (skip si no están): vídeos sintéticos
  (``testsrc``), nunca Big Buck Bunny.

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
from services.video_gop import (SinFotogramasError, analyze_gop,
                                encode_gop, summarize_gop)
from tests.helpers import generar_video

SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"

hay_ffmpeg = pytest.mark.skipif(
    shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
    reason="ffmpeg/ffprobe no está instalado")


def _frame(tipo: str, tamano: int, clave: int = 0,
           tiempo: str = "0.000000") -> dict:
    """Un fotograma como lo escribe ffprobe (números como texto)."""
    return {"pict_type": tipo, "pkt_size": str(tamano), "key_frame": clave,
            "best_effort_timestamp_time": tiempo}


# I B B P | I P (dos GOPs: 4 y 2).
FFPROBE_FRAMES = {"frames": [
    _frame("I", 1000, 1, "0.000000"),
    _frame("B", 100, 0, "0.041667"),
    _frame("B", 120, 0, "0.083333"),
    _frame("P", 400, 0, "0.125000"),
    _frame("I", 900, 1, "0.166667"),
    _frame("P", 300, 0, "0.208333"),
]}


def _proceso(returncode: int, stdout: str = "",
             stderr: str = "") -> subprocess.CompletedProcess:
    """Resultado falso de subprocess.run."""
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout=stdout, stderr=stderr)


# --- summarize_gop (sin ffprobe) ---------------------------------------------

def test_secuencia_y_fotogramas():
    """Secuencia en texto y cada fotograma con n, type, size, key_frame
    y time convertidos a número/bool."""
    r = summarize_gop(FFPROBE_FRAMES)
    assert r["sequence"] == "IBBPIP"
    assert r["frames"][0] == {"n": 0, "type": "I", "size": 1000,
                              "key_frame": True, "time": 0.0}
    assert r["frames"][3] == {"n": 3, "type": "P", "size": 400,
                              "key_frame": False, "time": 0.125}


def test_resumen_por_tipo_y_gops():
    """Cuenta, media y total de I/P/B; posiciones de I y longitudes."""
    resumen = summarize_gop(FFPROBE_FRAMES)["summary"]
    assert resumen["total_frames"] == 6
    assert resumen["total_size"] == 2820
    assert resumen["by_type"] == {
        "I": {"count": 2, "avg_size": 950.0, "total_size": 1900},
        "P": {"count": 2, "avg_size": 350.0, "total_size": 700},
        "B": {"count": 2, "avg_size": 110.0, "total_size": 220},
    }
    assert resumen["i_positions"] == [0, 4]
    assert resumen["gop_lengths"] == [4, 2]


def test_sin_b_la_media_es_none():
    """Un tipo que no aparece: count 0 y avg_size None."""
    datos = {"frames": [_frame("I", 10, 1), _frame("P", 5)]}
    b = summarize_gop(datos)["summary"]["by_type"]["B"]
    assert b == {"count": 0, "avg_size": None, "total_size": 0}


def test_campos_raros_o_que_faltan():
    """Sin pict_type -> "?"; sin tamaño -> 0; tiempo "N/A" -> None; los
    tipos de 2 letras ocupan 1 carácter; antes del primer I no hay GOP."""
    datos = {"frames": [{"key_frame": 0}, _frame("BI", 7),
                        {"pict_type": "I", "pkt_size": "N/A",
                         "best_effort_timestamp_time": "N/A"}]}
    r = summarize_gop(datos)
    assert r["sequence"] == "?BI"
    assert r["frames"][0]["type"] == "?"
    assert r["frames"][2]["size"] == 0
    assert r["frames"][2]["time"] is None
    assert r["summary"]["i_positions"] == [2]
    assert r["summary"]["gop_lengths"] == [1]


@pytest.mark.parametrize("datos", [{}, {"frames": []}, {"frames": None}])
def test_sin_fotogramas_lanza_error(datos):
    """Sin fotogramas -> SinFotogramasError (el router da 400)."""
    with pytest.raises(SinFotogramasError):
        summarize_gop(datos)


# --- Con subprocess parcheado ------------------------------------------------

def test_analyze_gop_llama_a_ffprobe_con_show_frames(tmp_path):
    """ffprobe en JSON, solo la primera pista de vídeo y solo los campos
    que hacen falta."""
    with mock.patch(SUBPROCESS_RUN, return_value=_proceso(
            0, stdout=json.dumps(FFPROBE_FRAMES))) as run:
        r = analyze_gop(tmp_path / "entrada")
    comando = run.call_args.args[0]
    assert comando[0] == "ffprobe"
    assert "-show_frames" in comando
    assert comando[comando.index("-select_streams") + 1] == "v:0"
    assert comando[comando.index("-show_entries") + 1] == (
        "frame=pict_type,pkt_size,key_frame,best_effort_timestamp_time")
    assert comando[comando.index("-print_format") + 1] == "json"
    assert comando[-1] == str(tmp_path / "entrada")
    assert r["sequence"] == "IBBPIP"


def test_analyze_gop_propaga_el_error_de_ffprobe(tmp_path):
    """ffprobe falla -> FFmpegError (el router da 400)."""
    with mock.patch(SUBPROCESS_RUN,
                    return_value=_proceso(1, stderr="Invalid data")):
        with pytest.raises(FFmpegError):
            analyze_gop(tmp_path / "entrada")


def test_encode_gop_comando(tmp_path):
    """libx264 con -g, -bf y -sc_threshold 0, y la salida al final."""
    with mock.patch(SUBPROCESS_RUN, return_value=_proceso(0)) as run:
        salida = encode_gop(tmp_path / "entrada", tmp_path / "s.mp4", 48, 2)
    comando = run.call_args.args[0]
    assert comando[0] == "ffmpeg"

    def valor(opcion):
        return comando[comando.index(opcion) + 1]

    assert valor("-c:v") == "libx264"
    assert valor("-g") == "48"
    assert valor("-bf") == "2"
    assert valor("-sc_threshold") == "0"
    assert valor("-pix_fmt") == "yuv420p"
    assert comando[-1] == str(tmp_path / "s.mp4")
    assert salida == tmp_path / "s.mp4"


# --- Con ffmpeg/ffprobe de verdad --------------------------------------------

def _recodificar_y_analizar(g: int, bf: int, segundos: int = 3) -> dict:
    """Genera un testsrc (10 fps), lo recodifica con g/bf y lo analiza."""
    with ffmpeg_work_dir() as carpeta:
        entrada = carpeta / "entrada"
        salida = carpeta / "salida.mp4"
        entrada.write_bytes(generar_video(64, 48, segundos=segundos,
                                          audio=False))
        encode_gop(entrada, salida, g, bf)
        return analyze_gop(salida)


@hay_ffmpeg
def test_g10_sin_b_de_verdad():
    """30 fotogramas, g=10, bf=0: I cada 10 y ningún B."""
    r = _recodificar_y_analizar(10, 0)
    resumen = r["summary"]
    assert resumen["total_frames"] == 30
    assert resumen["i_positions"] == [0, 10, 20]
    assert resumen["gop_lengths"] == [10, 10, 10]
    assert resumen["by_type"]["B"]["count"] == 0
    assert set(r["sequence"]) == {"I", "P"}
    assert all(f["key_frame"] == (f["type"] == "I") for f in r["frames"])
    assert resumen["total_size"] == sum(f["size"] for f in r["frames"])


@hay_ffmpeg
def test_con_b_de_verdad():
    """g=15, bf=2: I cada 15, hay B y nunca más de 2 seguidos."""
    r = _recodificar_y_analizar(15, 2)
    assert r["summary"]["i_positions"] == [0, 15]
    assert r["summary"]["by_type"]["B"]["count"] > 0
    assert "BBB" not in r["sequence"]
