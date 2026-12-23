"""Tests de POST /video/bbb-container (S2, ex5).

- **Con ffmpeg/ffprobe de verdad** (fixture ``ffmpeg_de_verdad``): en
  local, los del Mac; dentro de ``docker compose run api pytest``, el
  worker por el volumen.
- **Con el service parcheado** (``monkeypatch``): errores 400/500.

Los vídeos son sintéticos (``testsrc`` + ``sine``), nunca Big Buck Bunny.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
"""

import pytest

from services.ffmpeg_runner import (FFmpegError, FFmpegTimeoutError,
                                    ffmpeg_work_dir)
from services.video_container import (InicioFueraDelVideoError,
                                      SinPistaDeAudioError,
                                      VideoIlegibleError)
from services.video_info import SinPistaDeVideoError, probe
from tests.helpers import generar_video

URL = "/video/bbb-container"
SERVICE = "app.routers.video.make_bbb_container"


def _subir(client, contenido: bytes, nombre: str = "video.mp4", **campos):
    """POST /video/bbb-container con un archivo (y start, si se pasa)."""
    return client.post(URL, files={"file": (nombre, contenido, "video/mp4")},
                       data={k: str(v) for k, v in campos.items()})


def _pistas(mp4: bytes) -> list[tuple]:
    """(tipo, códec, canales) de cada pista, con ffprobe (vía
    run_ffprobe: vale también con el worker de Docker)."""
    with ffmpeg_work_dir() as carpeta:
        ruta = carpeta / "video.mp4"
        ruta.write_bytes(mp4)
        datos = probe(ruta)
    return [(s["codec_type"], s["codec_name"], s.get("channels"))
            for s in datos["streams"]]


# --- Con ffmpeg de verdad ----------------------------------------------------

def test_devuelve_mp4_con_cuatro_pistas(client, ffmpeg_de_verdad):
    """200 + MP4 con vídeo + AAC mono + MP3 estéreo + AC3."""
    r = _subir(client, generar_video(64, 48, segundos=2, audio=True))
    assert r.status_code == 200
    assert r.headers["content-type"] == "video/mp4"
    assert _pistas(r.content) == [("video", "h264", None),
                                  ("audio", "aac", 1),
                                  ("audio", "mp3", 2),
                                  ("audio", "ac3", 2)]


def test_con_start(client, ffmpeg_de_verdad):
    """Con start=1 en un vídeo de 3 s, sale un MP4 más corto."""
    r = _subir(client, generar_video(64, 48, segundos=3, audio=True),
               start=1)
    assert r.status_code == 200
    with ffmpeg_work_dir() as carpeta:
        ruta = carpeta / "video.mp4"
        ruta.write_bytes(r.content)
        duracion = float(probe(ruta)["format"]["duration"])
    assert 0 < duracion < 3


def test_sin_audio_da_400(client, ffmpeg_de_verdad):
    """Un vídeo sin audio -> 400."""
    r = _subir(client, generar_video(64, 48, segundos=1, audio=False))
    assert r.status_code == 400
    assert "no tiene audio" in r.json()["detail"]


def test_no_es_un_video_da_400(client, ffmpeg_de_verdad):
    """Un texto -> 400 (ffprobe no lo lee)."""
    r = _subir(client, b"esto no es un video", nombre="x.mp4")
    assert r.status_code == 400
    assert "no es un vídeo" in r.json()["detail"]


def test_start_fuera_da_400(client, ffmpeg_de_verdad):
    """start después del final -> 400."""
    r = _subir(client, generar_video(64, 48, segundos=1, audio=True),
               start=5)
    assert r.status_code == 400
    assert "fuera del vídeo" in r.json()["detail"]


# --- Sin ffmpeg ------------------------------------------------------------

def test_vacio_da_400(client):
    r = _subir(client, b"")
    assert r.status_code == 400
    assert r.json()["detail"] == "El archivo está vacío."


@pytest.mark.parametrize("start", ["-1", "abc", "nan"])
def test_start_invalido_da_422(client, start):
    """start negativo o que no es un número -> 422 (FastAPI)."""
    r = client.post(URL, files={"file": ("v.mp4", b"x", "video/mp4")},
                    data={"start": start})
    assert r.status_code == 422


def test_sin_archivo_da_422(client):
    assert client.post(URL).status_code == 422


@pytest.mark.parametrize("error, codigo, texto", [
    (VideoIlegibleError("x"), 400, "no es un vídeo"),
    (SinPistaDeVideoError("x"), 400, "ninguna pista de vídeo"),
    (SinPistaDeAudioError("x"), 400, "no tiene audio"),
    (InicioFueraDelVideoError("start=9 s"), 400, "start=9 s"),
    (FFmpegError("ffmpeg falló"), 500, "ffmpeg falló al crear"),
    (FFmpegTimeoutError("timeout"), 500, "no responde"),
    (FileNotFoundError("ffmpeg"), 500, "no está instalado"),
])
def test_errores(client, monkeypatch, error, codigo, texto):
    """Cada error del service con su código."""
    def falla(entrada, salida, start):
        raise error

    monkeypatch.setattr(SERVICE, falla)
    r = _subir(client, b"video")
    assert r.status_code == codigo
    assert texto in r.json()["detail"]


def test_nombres_fijos_y_start_por_defecto(client, monkeypatch):
    """El service recibe "entrada"/"salida.mp4" (nunca el nombre del
    cliente) y start=0 si no se manda; se devuelve lo que escribe."""
    vistos = []

    def falso(entrada, salida, start):
        vistos.append((entrada.name, salida.name, start,
                       entrada.read_bytes()))
        salida.write_bytes(b"mp4!")

    monkeypatch.setattr(SERVICE, falso)
    r = _subir(client, b"video", nombre="../../etc/passwd")
    assert r.status_code == 200
    assert r.content == b"mp4!"
    assert vistos == [("entrada", "salida.mp4", 0, b"video")]


def test_aparece_en_openapi(client):
    """Documentado como video/mp4, con start opcional."""
    esquema = client.get("/openapi.json").json()
    post = esquema["paths"][URL]["post"]
    assert "video/mp4" in post["responses"]["200"]["content"]
