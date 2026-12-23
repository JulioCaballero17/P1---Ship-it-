"""Tests de POST /video/chroma (S2, ex3).

Como ``test_api_video.py``:

- **Con ffmpeg de verdad** (fixture ``ffmpeg_de_verdad``): en local, el
  ffmpeg instalado; dentro de ``docker compose run api pytest``, el worker
  por el volumen. El croma de la salida se comprueba midiendo los bytes
  por píxel de un fotograma en crudo (``bytes_por_pixel``), que también
  pasa por ``run_ffmpeg``.
- **Con el service parcheado** (``monkeypatch``): para los errores 500.

Los vídeos son sintéticos (``testsrc`` + ``sine``), nunca Big Buck Bunny.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - Subir archivos con TestClient (``files=``, ``data=``):
      https://www.python-httpx.org/quickstart/#sending-multipart-file-uploads
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
"""

import pytest

from services.ffmpeg_runner import FFmpegError, FFmpegTimeoutError
from tests.helpers import (bytes_por_pixel, generar_video, tamano_del_video,
                           tiene_audio)

URL = "/video/chroma"


def _subir(client, contenido: bytes, mode, nombre: str = "video.mp4"):
    """POST /video/chroma con un archivo y el modo en el formulario."""
    return client.post(URL, files={"file": (nombre, contenido, "video/mp4")},
                       data={"mode": mode})


@pytest.fixture
def mp4_con_audio(ffmpeg_de_verdad) -> bytes:
    """MP4 sintético de 64x48, 1 s, con audio (yuv420p)."""
    return generar_video(64, 48, audio=True)


# --- Con ffmpeg de verdad ----------------------------------------------------

@pytest.mark.parametrize("modo, bpp", [("4:4:4", 3.0), ("4:2:2", 2.0),
                                       ("4:2:0", 1.5)])
def test_chroma_devuelve_mp4_con_el_croma_pedido(client, mp4_con_audio,
                                                 modo, bpp):
    """MP4 del mismo tamaño, con audio, y con 3 / 2 / 1,5 bytes por
    píxel sin comprimir (= yuv444p / yuv422p / yuv420p)."""
    r = _subir(client, mp4_con_audio, modo)
    assert r.status_code == 200
    assert r.headers["content-type"] == "video/mp4"
    assert r.content[4:8] == b"ftyp"
    assert tamano_del_video(r.content) == (64, 48)
    assert tiene_audio(r.content)
    assert bytes_por_pixel(r.content) == bpp


def test_chroma_video_sin_audio(client, ffmpeg_de_verdad):
    """Sin audio en la entrada -> 200 y sin audio en la salida."""
    mudo = generar_video(64, 48, audio=False)
    r = _subir(client, mudo, "4:2:2")
    assert r.status_code == 200
    assert not tiene_audio(r.content)
    assert bytes_por_pixel(r.content) == 2.0


@pytest.mark.parametrize("contenido", [b"esto no es un video",
                                       b"\x00" * 1000],
                         ids=["texto", "ceros"])
def test_archivo_que_no_es_video_da_400(client, ffmpeg_de_verdad,
                                        contenido):
    """Texto o basura -> 400 (culpa del cliente), no 500."""
    r = _subir(client, contenido, "4:2:0", nombre="x.txt")
    assert r.status_code == 400
    assert "no es un vídeo" in r.json()["detail"]


# --- Sin ffmpeg (validación y errores) ---------------------------------------

def test_archivo_vacio_da_400(client):
    """Vacío -> 400 antes de llamar a ffmpeg."""
    r = _subir(client, b"", "4:2:0")
    assert r.status_code == 400
    assert "vacío" in r.json()["detail"]


@pytest.mark.parametrize("modo", ["4:1:1", "420", "yuv420p", ""])
def test_modo_invalido_da_422(client, modo):
    """Un modo que no es del enum ChromaMode -> 422 de FastAPI."""
    r = _subir(client, b"da igual", modo)
    assert r.status_code == 422


def test_falta_el_modo_da_422(client):
    """Falta el campo ``mode`` -> 422."""
    r = client.post(URL, files={"file": ("v.mp4", b"x", "video/mp4")})
    assert r.status_code == 422


def test_el_modo_llega_al_service_como_texto(client, monkeypatch):
    """El router pasa ``mode.value`` ("4:4:4"...) al service."""
    pedidos = []
    monkeypatch.setattr("app.routers.video.check_video", lambda e: None)

    def chroma_falso(entrada, salida, mode):
        pedidos.append(mode)
        salida.write_bytes(b"mp4")

    monkeypatch.setattr("app.routers.video.change_video_chroma",
                        chroma_falso)
    for modo in ["4:4:4", "4:2:2", "4:2:0"]:
        r = _subir(client, b"video", modo)
        assert r.status_code == 200
        assert r.content == b"mp4"
    assert pedidos == ["4:4:4", "4:2:2", "4:2:0"]


@pytest.mark.parametrize("error, texto", [
    (FFmpegError("falló"), "ffmpeg falló al cambiar el submuestreo"),
    (FFmpegTimeoutError("timeout"), "no responde"),
    (FileNotFoundError("ffmpeg"), "no está instalado"),
])
def test_errores_al_cambiar_el_croma_dan_500(client, monkeypatch, error,
                                             texto):
    """Si falla la recodificación, el worker no responde o no hay ffmpeg
    -> 500."""
    def chroma_que_falla(*args, **kwargs):
        raise error

    monkeypatch.setattr("app.routers.video.check_video", lambda e: None)
    monkeypatch.setattr("app.routers.video.change_video_chroma",
                        chroma_que_falla)
    r = _subir(client, b"video", "4:4:4")
    assert r.status_code == 500
    assert texto in r.json()["detail"]


@pytest.mark.parametrize("error, codigo", [
    (FFmpegError("no es un vídeo"), 400),
    (FFmpegTimeoutError("timeout"), 500),
    (FileNotFoundError("ffmpeg"), 500),
])
def test_errores_al_comprobar_el_video(client, monkeypatch, error, codigo):
    """En la comprobación, un fallo de ffmpeg es culpa del archivo (400);
    si el worker no responde o falta ffmpeg, es nuestra (500)."""
    def check_que_falla(entrada):
        raise error

    monkeypatch.setattr("app.routers.video.check_video", check_que_falla)
    r = _subir(client, b"video", "4:2:0")
    assert r.status_code == codigo
