"""Tests de POST /video/hls y de las rutas de streaming (P2, ex5)."""

import time

import pytest

from services import video_hls
from services.ffmpeg_runner import FFmpegError
from tests.helpers import generar_video

ID = "a" * 32


@pytest.fixture
def streams(tmp_path, monkeypatch):
    """Una carpeta de streams con uno falso dentro."""
    (tmp_path / ID / "720p").mkdir(parents=True)
    (tmp_path / ID / "master.m3u8").write_text("#EXTM3U")
    (tmp_path / ID / "720p" / "seg_000.ts").write_bytes(b"x" * 5000)
    monkeypatch.setattr(video_hls, "get_streams_dir", lambda: tmp_path)
    return tmp_path


def _subir(client, contenido: bytes):
    """POST /video/hls con un archivo."""
    return client.post("/video/hls", files={"file": ("v.mp4", contenido,
                                                     "video/mp4")})


def test_de_la_subida_al_ultimo_trozo(client, ffmpeg_de_verdad):
    """Subir un vídeo y seguir los enlaces como haría un reproductor:
    master -> playlist de una versión -> trozo."""
    r = _subir(client, generar_video(128, 96))
    assert r.status_code == 200
    stream = r.json()
    assert client.get("/streams").json()["streams"][0] == stream["id"]
    maestro = client.get(stream["master_url"])
    assert maestro.headers["content-type"] == "application/vnd.apple.mpegurl"
    base = stream["master_url"].rsplit("/", 1)[0]
    version = next(x for x in maestro.text.splitlines()
                   if x.endswith("index.m3u8"))
    lista = client.get(f"{base}/{version}").text
    trozo = next(x for x in lista.splitlines() if x.endswith(".ts"))
    r = client.get(f"{base}/{version.split('/')[0]}/{trozo}")
    assert r.headers["content-type"] == "video/mp2t"
    assert r.content[:1] == b"\x47"         # byte de sincronía de MPEG-TS


def test_kbps_envia_despacio(client, streams):
    """5000 bytes a 100 kb/s son 0,4 s, y llegan enteros."""
    inicio = time.perf_counter()
    r = client.get(f"/streams/{ID}/720p/seg_000.ts?kbps=100")
    assert time.perf_counter() - inicio >= 0.35
    assert r.content == b"x" * 5000
    assert r.headers["content-length"] == "5000"


@pytest.mark.parametrize("url, codigo", [
    (f"/streams/{ID}/master.m3u8", 200),
    (f"/streams/{ID}/720p/seg_009.ts", 404),
    (f"/streams/{'b' * 32}/master.m3u8", 404),
    (f"/streams/{ID}/..%2F..%2Fapp%2Fmain.py", 404),
    (f"/streams/{ID}/720p/seg_000.ts?kbps=1", 422),
])
def test_codigos(client, streams, url, codigo):
    """Lo que existe, 200; lo que no, 404; kbps fuera de rango, 422."""
    assert client.get(url).status_code == codigo


def test_player(client):
    """La página del reproductor, con la versión de hls.js fijada."""
    r = client.get("/player")
    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]
    assert "hls.js@1.7.5" in r.text and 'integrity="sha384-' in r.text


def test_no_es_video_da_400(client, ffmpeg_de_verdad):
    """Texto -> 400."""
    assert _subir(client, b"esto no es un video").status_code == 400


def test_error_de_ffmpeg_da_500(client, monkeypatch):
    """Si falla la ladder o el empaquetado -> 500."""
    def falla(entrada):
        raise FFmpegError("falló")

    monkeypatch.setattr("app.routers.video.check_video", lambda e: None)
    monkeypatch.setattr("app.routers.video.make_stream", falla)
    r = _subir(client, b"video")
    assert r.status_code == 500
    assert "crear el stream" in r.json()["detail"]
