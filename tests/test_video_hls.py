"""Tests de services.video_hls (P2, ex5: empaquetado en HLS)."""

import os
import shutil

import pytest

from services import video_hls
from services.ffmpeg_runner import FFmpegError
from services.video_gop import analyze_gop
from services.video_hls import (MASTER, find_stream_file, get_streams_dir,
                                list_streams, make_stream, package_hls)
from services.video_ladder import H264, Ladder, Peldano, encode_ladder
from tests.helpers import generar_video

hay_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None,
                                reason="ffmpeg no está instalado")


@pytest.fixture
def streams(tmp_path, monkeypatch):
    """Carpeta de streams vacía, solo para el test."""
    carpeta = tmp_path / "streams"
    monkeypatch.setattr(video_hls, "get_streams_dir", lambda: carpeta)
    return carpeta


def _stream_falso(streams, letra: str, segundo: int) -> str:
    """Crea un stream con un master vacío y una fecha fija."""
    stream_id = letra * 32
    (streams / stream_id / "720p").mkdir(parents=True)
    (streams / stream_id / "720p" / "seg_000.ts").write_bytes(b"ts")
    maestro = streams / stream_id / MASTER
    maestro.write_text("#EXTM3U")
    os.utime(maestro, (segundo, segundo))
    return stream_id


def test_carpeta_en_modo_volume(monkeypatch, tmp_path):
    """En Docker, los streams van al volumen compartido."""
    monkeypatch.setenv("FFMPEG_MODE", "volume")
    monkeypatch.setenv("FFMPEG_SHARED_DIR", str(tmp_path))
    assert get_streams_dir() == tmp_path / "streams"


def test_lista_del_mas_nuevo_al_mas_viejo(streams):
    """Sin carpeta, lista vacía. Lo que no es un stream acabado no sale."""
    assert list_streams() == []
    a, b = _stream_falso(streams, "a", 100), _stream_falso(streams, "b", 200)
    (streams / ("c" * 32)).mkdir()          # sin master: a medias
    (streams / "otra cosa").mkdir()
    assert list_streams() == [b, a]


def test_encuentra_solo_los_archivos_del_stream(streams):
    """Los que existen se encuentran; lo demás es None."""
    a = _stream_falso(streams, "a", 100)
    assert find_stream_file(a, MASTER).read_text() == "#EXTM3U"
    assert find_stream_file(a, "720p/seg_000.ts").read_bytes() == b"ts"
    assert find_stream_file(a, "720p/seg_001.ts") is None


@pytest.mark.parametrize("stream_id, ruta", [
    ("..", MASTER), ("a" * 32, "../secreto.txt"),
    ("a" * 32, "720p/../../secreto.txt"), ("a" * 32, "secreto.txt"),
    ("A" * 32, MASTER), ("a" * 31, MASTER), ("a" * 32, f"{MASTER}\n"),
])
def test_no_se_puede_salir_del_stream(streams, stream_id, ruta):
    """Ids y rutas raras -> None, aunque el archivo exista."""
    _stream_falso(streams, "a", 100)
    (streams / "secreto.txt").write_text("no")
    (streams / ("a" * 32) / "secreto.txt").write_text("no")
    assert find_stream_file(stream_id, ruta) is None


@hay_ffmpeg
@pytest.mark.parametrize("audio", [True, False], ids=["audio", "mudo"])
def test_real_empaqueta_todas_las_versiones(tmp_path, audio):
    """El master enlaza las dos versiones, y cada trozo dura 2 s y empieza
    en un fotograma I."""
    entrada = tmp_path / "entrada"
    entrada.write_bytes(generar_video(128, 96, segundos=5, audio=audio))
    ladder = Ladder(H264, (Peldano(96, 200), Peldano(48, 100)))
    encode_ladder(entrada, tmp_path, ladder)
    salida = tmp_path / "stream"
    salida.mkdir()
    package_hls(ladder, tmp_path, salida)
    maestro = (salida / MASTER).read_text()
    assert "RESOLUTION=128x96" in maestro and "RESOLUTION=64x48" in maestro
    assert ("mp4a" in maestro) == audio
    for version in ("96p", "48p"):
        assert f"{version}/index.m3u8" in maestro
        trozos = sorted((salida / version).glob("*.ts"))
        assert [t.name for t in trozos] == [
            "seg_000.ts", "seg_001.ts", "seg_002.ts"]
        for trozo in trozos:
            assert analyze_gop(trozo)["sequence"].startswith("I")


@hay_ffmpeg
def test_real_guarda_el_stream_y_borra_los_viejos(streams, tmp_path):
    """Se quedan los MAX_STREAMS más nuevos."""
    viejos = [_stream_falso(streams, letra, i)
              for i, letra in enumerate("abcde")]
    entrada = tmp_path / "entrada"
    entrada.write_bytes(generar_video(128, 96))
    stream = make_stream(entrada)
    trozo = find_stream_file(stream["id"], "96p/seg_000.ts")
    assert stream["renditions"] == [
        {"name": "96p", "height": 96, "target_kbps": 350,
         "size_bytes": trozo.stat().st_size}]
    assert list_streams() == [stream["id"], *reversed(viejos[1:])]


def test_si_falla_no_deja_restos(streams, tmp_path, monkeypatch):
    """Un fallo al empaquetar borra la carpeta del stream."""
    def falla(*args):
        raise FFmpegError("falló")

    monkeypatch.setattr(video_hls, "encode_ladder", lambda *a: None)
    monkeypatch.setattr(video_hls, "package_hls", falla)
    with pytest.raises(FFmpegError):
        make_stream(tmp_path / "entrada")
    assert list(streams.iterdir()) == []
