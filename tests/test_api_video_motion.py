"""Tests de POST /video/motion-vectors (S2, ex7).

Como ``test_api_video_chroma.py``:

- **Con ffmpeg de verdad** (fixture ``ffmpeg_de_verdad``): en local, el
  ffmpeg instalado; dentro de ``docker compose run api pytest``, el worker
  por el volumen. Vídeo sintético con movimiento
  (``generar_video_con_movimiento``), nunca Big Buck Bunny.
- **Con el service parcheado** (``monkeypatch``): para los errores 500.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - Subir archivos con TestClient (``files=``):
      https://www.python-httpx.org/quickstart/#sending-multipart-file-uploads
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
"""

import numpy as np
import pytest

from services.ffmpeg_runner import FFmpegError, FFmpegTimeoutError
from tests.helpers import (fotograma_gris, generar_video,
                           generar_video_con_movimiento, tamano_del_video,
                           tiene_audio)

URL = "/video/motion-vectors"


def _subir(client, contenido: bytes, nombre: str = "video.mp4"):
    """POST /video/motion-vectors con un archivo."""
    return client.post(URL, files={"file": (nombre, contenido, "video/mp4")})


# --- Con ffmpeg de verdad ----------------------------------------------------

def test_devuelve_mp4_con_los_vectores_dibujados(client, ffmpeg_de_verdad):
    """Vídeo con movimiento -> 200, MP4 del mismo tamaño, sin audio, y
    en un fotograma P se ha dibujado algo encima (rejilla y flechas)."""
    original = generar_video_con_movimiento()
    r = _subir(client, original)
    assert r.status_code == 200
    assert r.headers["content-type"] == "video/mp4"
    assert r.content[4:8] == b"ftyp"
    assert tamano_del_video(r.content) == (160, 96)
    assert not tiene_audio(r.content)
    dif = np.abs(fotograma_gris(r.content, 12).astype(int)
                 - fotograma_gris(original, 12).astype(int))
    assert (dif > 20).sum() > 500


def test_entrada_con_audio_sale_sin_audio(client, ffmpeg_de_verdad):
    """La salida es solo la visualización: el audio no se copia."""
    r = _subir(client, generar_video(64, 48, audio=True))
    assert r.status_code == 200
    assert tamano_del_video(r.content) == (64, 48)
    assert not tiene_audio(r.content)


@pytest.mark.parametrize("contenido", [b"esto no es un video",
                                       b"\x00" * 1000],
                         ids=["texto", "ceros"])
def test_archivo_que_no_es_video_da_400(client, ffmpeg_de_verdad,
                                        contenido):
    """Texto o basura -> 400 (culpa del cliente), no 500."""
    r = _subir(client, contenido, nombre="x.txt")
    assert r.status_code == 400
    assert "no es un vídeo" in r.json()["detail"]


# --- Sin ffmpeg (validación y errores) ---------------------------------------

def test_archivo_vacio_da_400(client):
    """Vacío -> 400 antes de llamar a ffmpeg."""
    r = _subir(client, b"")
    assert r.status_code == 400
    assert "vacío" in r.json()["detail"]


def test_falta_el_archivo_da_422(client):
    """Sin ``file`` -> 422."""
    assert client.post(URL).status_code == 422


@pytest.mark.parametrize("error, texto", [
    (FFmpegError("falló"), "ffmpeg falló al dibujar los vectores"),
    (FFmpegTimeoutError("timeout"), "no responde"),
    (FileNotFoundError("ffmpeg"), "no está instalado"),
])
def test_errores_al_dibujar_dan_500(client, monkeypatch, error, texto):
    """Si falla ffmpeg, el worker no responde o no hay ffmpeg -> 500."""
    def dibujar_que_falla(*args, **kwargs):
        raise error

    monkeypatch.setattr("app.routers.video.check_video", lambda e: None)
    monkeypatch.setattr("app.routers.video.draw_motion_vectors",
                        dibujar_que_falla)
    r = _subir(client, b"video")
    assert r.status_code == 500
    assert texto in r.json()["detail"]
