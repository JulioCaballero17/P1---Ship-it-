"""Tests de services.video_loudness (P2, ex7: medir y normalizar LUFS)."""

import json
import math
import os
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

@pytest.mark.parametrize("pico, cambio, limita", [
    (-10.0, 6.0, False),    # quedaría en -4
    (0.5, -6.0, False),     # bajar siempre cabe
    (-7.5, 6.0, False),     # justo en el techo
    (-7.4, 6.0, True),
    (0.0, 0.0, True),
])
def test_solo_limita_si_el_pico_no_cabe(pico, cambio, limita):
    """Fader si el pico queda bajo el techo; si no, también limitador.
    Siempre mezclando antes a estéreo."""
    filtro = filtro_para(Volumen(-20.0, 5.0, pico), cambio)
    assert filtro.startswith(
        f"aformat=channel_layouts=stereo,volume={cambio:.2f}dB")
    assert ("alimiter=limit=0.8414" in filtro) is limita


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
@pytest.mark.parametrize("nombre", [
    "con espacio", "a,b;c", "it's [1]",
    pytest.param("dos:puntos", marks=pytest.mark.skipif(
        os.name == "nt", reason="Windows no admite ':' en una carpeta"))])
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
    r = normalize_loudness(video, tmp_path, -20.0)
    assert r.volumen == measure_loudness(r.ruta)
    assert r.volumen.lufs == pytest.approx(-20.0, abs=0.5)
    assert r.volumen.pico_dbtp <= -1.0
    assert r.contenedor is MP4
    antes, despues = get_video_info(video), get_video_info(r.ruta)
    assert despues["video"]["nb_frames"] == antes["video"]["nb_frames"]
    assert despues["audio"]["channels"] == 2


# Los tres casos que encontró la revisión de CodeRabbit en el PR.

@hay_ffmpeg
def test_real_audio_flojo_con_un_golpe_llega_al_objetivo(tmp_path):
    """loudnorm en una pasada se quedaba en -29,7 LUFS."""
    video = _video(tmp_path / "v.mp4",
                   "aevalsrc='if(lt(t,0.02),0.9,0.01)*sin(2*PI*440*t)':d=5")
    r = normalize_loudness(video, tmp_path, -14.0)
    assert r.volumen.lufs == pytest.approx(-14.0, abs=0.5)
    assert r.volumen.pico_dbtp <= -1.0


@hay_ffmpeg
def test_real_si_no_puede_llegar_da_el_mejor_intento(tmp_path):
    """Un golpe de 10 ms y casi silencio: no llega, y se sabe."""
    video = _video(tmp_path / "v.mp4", "aevalsrc='if(between(t,2,2.01),0.9,"
                   "0.003)*sin(2*PI*440*t)':d=5")
    r = normalize_loudness(video, tmp_path, -14.0)
    assert r.volumen == measure_loudness(r.ruta)
    assert -20 < r.volumen.lufs < -14.5
    assert r.volumen.pico_dbtp <= -1.0


def test_si_el_codec_sube_el_pico_se_repite_con_mas_margen(monkeypatch):
    """Con Big Buck Bunny entero, AAC dejaba el pico en -0,7 dBTP."""
    medidas = iter([Volumen(-20.0, 5.0, -3.0), Volumen(-14.0, 5.0, -0.7),
                    Volumen(-14.2, 5.0, -1.1)])
    comandos = []
    monkeypatch.setattr(video_loudness, "measure_loudness",
                        lambda *a, **k: next(medidas))
    monkeypatch.setattr(video_loudness, "get_video_info",
                        lambda e: {"video": {"codec_name": "h264"}})
    monkeypatch.setattr(video_loudness, "run_ffmpeg",
                        lambda args, **k: comandos.append(" ".join(args)))
    assert normalize_loudness("v", "s").volumen.pico_dbtp == -1.1
    assert "limit=0.8414" in comandos[0]        # techo en -1,5
    assert "limit=0.8035" in comandos[1]        # y 0,4 dB más abajo


@hay_ffmpeg
def test_real_mide_el_primer_audio_y_no_el_predeterminado(tmp_path):
    """El segundo audio, 20 dB más flojo, es el predeterminado."""
    seno = "aevalsrc=0.1*sin(2*PI*1000*t)|0.1*sin(2*PI*1000*t):d=5"
    video = _video(tmp_path / "v.mkv", seno, "-f", "lavfi", "-i",
                   f"{seno},volume=-20dB", "-map", "0:v", "-map", "1:a",
                   "-map", "2:a", "-disposition:a:0", "0",
                   "-disposition:a:1", "default", "-c:v", "libx264",
                   "-c:a", "pcm_s16le")
    assert measure_loudness(video).lufs == pytest.approx(-20.0, abs=0.3)


@hay_ffmpeg
def test_real_cuenta_un_pico_en_el_ultimo_momento(tmp_path):
    """0,9 en los últimos 40 ms de 4,99 s: el pico es -0,9 dBTP."""
    video = _video(tmp_path / "v.mkv", "aevalsrc='if(gt(t,4.95),0.9,0.1)"
                   "*sin(2*PI*1000*t)':d=4.99", "-c:v", "libx264",
                   "-c:a", "pcm_s16le")
    assert measure_loudness(video).pico_dbtp == pytest.approx(-0.9, abs=0.2)


@hay_ffmpeg
def test_real_vp9_sale_en_webm(tmp_path):
    """La imagen VP9 no se recodifica: WebM con Opus."""
    video = _video(tmp_path / "v.webm", "sine=duration=5", "-c:v",
                   "libvpx-vp9", "-c:a", "libopus")
    r = normalize_loudness(video, tmp_path)
    info = get_video_info(r.ruta)
    assert r.contenedor is WEBM
    assert (info["video"]["codec_name"], info["audio"]["codec_name"]) == (
        "vp9", "opus")
