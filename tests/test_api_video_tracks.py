"""Tests de POST /video/tracks (S2, ex6).

- **Con ffmpeg/ffprobe de verdad** (fixture ``ffmpeg_de_verdad``): en
  local, los del Mac; dentro de ``docker compose run api pytest``, el
  worker por el volumen (trabajo ``.probe``).
- **Con el service parcheado** (``monkeypatch``): para los errores.

Los vídeos son sintéticos (``testsrc`` + ``sine``), nunca Big Buck Bunny.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - Subir archivos con TestClient (``files=``):
      https://www.python-httpx.org/quickstart/#sending-multipart-file-uploads
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
"""

import pytest

from services.ffmpeg_runner import FFmpegError, FFmpegTimeoutError
from services.video_tracks import SinPistasError
from tests.helpers import generar_video, generar_video_con_audios

URL = "/video/tracks"


def _subir(client, contenido: bytes, nombre: str = "video.mp4"):
    """POST /video/tracks con un archivo."""
    return client.post(URL, files={"file": (nombre, contenido, "video/mp4")})


# --- Con ffprobe de verdad ---------------------------------------------------

def test_video_con_dos_audios(client, ffmpeg_de_verdad):
    """1 vídeo + 2 audios -> 3 pistas, con tipo y códec de cada una."""
    r = _subir(client, generar_video_con_audios(audios=2))
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/json"
    datos = r.json()
    assert set(datos) == {"total", "by_type", "tracks"}
    assert datos["total"] == 3
    assert datos["by_type"] == {"video": 1, "audio": 2}
    assert [(p["index"], p["type"], p["codec"])
            for p in datos["tracks"]] == [(0, "video", "h264"),
                                          (1, "audio", "aac"),
                                          (2, "audio", "ac3")]
    assert datos["tracks"][0]["width"] == 32
    assert datos["tracks"][1]["language"] == "spa"


def test_video_sin_audio(client, ffmpeg_de_verdad):
    """Solo vídeo -> 1 pista, sin canales."""
    r = _subir(client, generar_video(32, 24, audio=False))
    assert r.status_code == 200
    datos = r.json()
    assert (datos["total"], datos["by_type"]) == (1, {"video": 1})
    assert datos["tracks"][0]["channels"] is None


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


@pytest.mark.parametrize("error, codigo, texto", [
    (SinPistasError("sin pistas"), 400, "ninguna pista"),
    (FFmpegError("ffprobe falló"), 400, "no es un vídeo"),
    (FFmpegTimeoutError("timeout"), 500, "no responde"),
    (FileNotFoundError("ffprobe"), 500, "no está instalado"),
])
def test_errores(client, monkeypatch, error, codigo, texto):
    """Sin pistas o ffprobe falla con el archivo -> 400; el worker no
    responde o no hay ffprobe -> 500."""
    def falla(entrada):
        raise error

    monkeypatch.setattr("app.routers.video.count_tracks", falla)
    r = _subir(client, b"video")
    assert r.status_code == codigo
    assert texto in r.json()["detail"]


def test_la_entrada_tiene_nombre_fijo(client, monkeypatch):
    """El service recibe "entrada" (nunca el nombre del cliente) con los
    bytes subidos, y la respuesta sigue el response_model."""
    vistos = []

    def pistas_falsas(entrada):
        vistos.append((entrada.name, entrada.read_bytes()))
        return {"total": 1, "by_type": {"audio": 1},
                "tracks": [{"index": 0, "type": "audio", "codec": "mp3",
                            "codec_long_name": None, "language": None,
                            "title": None, "channels": 2, "width": None,
                            "height": None}]}

    monkeypatch.setattr("app.routers.video.count_tracks", pistas_falsas)
    r = _subir(client, b"video", nombre="../../etc/passwd")
    assert r.status_code == 200
    assert vistos == [("entrada", b"video")]
    assert r.json()["tracks"][0]["codec"] == "mp3"


def test_aparece_en_openapi(client):
    """El endpoint sale en /openapi.json con su response_model."""
    esquema = client.get("/openapi.json").json()
    respuesta = esquema["paths"][URL]["post"]["responses"]["200"]
    ref = respuesta["content"]["application/json"]["schema"]["$ref"]
    assert ref.endswith("/VideoTracksOut")
