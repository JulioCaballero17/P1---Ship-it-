"""Tests de POST /video/resize (S2).

- **Con ffmpeg de verdad** (fixture ``ffmpeg_de_verdad``): en local, el
  ffmpeg instalado; dentro de ``docker compose run api pytest``, el
  contenedor de FFmpeg por el volumen compartido.
- **Con el servicio parcheado** (``monkeypatch``): para provocar los
  errores de ffmpeg sin depender de él.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
"""

import pytest

from services.ffmpeg_runner import FFmpegError, FFmpegTimeoutError
from tests.helpers import primer_fotograma, tiene_audio, video_sintetico

URL = "/video/resize"


def _subir(client, video: bytes, width, height):
    """POST /video/resize con el vídeo y el tamaño de salida."""
    return client.post(URL,
                       files={"file": ("video.mp4", video, "video/mp4")},
                       data={"width": width, "height": height})


@pytest.fixture
def video_mp4(ffmpeg_de_verdad) -> bytes:
    """MP4 sintético de 64x48 y 1 s con audio (hace skip sin ffmpeg)."""
    return video_sintetico(64, 48)


# --- Con ffmpeg de verdad --------------------------------------------------

@pytest.mark.parametrize("ancho, alto", [(32, 24), (160, 120)])
def test_resize_devuelve_mp4_del_tamano_pedido(client, video_mp4,
                                               ancho, alto):
    """200, ``video/mp4``, la resolución pedida y el audio intacto."""
    r = _subir(client, video_mp4, ancho, alto)
    assert r.status_code == 200
    assert r.headers["content-type"] == "video/mp4"
    assert r.content[4:8] == b"ftyp"
    assert primer_fotograma(r.content).size == (ancho, alto)
    assert tiene_audio(r.content)


@pytest.mark.parametrize("contenido", [b"hola, no soy un video",
                                       b"\x89PNG\r\n\x1a\n" + b"\x00" * 64])
def test_resize_archivo_que_no_es_video_da_400(client, ffmpeg_de_verdad,
                                               contenido):
    """Si ffmpeg no lo puede leer como vídeo, es culpa del cliente."""
    r = _subir(client, contenido, 64, 48)
    assert r.status_code == 400
    assert "vídeo" in r.json()["detail"]


# --- Sin ffmpeg ------------------------------------------------------------

def test_resize_archivo_vacio_da_400(client):
    """Archivo vacío -> 400 antes de llamar a ffmpeg."""
    r = _subir(client, b"", 64, 48)
    assert r.status_code == 400
    assert r.json()["detail"] == "El archivo está vacío."


@pytest.mark.parametrize("width, height", [
    (15, 48),      # impar (H.264 4:2:0 necesita pares)
    (64, 47),
    (8, 48),       # por debajo del mínimo
    (64, 4098),    # por encima del máximo
    ("ancho", 48),
])
def test_resize_tamano_invalido_da_422(client, width, height):
    """Lo valida FastAPI con ``Form(ge, le, multiple_of)``."""
    r = _subir(client, b"cualquier cosa", width, height)
    assert r.status_code == 422


def test_resize_sin_archivo_da_422(client):
    """Falta el archivo -> 422."""
    r = client.post(URL, data={"width": 64, "height": 48})
    assert r.status_code == 422


def test_resize_sin_tamano_da_422(client):
    """Falta width/height -> 422."""
    r = client.post(URL, files={"file": ("v.mp4", b"x", "video/mp4")})
    assert r.status_code == 422


def _no_hace_nada(*args, **kwargs) -> None:
    """Sustituto de comprobar_video: da el archivo por bueno."""


@pytest.mark.parametrize("error, mensaje", [
    (FFmpegError("boom"), "falló al redimensionar"),
    (FFmpegTimeoutError("lento"), "timeout"),
    (FileNotFoundError("ffmpeg"), "no está instalado"),
])
def test_resize_errores_de_ffmpeg_dan_500(client, monkeypatch, error,
                                          mensaje):
    """Si falla el redimensionado (no la comprobación) -> 500."""
    def falla(*args, **kwargs):
        raise error

    monkeypatch.setattr("app.routers.video.comprobar_video", _no_hace_nada)
    monkeypatch.setattr("app.routers.video.resize_video", falla)
    r = _subir(client, b"video", 64, 48)
    assert r.status_code == 500
    assert mensaje in r.json()["detail"]


@pytest.mark.parametrize("error, mensaje", [
    (FFmpegTimeoutError("lento"), "timeout"),
    (FileNotFoundError("ffmpeg"), "no está instalado"),
])
def test_comprobar_sin_worker_o_sin_ffmpeg_da_500(
        client, monkeypatch, error, mensaje):
    """En la comprobación, timeout o ffmpeg ausente NO son culpa del
    cliente: 500, no 400."""
    def falla(*args, **kwargs):
        raise error

    monkeypatch.setattr("app.routers.video.comprobar_video", falla)
    r = _subir(client, b"video", 64, 48)
    assert r.status_code == 500
    assert mensaje in r.json()["detail"]
