"""Tests de POST /video/info (S2, ex4).

- **Con ffmpeg/ffprobe de verdad** (fixture ``ffmpeg_de_verdad``): en
  local, los del Mac; dentro de ``docker compose run api pytest``, el
  worker por el volumen (trabajo ``.probe``).
- **Con el service parcheado** (``monkeypatch``): para los errores 500.

Los vídeos son sintéticos (``testsrc`` + ``sine``), nunca Big Buck Bunny.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - Subir archivos con TestClient (``files=``):
      https://www.python-httpx.org/quickstart/#sending-multipart-file-uploads
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
"""

import pytest

from services.ffmpeg_runner import FFmpegError, FFmpegTimeoutError
from services.video_info import SinPistaDeVideoError
from tests.helpers import generar_video

URL = "/video/info"


def _subir(client, contenido: bytes, nombre: str = "video.mp4"):
    """POST /video/info con un archivo."""
    return client.post(URL, files={"file": (nombre, contenido, "video/mp4")})


# --- Con ffprobe de verdad ---------------------------------------------------

def test_info_de_un_video_con_audio(client, ffmpeg_de_verdad):
    """JSON con contenedor, vídeo y audio de un MP4 sintético."""
    mp4 = generar_video(64, 48, segundos=1, audio=True)
    r = _subir(client, mp4)
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/json"
    info = r.json()
    assert set(info) == {"container", "video", "audio"}
    assert info["container"]["size_bytes"] == len(mp4)
    assert info["container"]["nb_streams"] == 2
    assert info["video"]["codec_name"] == "h264"
    assert (info["video"]["width"], info["video"]["height"]) == (64, 48)
    assert info["video"]["fps"] == 10.0
    assert info["video"]["pix_fmt"] == "yuv420p"
    assert info["video"]["nb_frames"] == 10
    assert info["audio"]["codec_name"] == "aac"


def test_info_sin_audio(client, ffmpeg_de_verdad):
    """Sin audio en el vídeo -> "audio": null."""
    r = _subir(client, generar_video(32, 24, audio=False))
    assert r.status_code == 200
    assert r.json()["audio"] is None


@pytest.mark.parametrize("contenido", [b"esto no es un video",
                                       b"\x00" * 1000],
                         ids=["texto", "ceros"])
def test_archivo_que_no_es_video_da_400(client, ffmpeg_de_verdad,
                                        contenido):
    """ffprobe no lo puede leer -> 400 (culpa del cliente)."""
    r = _subir(client, contenido, nombre="x.txt")
    assert r.status_code == 400
    assert "no es un vídeo" in r.json()["detail"]


# --- Sin ffmpeg (validación y errores) ---------------------------------------

def test_archivo_vacio_da_400(client):
    """Vacío -> 400 antes de llamar a ffprobe."""
    r = _subir(client, b"")
    assert r.status_code == 400
    assert "vacío" in r.json()["detail"]


def test_falta_el_archivo_da_422(client):
    """Sin ``file`` -> 422 de FastAPI."""
    assert client.post(URL).status_code == 422


def test_sin_pista_de_video_da_400(client, monkeypatch):
    """Un archivo sin vídeo (p. ej. un WAV) -> 400."""
    def sin_video(entrada):
        raise SinPistaDeVideoError("sin vídeo")

    monkeypatch.setattr("app.routers.video.get_video_info", sin_video)
    r = _subir(client, b"wav")
    assert r.status_code == 400
    assert "ninguna pista de vídeo" in r.json()["detail"]


@pytest.mark.parametrize("error, codigo, texto", [
    (FFmpegError("ffprobe falló"), 400, "no es un vídeo"),
    (FFmpegTimeoutError("timeout"), 500, "no responde"),
    (FileNotFoundError("ffprobe"), 500, "no está instalado"),
])
def test_errores_de_ffprobe(client, monkeypatch, error, codigo, texto):
    """ffprobe falla con el archivo -> 400; el worker no responde o no
    hay ffprobe -> 500."""
    def falla(entrada):
        raise error

    monkeypatch.setattr("app.routers.video.get_video_info", falla)
    r = _subir(client, b"video")
    assert r.status_code == codigo
    assert texto in r.json()["detail"]


def test_la_entrada_tiene_nombre_fijo(client, monkeypatch):
    """El service recibe "entrada" (nunca el nombre del cliente) con los
    bytes subidos, y la respuesta sigue el response_model (los campos que
    faltan salen como null)."""
    vistos = []

    def info_falsa(entrada):
        vistos.append((entrada.name, entrada.read_bytes()))
        return {"container": {"format_name": None, "format_long_name": None,
                              "duration_s": None, "size_bytes": 5,
                              "bit_rate": None, "nb_streams": 1},
                "video": {"codec_name": "h264", "codec_long_name": None,
                          "profile": None, "level": None, "width": 2,
                          "height": 2, "fps": None, "pix_fmt": None,
                          "bit_rate": None, "nb_frames": None},
                "audio": None}

    monkeypatch.setattr("app.routers.video.get_video_info", info_falsa)
    r = _subir(client, b"video", nombre="../../etc/passwd")
    assert r.status_code == 200
    assert vistos == [("entrada", b"video")]
    assert r.json()["video"]["fps"] is None
    assert r.json()["audio"] is None


def test_aparece_en_openapi(client):
    """El endpoint sale en /openapi.json con su response_model."""
    esquema = client.get("/openapi.json").json()
    respuesta = esquema["paths"][URL]["post"]["responses"]["200"]
    ref = respuesta["content"]["application/json"]["schema"]["$ref"]
    assert ref.endswith("/VideoInfoOut")
