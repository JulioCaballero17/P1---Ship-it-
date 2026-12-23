"""Tests de POST /video/convert (P2, ex2).

Como ``test_api_video_chroma.py``: con ffmpeg de verdad (local o el worker
de Docker) y con el service parcheado para la validación y los errores.
"""

import pytest

from app.schemas import VideoCodec
from services.ffmpeg_runner import FFmpegError, FFmpegTimeoutError
from services.video_convert import CODECS
from tests.helpers import generar_video, tamano_del_video, tiene_audio

URL = "/video/convert"
WEBM = b"\x1a\x45\xdf\xa3"      # cabecera EBML de WebM/MKV


def _subir(client, contenido: bytes, **campos):
    """POST /video/convert con un archivo y los campos del formulario."""
    return client.post(URL, data=campos,
                       files={"file": ("v.mp4", contenido, "video/mp4")})


@pytest.fixture
def convertidos(monkeypatch) -> list:
    """Parchea ffmpeg y guarda los argumentos con los que se convierte."""
    pedidos = []

    def convertir(entrada, salida, codec, bitrate):
        pedidos.append((salida.name, codec, bitrate))
        salida.write_bytes(b"video")

    monkeypatch.setattr("app.routers.video.check_video", lambda e: None)
    monkeypatch.setattr("app.routers.video.convert_video", convertir)
    return pedidos


# --- Con ffmpeg de verdad ----------------------------------------------------

@pytest.mark.parametrize("codec", list(CODECS))
def test_convierte_a_cada_codec(client, ffmpeg_de_verdad, codec):
    """200, el contenedor que toca, el mismo tamaño y con audio."""
    r = _subir(client, generar_video(128, 96), codec=codec, bitrate=200)
    assert r.status_code == 200
    assert r.headers["content-type"] == CODECS[codec].media_type
    if codec == "h265":
        assert r.content[4:8] == b"ftyp"
    else:
        assert r.content[:4] == WEBM
    assert tamano_del_video(r.content) == (128, 96)
    assert tiene_audio(r.content)


def test_archivo_que_no_es_video_da_400(client, ffmpeg_de_verdad):
    """Texto -> 400 (culpa del cliente), no 500."""
    r = _subir(client, b"esto no es un video", codec="vp9")
    assert r.status_code == 400
    assert "no es un vídeo" in r.json()["detail"]


# --- Sin ffmpeg (validación y errores) ---------------------------------------

def test_el_enum_y_el_service_tienen_los_mismos_codecs():
    """Un códec nuevo hay que añadirlo en los dos sitios."""
    assert [c.value for c in VideoCodec] == list(CODECS)


def test_extension_codec_y_bitrate_llegan_al_service(client, convertidos):
    """El router pasa el contenedor de cada códec y el bitrate (500 si no
    se dice)."""
    assert _subir(client, b"v", codec="h265", bitrate=900).content == b"video"
    assert _subir(client, b"v", codec="av1").status_code == 200
    assert convertidos == [("salida.mp4", "h265", 900),
                           ("salida.webm", "av1", 500)]


def test_archivo_vacio_da_400(client):
    """Vacío -> 400 antes de llamar a ffmpeg."""
    r = _subir(client, b"", codec="vp8")
    assert r.status_code == 400
    assert "vacío" in r.json()["detail"]


@pytest.mark.parametrize("campos", [
    {}, {"codec": "h264"}, {"codec": "vp9", "bitrate": 49},
    {"codec": "vp9", "bitrate": 8001}, {"codec": "vp9", "bitrate": "alto"},
], ids=["sin_codec", "codec_raro", "poco", "mucho", "texto"])
def test_parametros_invalidos_dan_422(client, convertidos, campos):
    """Códec o bitrate fuera de lo permitido -> 422 y no se convierte."""
    assert _subir(client, b"video", **campos).status_code == 422
    assert convertidos == []


@pytest.mark.parametrize("error, texto", [
    (FFmpegError("falló"), "ffmpeg falló al convertir el vídeo a VP9"),
    (FFmpegTimeoutError("timeout"), "no responde"),
    (FileNotFoundError("ffmpeg"), "no está instalado"),
])
def test_errores_al_convertir_dan_500(client, convertidos, monkeypatch,
                                      error, texto):
    """Fallo de ffmpeg, worker parado o sin ffmpeg -> 500."""
    def falla(*args):
        raise error

    monkeypatch.setattr("app.routers.video.convert_video", falla)
    r = _subir(client, b"video", codec="vp9")
    assert r.status_code == 500
    assert texto in r.json()["detail"]
