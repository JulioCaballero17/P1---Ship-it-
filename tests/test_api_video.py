"""Tests de POST /video/resize (S2, ex2).

Como en ``test_api_image.py``:

- **Con ffmpeg de verdad** (fixture ``ffmpeg_de_verdad``): en local usan el
  ffmpeg instalado; dentro de ``docker compose run api pytest`` el vídeo
  sintético, el resize y las comprobaciones los hace el contenedor de
  FFmpeg por el volumen compartido. Si no hay ninguno, skip.
- **Con el service parcheado** (``monkeypatch``): para provocar los
  errores de ffmpeg (500) sin depender de él.

Los vídeos son sintéticos (``testsrc`` + ``sine``), nunca Big Buck Bunny.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - Subir archivos con TestClient (``files=``, ``data=``):
      https://www.python-httpx.org/quickstart/#sending-multipart-file-uploads
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
    - Firma de un MP4 (caja ``ftyp`` al principio): ISO/IEC 14496-12,
      https://en.wikipedia.org/wiki/ISO_base_media_file_format
"""

import pytest

from services.ffmpeg_runner import FFmpegError, FFmpegTimeoutError
from tests.helpers import generar_video, tamano_del_video, tiene_audio

URL = "/video/resize"


def _subir(client, contenido: bytes, width, height,
           nombre: str = "video.mp4"):
    """POST /video/resize con un archivo y el ancho/alto en el formulario."""
    return client.post(URL, files={"file": (nombre, contenido, "video/mp4")},
                       data={"width": width, "height": height})


@pytest.fixture
def mp4_con_audio(ffmpeg_de_verdad) -> bytes:
    """MP4 sintético de 64x48, 1 s, con audio (generado con ffmpeg)."""
    return generar_video(64, 48, audio=True)


# --- Con ffmpeg de verdad ----------------------------------------------------

@pytest.mark.parametrize("ancho, alto", [(32, 24), (128, 96), (160, 90)])
def test_resize_devuelve_mp4_del_tamano_pedido(client, mp4_con_audio,
                                               ancho, alto):
    """Reducir, ampliar y cambiar la proporción: MP4 de WxH con audio."""
    r = _subir(client, mp4_con_audio, ancho, alto)
    assert r.status_code == 200
    assert r.headers["content-type"] == "video/mp4"
    # Un MP4 empieza con una caja "ftyp" (bytes 4..8).
    assert r.content[4:8] == b"ftyp"
    assert tamano_del_video(r.content) == (ancho, alto)
    assert tiene_audio(r.content)


def test_resize_video_sin_audio(client, ffmpeg_de_verdad):
    """Sin audio en la entrada -> 200 y sin audio en la salida."""
    mudo = generar_video(64, 48, audio=False)
    r = _subir(client, mudo, 32, 24)
    assert r.status_code == 200
    assert tamano_del_video(r.content) == (32, 24)
    assert not tiene_audio(r.content)


@pytest.mark.parametrize("contenido", [b"esto no es un video",
                                       b"\x00" * 1000],
                         ids=["texto", "ceros"])
def test_archivo_que_no_es_video_da_400(client, ffmpeg_de_verdad,
                                        contenido):
    """Texto o basura: ffmpeg no lo puede leer -> 400 (culpa del
    cliente), no 500."""
    r = _subir(client, contenido, 640, 360, nombre="x.txt")
    assert r.status_code == 400
    assert "no es un vídeo" in r.json()["detail"]


# --- Sin ffmpeg (validación y errores) ---------------------------------------

def test_archivo_vacio_da_400(client):
    """Vacío -> 400 antes de llamar a ffmpeg."""
    r = _subir(client, b"", 640, 360)
    assert r.status_code == 400
    assert "vacío" in r.json()["detail"]


@pytest.mark.parametrize("width, height", [
    (641, 360),       # ancho impar
    (640, 361),       # alto impar
    (14, 360),        # ancho < 16
    (640, 14),        # alto < 16
    (1922, 360),      # ancho > 1920
    (640, 1082),      # alto > 1080
    ("ancho", 360),   # no es un número
])
def test_tamano_invalido_da_422(client, width, height):
    """Fuera de rango, impar o no numérico -> 422 de FastAPI (Form con
    ``ge``, ``le`` y ``multiple_of=2``), sin llegar a ffmpeg."""
    r = _subir(client, b"da igual", width, height)
    assert r.status_code == 422


def test_falta_el_alto_da_422(client):
    """Falta un campo obligatorio -> 422."""
    r = client.post(URL, files={"file": ("v.mp4", b"x", "video/mp4")},
                    data={"width": 640})
    assert r.status_code == 422


def test_limites_del_rango_se_aceptan(client, monkeypatch):
    """16x16 y 1920x1080 son válidos (llegan al service)."""
    pedidos = []
    monkeypatch.setattr("app.routers.video.check_video", lambda e: None)

    def resize_falso(entrada, salida, width, height):
        pedidos.append((width, height))
        salida.write_bytes(b"mp4")

    monkeypatch.setattr("app.routers.video.resize_video", resize_falso)
    for w, h in [(16, 16), (1920, 1080)]:
        assert _subir(client, b"video", w, h).status_code == 200
    assert pedidos == [(16, 16), (1920, 1080)]


@pytest.mark.parametrize("error, texto", [
    (FFmpegError("falló"), "ffmpeg falló"),
    (FFmpegTimeoutError("timeout"), "no responde"),
    (FileNotFoundError("ffmpeg"), "no está instalado"),
])
def test_errores_al_redimensionar_dan_500(client, monkeypatch, error, texto):
    """Si el resize falla, el worker no responde o no hay ffmpeg -> 500."""
    def resize_que_falla(*args, **kwargs):
        raise error

    monkeypatch.setattr("app.routers.video.check_video", lambda e: None)
    monkeypatch.setattr("app.routers.video.resize_video", resize_que_falla)
    r = _subir(client, b"video", 640, 360)
    assert r.status_code == 500
    assert texto in r.json()["detail"]


@pytest.mark.parametrize("error, codigo", [
    (FFmpegError("no es un vídeo"), 400),
    (FFmpegTimeoutError("timeout"), 500),
    (FileNotFoundError("ffmpeg"), 500),
])
def test_errores_al_comprobar_el_video(client, monkeypatch, error, codigo):
    """En la comprobación, un fallo de ffmpeg es culpa del archivo (400),
    pero si el worker no responde o falta ffmpeg es nuestra (500)."""
    def check_que_falla(entrada):
        raise error

    monkeypatch.setattr("app.routers.video.check_video", check_que_falla)
    r = _subir(client, b"video", 640, 360)
    assert r.status_code == codigo
