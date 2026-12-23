"""Tests de services.video_loudness (P2, ex7: medir y normalizar LUFS)."""

import json
import math
import shutil
from pathlib import Path

import pytest

from services import video_loudness
from services.ffmpeg_runner import run_ffmpeg
from services.video_info import get_video_info
from services.video_loudness import (MKV, MP4, WEBM, SilencioError,
                                     SinAudioError, Volumen, contenedor_para,
                                     filtro_para, measure_loudness,
                                     normalize_loudness)

hay_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None,
                                reason="ffmpeg no está instalado")
H264_AAC = ("-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac")
# Ruido flojo con un golpe 30 veces más fuerte en el segundo 2.
GOLPE = "anoisesrc=d=5:a=0.02,volume='if(between(t,2,2.1),30,1)':eval=frame"


def _video(ruta: Path, audio: str | None, *extra: str) -> Path:
    """Vídeo sintético de 5 s con el audio de una fuente ``lavfi``."""
    args = ["-y", "-f", "lavfi", "-i", "testsrc=size=64x48:rate=10:duration=5"]
    if audio:
        args += ["-f", "lavfi", "-i", audio]
    run_ffmpeg([*args, *(extra or H264_AAC), str(ruta)])
    return ruta


# --- Sin ffmpeg --------------------------------------------------------------

@pytest.mark.parametrize("volumen, esperado", [
    (Volumen(-20.0, 5.0, -10.0), "volume=6.00dB"),      # quedaría en -4
    (Volumen(-8.0, 5.0, 0.5), "volume=-6.00dB"),        # bajar siempre cabe
    (Volumen(-20.0, 5.0, -7.5), "volume=6.00dB"),       # justo en el techo
    (Volumen(-20.0, 5.0, -7.4), "loudnorm=I=-14.0:TP=-1.5"),
    (Volumen(-14.0, 5.0, 0.0), "loudnorm=I=-14.0:TP=-1.5"),
])
def test_solo_comprime_si_el_pico_no_cabe(volumen, esperado):
    """Fader si el pico queda bajo el techo; si no, loudnorm. Siempre
    mezclando antes a estéreo."""
    filtro = filtro_para(volumen, -14.0)
    assert filtro.startswith(f"aformat=channel_layouts=stereo,{esperado}")


@pytest.mark.parametrize("codec, contenedor", [
    ("h264", MP4), ("hevc", MP4), ("av1", MP4), ("vp8", WEBM),
    ("vp9", WEBM), ("theora", MKV), (None, MKV)])
def test_contenedor_segun_el_codec(codec, contenedor):
    """La imagen se copia, así que manda su códec."""
    assert contenedor_para(codec) is contenedor


def test_vale_la_ultima_medida_completa(monkeypatch):
    """El último bloque puede venir sin medidas."""
    def bloque(lufs):
        return {"tags": {"lavfi.r128.I": lufs, "lavfi.r128.LRA": "4.21",
                         "lavfi.r128.true_peak": "0.5"}}

    salida = json.dumps({"frames": [bloque("-40"), bloque("-20.04"), {}]})
    monkeypatch.setattr(video_loudness, "get_video_info",
                        lambda entrada: {"audio": {}})
    monkeypatch.setattr(video_loudness, "run_ffprobe",
                        lambda *args, **kwargs: salida)
    assert measure_loudness("x") == Volumen(-20.0, 4.2, -6.0)


# --- Con ffmpeg de verdad ----------------------------------------------------

@hay_ffmpeg
def test_real_mide_un_tono(tmp_path):
    """Un seno de 1 kHz con pico en -20 dBFS en los dos canales da -20 LUFS
    (así se calibra BS.1770)."""
    seno = "0.1*sin(2*PI*1000*t)"
    video = _video(tmp_path / "v.mkv", f"aevalsrc={seno}|{seno}:d=5",
                   "-c:v", "libx264", "-c:a", "pcm_s16le")
    volumen = measure_loudness(video)
    assert volumen.lufs == pytest.approx(-20.0, abs=0.3)
    assert volumen.pico_dbtp == pytest.approx(-20.0, abs=0.3)
    assert volumen.lra == pytest.approx(0.0, abs=0.2)


@hay_ffmpeg
@pytest.mark.parametrize("nombre", ["con espacio", "a,b;c", "it's [1]",
                                    "dos:puntos"])
def test_real_rutas_con_caracteres_de_filtro(tmp_path, nombre):
    """La ruta va dentro de un filtro: sus caracteres no se interpretan
    (en Windows todas llevan ``C:``)."""
    carpeta = tmp_path / nombre
    carpeta.mkdir()
    video = _video(carpeta / "v.mp4", "sine=duration=5")
    assert math.isfinite(measure_loudness(video).lufs)


@hay_ffmpeg
@pytest.mark.parametrize("audio, error", [
    (None, SinAudioError), ("anullsrc=duration=5", SilencioError),
    ("sine=duration=0.2", SilencioError)],
    ids=["mudo", "silencio", "corto"])
def test_real_sin_nada_que_medir(tmp_path, audio, error):
    """Cada caso, con su error."""
    video = _video(tmp_path / "v.mp4", audio)
    with pytest.raises(error):
        measure_loudness(video)
    with pytest.raises(error):
        normalize_loudness(video, tmp_path)


@hay_ffmpeg
@pytest.mark.parametrize("audio, canales", [
    ("sine=duration=5", 1), (GOLPE, 2), (GOLPE, 6)],
    ids=["tono", "golpe", "golpe_5_1"])
def test_real_normaliza_sin_pasar_del_pico(tmp_path, audio, canales):
    """Llega al objetivo y el pico no pasa de -1 dBTP, tampoco con un golpe
    ni con 5.1. La imagen no se toca."""
    video = _video(tmp_path / "v.mp4", audio, *H264_AAC, "-ac", str(canales))
    salida, contenedor = normalize_loudness(video, tmp_path, -20.0)
    volumen = measure_loudness(salida)
    assert volumen.lufs == pytest.approx(-20.0, abs=1.5)
    assert volumen.pico_dbtp <= -1.0
    assert contenedor is MP4
    antes, despues = get_video_info(video), get_video_info(salida)
    assert despues["video"]["nb_frames"] == antes["video"]["nb_frames"]
    assert despues["audio"]["channels"] == 2


@hay_ffmpeg
def test_real_vp9_sale_en_webm(tmp_path):
    """La imagen VP9 no se recodifica: WebM con Opus."""
    video = _video(tmp_path / "v.webm", "sine=duration=5", "-c:v",
                   "libvpx-vp9", "-c:a", "libopus")
    salida, contenedor = normalize_loudness(video, tmp_path)
    info = get_video_info(salida)
    assert contenedor is WEBM
    assert (info["video"]["codec_name"], info["audio"]["codec_name"]) == (
        "vp9", "opus")
