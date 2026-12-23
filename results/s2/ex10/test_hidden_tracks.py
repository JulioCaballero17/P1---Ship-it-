"""Tests ocultos del ex10 (prompt battle): POST /video/tracks.

Solo usan HTTP (TestClient) y el contrato JSON del prompt, así que valen
para cualquier implementación. Ningún modelo los ve antes de terminar.
Los vídeos se generan con ffmpeg (testsrc + sine), nunca BBB.
"""

import subprocess
import tempfile
from pathlib import Path

import pytest

URL = "/video/tracks"
CAMPOS = {"index", "type", "codec", "codec_long_name", "language", "title",
          "channels", "width", "height"}


def _ffmpeg(args: list[str]) -> bytes:
    with tempfile.TemporaryDirectory() as d:
        salida = Path(d) / "out.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *args, str(salida)],
                       check=True)
        return salida.read_bytes()


VIDEO = ["-f", "lavfi", "-i", "testsrc=size=32x24:rate=10:duration=1"]


def _audio(canales: int, freq: int) -> list[str]:
    layout = "mono" if canales == 1 else "stereo"
    return ["-f", "lavfi", "-i",
            f"sine=frequency={freq}:duration=1,"
            f"aformat=channel_layouts={layout}"]


def _subir(client, contenido: bytes, nombre: str = "video.mp4"):
    return client.post(URL, files={"file": (nombre, contenido, "video/mp4")})


def test_tres_pistas_con_idioma(client, ffmpeg_de_verdad):
    mp4 = _ffmpeg([*VIDEO, *_audio(1, 440), *_audio(2, 880),
                   "-map", "0", "-map", "1", "-map", "2",
                   "-c:v", "libx264", "-pix_fmt", "yuv420p",
                   "-c:a:0", "aac", "-c:a:1", "ac3",
                   "-metadata:s:a:0", "language=spa"])
    r = _subir(client, mp4)
    assert r.status_code == 200
    d = r.json()
    assert set(d) == {"total", "by_type", "tracks"}
    assert d["total"] == 3
    assert d["by_type"] == {"video": 1, "audio": 2}
    assert [(t["index"], t["type"], t["codec"]) for t in d["tracks"]] == [
        (0, "video", "h264"), (1, "audio", "aac"), (2, "audio", "ac3")]
    for t in d["tracks"]:
        assert set(t) == CAMPOS
    v, a0, a1 = d["tracks"]
    assert (v["width"], v["height"], v["channels"]) == (32, 24, None)
    assert (a0["channels"], a1["channels"]) == (1, 2)
    assert a0["width"] is None and a0["height"] is None
    assert a0["language"] == "spa"
    assert a1["language"] is None  # "und" -> null
    assert v["codec_long_name"]


def test_contenedor_cuatro_pistas_como_ex5(client, ffmpeg_de_verdad):
    mp4 = _ffmpeg([*VIDEO, *_audio(1, 440), *_audio(2, 660), *_audio(2, 880),
                   "-map", "0", "-map", "1", "-map", "2", "-map", "3",
                   "-c:v", "libx264", "-pix_fmt", "yuv420p",
                   "-c:a:0", "aac", "-c:a:1", "libmp3lame", "-c:a:2", "ac3"])
    r = _subir(client, mp4)
    assert r.status_code == 200
    d = r.json()
    assert d["total"] == 4
    assert d["by_type"] == {"video": 1, "audio": 3}
    assert [t["codec"] for t in d["tracks"]] == ["h264", "aac", "mp3", "ac3"]
    assert [t["channels"] for t in d["tracks"]] == [None, 1, 2, 2]


def test_solo_video(client, ffmpeg_de_verdad):
    mp4 = _ffmpeg([*VIDEO, "-c:v", "libx264", "-pix_fmt", "yuv420p"])
    r = _subir(client, mp4)
    assert r.status_code == 200
    d = r.json()
    assert (d["total"], d["by_type"]) == (1, {"video": 1})
    assert d["tracks"][0]["channels"] is None
    assert d["tracks"][0]["language"] is None


@pytest.mark.parametrize("contenido", [b"esto no es un video",
                                       b"\x00" * 1000])
def test_archivo_no_valido_400(client, ffmpeg_de_verdad, contenido):
    r = _subir(client, contenido, "falso.mp4")
    assert r.status_code == 400
    assert "detail" in r.json()


def test_archivo_vacio_400(client, ffmpeg_de_verdad):
    r = _subir(client, b"", "vacio.mp4")
    assert r.status_code == 400


def test_sin_archivo_422(client):
    assert client.post(URL).status_code == 422


def test_sale_en_openapi(client):
    esquema = client.get("/openapi.json").json()
    assert "post" in esquema["paths"][URL]
