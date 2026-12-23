"""Tests de services.video_ladder (P2, ex4: encoding ladder).

La selección de peldaños y el comando se prueban sin ffmpeg; con ffmpeg de
verdad (skip si no está), una ladder pequeña: tamaños, fotogramas I
alineados y el ZIP.
"""

import json
import shutil
import zipfile
from pathlib import Path

import pytest

from services.ffmpeg_runner import run_ffmpeg
from services.video_gop import analyze_gop
from services.video_info import get_video_info
from services.video_ladder import (H264, LADDER, Ladder, Peldano,
                                   encode_ladder, make_ladder_zip)
from tests.helpers import generar_video

hay_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None,
                                reason="ffmpeg no está instalado")


@pytest.mark.parametrize("alto, esperados", [
    (2160, [1080, 720, 480, 360]), (1080, [1080, 720, 480, 360]),
    (1079, [720, 480, 360]), (480, [480, 360]), (180, [180]), (97, [96]),
])
def test_nunca_amplia(alto, esperados):
    """Solo los peldaños que caben; si no cabe ninguno, el tamaño del
    original (en par) con el bitrate más bajo."""
    peldanos = LADDER.para(alto).peldanos
    assert [p.alto for p in peldanos] == esperados
    assert peldanos[-1].kbps == 350


def test_ladder_de_mayor_a_menor():
    """Alto y bitrate bajan a la vez."""
    altos = [p.alto for p in LADDER.peldanos]
    kbps = [p.kbps for p in LADDER.peldanos]
    assert altos == sorted(altos, reverse=True)
    assert kbps == sorted(kbps, reverse=True)


def test_un_solo_comando_con_todas_las_salidas():
    """Una entrada, un split y una salida por peldaño."""
    ladder = Ladder(H264, (Peldano(96, 200), Peldano(48, 100)))
    args = ladder.argumentos(Path("e"), Path("c"))
    assert args.count("-i") == 1
    assert args[args.index("-filter_complex") + 1] == (
        "[0:v:0]split=2[c0][c1];[c0]scale=-2:96,setsar=1[v0];"
        "[c1]scale=-2:48,setsar=1[v1]")
    assert args[-1] == str(Path("c/48p.mp4"))
    assert str(Path("c/96p.mp4")) in args
    assert args[args.index("-b:v") + 1] == "200k"
    assert args[args.index("-maxrate") + 1] == "220k"
    assert args[args.index("-bufsize") + 1] == "400k"


@hay_ffmpeg
def test_real_tamanos_y_fotogramas_i_alineados(tmp_path):
    """Cada versión tiene su tamaño y los mismos I, uno cada 2 s, aunque
    el original tenga un cambio de escena en medio."""
    entrada = tmp_path / "entrada"
    run_ffmpeg(["-y", "-f", "lavfi", "-i",
                "testsrc=size=192x108:rate=10:duration=3",
                "-f", "lavfi", "-i",
                "color=blue:size=192x108:rate=10:duration=2",
                "-filter_complex", "[0][1]concat", "-c:v", "libx264",
                "-f", "mp4", str(entrada)])
    ladder = Ladder(H264, (Peldano(720, 900), Peldano(96, 200),
                           Peldano(48, 100)))
    hecha = encode_ladder(entrada, tmp_path, ladder)
    assert [p.nombre for p in hecha.peldanos] == ["96p", "48p"]
    for peldano, ancho in zip(hecha.peldanos, (170, 86)):
        ruta = hecha.ruta(peldano, tmp_path)
        video = get_video_info(ruta)["video"]
        assert (video["width"], video["height"]) == (ancho, peldano.alto)
        assert analyze_gop(ruta)["summary"]["i_positions"] == [0, 20, 40]


@hay_ffmpeg
def test_real_zip_con_resumen(tmp_path):
    """El ZIP lleva los vídeos y ladder.json."""
    entrada = tmp_path / "entrada"
    entrada.write_bytes(generar_video(128, 96))
    salida = make_ladder_zip(entrada, tmp_path / "salida.zip")
    with zipfile.ZipFile(salida) as archivo:
        assert archivo.testzip() is None
        assert archivo.namelist() == ["96p.mp4", "ladder.json"]
        resumen = json.loads(archivo.read("ladder.json"))
        assert resumen["renditions"] == [{
            "file": "96p.mp4", "height": 96, "target_kbps": 350,
            "size_bytes": archivo.getinfo("96p.mp4").file_size}]
