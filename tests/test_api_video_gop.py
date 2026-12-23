"""Tests de POST /video/gop y POST /video/gop-encode (S2, ex9).

- **Con ffmpeg/ffprobe de verdad** (fixture ``ffmpeg_de_verdad``): en
  local, los del Mac; dentro de ``docker compose run api pytest``, el
  worker por el volumen.
- **Con el service parcheado** (``monkeypatch``): para los errores.

Los vídeos son sintéticos (``testsrc``), nunca Big Buck Bunny.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - Subir archivos con TestClient (``files=``):
      https://www.python-httpx.org/quickstart/#sending-multipart-file-uploads
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
"""

import pytest

from services.ffmpeg_runner import FFmpegError, FFmpegTimeoutError
from services.video_gop import SinFotogramasError
from tests.helpers import generar_video

URL_GOP = "/video/gop"
URL_ENCODE = "/video/gop-encode"


def _subir(client, url: str, contenido: bytes, nombre: str = "video.mp4",
           **campos):
    """POST con un archivo y, si hay, campos de formulario."""
    return client.post(url, files={"file": (nombre, contenido,
                                            "video/mp4")},
                       data={k: str(v) for k, v in campos.items()})


# --- Con ffmpeg de verdad ----------------------------------------------------

def test_gop_de_un_video(client, ffmpeg_de_verdad):
    """Un testsrc de 1 s a 10 fps: 10 fotogramas, el primero I."""
    r = _subir(client, URL_GOP, generar_video(64, 48, audio=False))
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/json"
    datos = r.json()
    assert set(datos) == {"sequence", "frames", "summary"}
    assert len(datos["sequence"]) == len(datos["frames"]) == 10
    assert datos["sequence"][0] == "I"
    assert datos["frames"][0]["key_frame"] is True
    assert datos["summary"]["i_positions"][0] == 0
    assert set(datos["summary"]["by_type"]) == {"I", "P", "B"}


def test_encode_y_luego_gop(client, ffmpeg_de_verdad):
    """gop-encode con g=5, bf=0 y después /video/gop: I cada 5, sin B."""
    original = generar_video(64, 48, segundos=2)
    r = _subir(client, URL_ENCODE, original, g=5, bf=0)
    assert r.status_code == 200
    assert r.headers["content-type"] == "video/mp4"
    datos = _subir(client, URL_GOP, r.content).json()
    assert datos["summary"]["i_positions"] == [0, 5, 10, 15]
    assert datos["summary"]["gop_lengths"] == [5, 5, 5, 5]
    assert "B" not in datos["sequence"]


@pytest.mark.parametrize("url, campos", [(URL_GOP, {}),
                                         (URL_ENCODE, {"g": 12, "bf": 2})],
                         ids=["gop", "gop-encode"])
def test_archivo_que_no_es_video_da_400(client, ffmpeg_de_verdad, url,
                                        campos):
    """ffprobe/ffmpeg no lo pueden leer -> 400."""
    r = _subir(client, url, b"esto no es un video", nombre="x.txt",
               **campos)
    assert r.status_code == 400
    assert "no es un vídeo" in r.json()["detail"]


# --- Sin ffmpeg (validación y errores) ---------------------------------------

@pytest.mark.parametrize("url, campos", [(URL_GOP, {}),
                                         (URL_ENCODE, {"g": 12, "bf": 2})],
                         ids=["gop", "gop-encode"])
def test_archivo_vacio_da_400(client, url, campos):
    """Vacío -> 400 antes de llamar a ffmpeg."""
    r = _subir(client, url, b"", **campos)
    assert r.status_code == 400
    assert "vacío" in r.json()["detail"]


@pytest.mark.parametrize("campos", [
    {"g": 0, "bf": 2}, {"g": 601, "bf": 2}, {"g": 12, "bf": -1},
    {"g": 12, "bf": 17}, {"g": "doce", "bf": 2}, {"g": 12}, {"bf": 2},
], ids=["g0", "g601", "bf-1", "bf17", "g-texto", "sin-bf", "sin-g"])
def test_parametros_fuera_de_rango_dan_422(client, campos):
    """g fuera de 1..600 o bf fuera de 0..16 (o que falten) -> 422."""
    assert _subir(client, URL_ENCODE, b"video", **campos).status_code == 422


def test_falta_el_archivo_da_422(client):
    """Sin ``file`` -> 422 de FastAPI."""
    assert client.post(URL_GOP).status_code == 422


@pytest.mark.parametrize("error, codigo, texto", [
    (SinFotogramasError("sin fotogramas"), 400, "fotogramas de vídeo"),
    (FFmpegError("ffprobe falló"), 400, "no es un vídeo"),
    (FFmpegTimeoutError("timeout"), 500, "no responde"),
    (FileNotFoundError("ffprobe"), 500, "no está instalado"),
])
def test_errores_gop(client, monkeypatch, error, codigo, texto):
    """Errores de /video/gop: del archivo -> 400; nuestros -> 500."""
    def falla(entrada):
        raise error

    monkeypatch.setattr("app.routers.video.analyze_gop", falla)
    r = _subir(client, URL_GOP, b"video")
    assert r.status_code == codigo
    assert texto in r.json()["detail"]


def test_encode_pasa_g_y_bf_al_service(client, monkeypatch):
    """El service recibe "entrada"/"salida.mp4" y los g y bf pedidos, y
    la respuesta es lo que escribe en la salida."""
    vistos = []

    monkeypatch.setattr("app.routers.video.check_video", lambda e: None)

    def codificar(entrada, salida, g, bf):
        vistos.append((entrada.name, salida.name, g, bf))
        salida.write_bytes(b"mp4 falso")

    monkeypatch.setattr("app.routers.video.encode_gop", codificar)
    r = _subir(client, URL_ENCODE, b"video", nombre="../../x", g=250, bf=3)
    assert r.status_code == 200
    assert r.content == b"mp4 falso"
    assert vistos == [("entrada", "salida.mp4", 250, 3)]


def test_encode_si_ffmpeg_falla_da_500(client, monkeypatch):
    """El vídeo es válido pero la recodificación falla -> 500."""
    monkeypatch.setattr("app.routers.video.check_video", lambda e: None)

    def falla(entrada, salida, g, bf):
        raise FFmpegError("ffmpeg falló")

    monkeypatch.setattr("app.routers.video.encode_gop", falla)
    r = _subir(client, URL_ENCODE, b"video", g=12, bf=2)
    assert r.status_code == 500
    assert "otro GOP" in r.json()["detail"]


def test_aparecen_en_openapi(client):
    """/video/gop con su response_model y /video/gop-encode como MP4."""
    esquema = client.get("/openapi.json").json()
    gop = esquema["paths"][URL_GOP]["post"]["responses"]["200"]
    ref = gop["content"]["application/json"]["schema"]["$ref"]
    assert ref.endswith("/VideoGopOut")
    encode = esquema["paths"][URL_ENCODE]["post"]["responses"]["200"]
    assert "video/mp4" in encode["content"]
