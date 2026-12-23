"""Tests de POST /video/loudness y /video/normalize (P2, ex7)."""

import pytest

from services.ffmpeg_runner import FFmpegError
from services.video_loudness import SilencioError, SinAudioError
from tests.helpers import generar_video, tiene_audio

MEDIR, NORMALIZAR = "/video/loudness", "/video/normalize"


def _subir(client, ruta: str, contenido: bytes, **campos):
    """POST con un archivo y los campos del formulario."""
    return client.post(ruta, data=campos,
                       files={"file": ("v.mp4", contenido, "video/mp4")})


def test_medir_normalizar_y_volver_a_medir(client, ffmpeg_de_verdad):
    """El vídeo normalizado mide lo que se ha pedido."""
    video = generar_video(64, 48, segundos=3)
    antes = _subir(client, MEDIR, video).json()
    assert set(antes) == {"integrated_lufs", "range_lu", "true_peak_dbtp"}
    assert abs(antes["integrated_lufs"] + 30) > 1
    r = _subir(client, NORMALIZAR, video, target_lufs=-30)
    assert r.status_code == 200
    assert r.headers["content-type"] == "video/mp4"
    assert tiene_audio(r.content)
    despues = _subir(client, MEDIR, r.content).json()
    assert despues["integrated_lufs"] == pytest.approx(-30, abs=0.5)
    assert r.headers["x-loudness-lufs"] == str(despues["integrated_lufs"])
    assert r.headers["x-true-peak-dbtp"] == str(despues["true_peak_dbtp"])


@pytest.mark.parametrize("ruta", [MEDIR, NORMALIZAR])
def test_sin_audio_da_400(client, ffmpeg_de_verdad, ruta):
    """Un vídeo mudo -> 400 que lo dice."""
    r = _subir(client, ruta, generar_video(64, 48, audio=False))
    assert r.status_code == 400
    assert r.json()["detail"] == "El vídeo no tiene audio."


@pytest.mark.parametrize("ruta, service", [
    (MEDIR, "measure_loudness"), (NORMALIZAR, "normalize_loudness")])
@pytest.mark.parametrize("error, codigo, texto", [
    (SinAudioError(), 400, "no tiene audio"),
    (SilencioError(), 400, "silencio"),
    (FFmpegError("falló"), 500, "ffmpeg falló al"),
])
def test_errores(client, monkeypatch, ruta, service, error, codigo, texto):
    """Culpa del vídeo -> 400; de ffmpeg -> 500."""
    def falla(*args):
        raise error

    monkeypatch.setattr("app.routers.video.check_video", lambda e: None)
    monkeypatch.setattr(f"app.routers.video.{service}", falla)
    r = _subir(client, ruta, b"video")
    assert r.status_code == codigo
    assert texto in r.json()["detail"]


@pytest.mark.parametrize("lufs", [-31.1, -8.9, "alto"])
def test_objetivo_fuera_de_rango_da_422(client, lufs):
    """Solo de -31 a -9."""
    r = _subir(client, NORMALIZAR, b"video", target_lufs=lufs)
    assert r.status_code == 422
