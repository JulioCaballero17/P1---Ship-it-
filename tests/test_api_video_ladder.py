"""Tests de POST /video/ladder (P2, ex4)."""

import io
import zipfile

import pytest

from services.ffmpeg_runner import FFmpegError, FFmpegTimeoutError
from tests.helpers import generar_video, tamano_del_video, tiene_audio

URL = "/video/ladder"


def _subir(client, contenido: bytes):
    """POST /video/ladder con un archivo."""
    return client.post(URL, files={"file": ("v.mp4", contenido,
                                            "video/mp4")})


def test_devuelve_un_zip_sin_ampliar(client, ffmpeg_de_verdad):
    """Un original de 640x360 da solo 360p, con audio."""
    r = _subir(client, generar_video(640, 360))
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/zip"
    with zipfile.ZipFile(io.BytesIO(r.content)) as archivo:
        assert archivo.namelist() == ["360p.mp4", "ladder.json"]
        video = archivo.read("360p.mp4")
    assert tamano_del_video(video) == (640, 360)
    assert tiene_audio(video)


def test_archivo_que_no_es_video_da_400(client, ffmpeg_de_verdad):
    """Texto -> 400."""
    assert _subir(client, b"esto no es un video").status_code == 400


def test_archivo_vacio_da_400(client):
    """Vacío -> 400 antes de llamar a ffmpeg."""
    assert _subir(client, b"").status_code == 400


@pytest.mark.parametrize("error, texto", [
    (FFmpegError("falló"), "ffmpeg falló al crear la ladder"),
    (FFmpegTimeoutError("timeout"), "no responde"),
    (FileNotFoundError("ffmpeg"), "no está instalado"),
])
def test_errores_dan_500(client, monkeypatch, error, texto):
    """Fallo de ffmpeg, worker parado o sin ffmpeg -> 500."""
    def falla(*args):
        raise error

    monkeypatch.setattr("app.routers.video.check_video", lambda e: None)
    monkeypatch.setattr("app.routers.video.make_ladder_zip", falla)
    r = _subir(client, b"video")
    assert r.status_code == 500
    assert texto in r.json()["detail"]
