"""Tests de POST /video/jobs y de la web (P2, ex6)."""

import re
import time

import pytest

from app.routers import jobs
from app.schemas import JobOutput
from services.jobs import ColaLlenaError
from services.video_convert import CODECS
from tests.helpers import generar_video, tamano_del_video


@pytest.fixture(autouse=True)
def resultados(tmp_path, monkeypatch):
    """Los resultados, en una carpeta solo para el test."""
    monkeypatch.setattr(jobs, "get_data_dir", lambda n: tmp_path / n)
    return tmp_path / "results"


def _crear(client, contenido: bytes, **campos):
    """POST /video/jobs."""
    return client.post("/video/jobs", data=campos,
                       files={"file": ("v.mp4", contenido, "video/mp4")})


def _acabar(client, trabajo_id: str) -> dict:
    """Pregunta hasta que el trabajo acaba (30 s como mucho)."""
    limite = time.monotonic() + 30
    while True:
        estado = client.get(f"/video/jobs/{trabajo_id}").json()
        if estado["status"] in ("done", "error"):
            return estado
        assert time.monotonic() < limite, estado
        time.sleep(0.05)


def test_convertir_de_principio_a_fin(client, ffmpeg_de_verdad):
    """202 al momento; al acabar, el vídeo se puede bajar, y a trozos."""
    r = _crear(client, generar_video(128, 96), output="vp9", bitrate=200)
    assert r.status_code == 202
    estado = _acabar(client, r.json()["id"])
    assert (estado["status"], estado["progress"]) == ("done", 100.0)
    r = client.get(estado["result"]["url"])
    assert r.headers["content-type"] == "video/webm"
    assert len(r.content) == estado["result"]["size_bytes"]
    assert tamano_del_video(r.content) == (128, 96)
    r = client.get(estado["result"]["url"], headers={"Range": "bytes=0-3"})
    assert (r.status_code, r.content) == (206, b"\x1a\x45\xdf\xa3")


def test_ladder_en_streaming(client, ffmpeg_de_verdad):
    """La ladder deja un stream que se puede abrir, no un archivo."""
    creado = _crear(client, generar_video(128, 96), output="ladder").json()
    resultado = _acabar(client, creado["id"])["result"]
    assert client.get(resultado["url"]).text.startswith("#EXTM3U")
    assert [v["name"] for v in resultado["renditions"]] == ["96p"]
    assert resultado["size_bytes"] == resultado["renditions"][0]["size_bytes"]
    assert client.get(f"/video/jobs/{creado['id']}/file").status_code == 404


def test_si_no_es_un_video_se_dice_en_el_estado(client, ffmpeg_de_verdad):
    """Se acepta y luego acaba en error, con el motivo."""
    creado = _crear(client, b"esto no es un video", output="av1").json()
    estado = _acabar(client, creado["id"])
    assert estado["status"] == "error"
    assert "no es un vídeo" in estado["error"]


def test_borra_los_resultados_viejos(client, ffmpeg_de_verdad, resultados,
                                     monkeypatch):
    """Solo se guardan los últimos."""
    monkeypatch.setattr(jobs, "MAX_RESULTADOS", 1)
    video = generar_video(64, 48)
    ids = []
    for _ in range(2):
        ids.append(_crear(client, video, output="vp8").json()["id"])
        _acabar(client, ids[-1])
    assert [p.stem for p in resultados.iterdir()] == [ids[1]]
    assert client.get(f"/video/jobs/{ids[0]}/file").status_code == 404


def test_errores_de_la_peticion(client):
    """Vacío -> 400; salida que no existe -> 422; trabajo -> 404."""
    assert _crear(client, b"", output="vp9").status_code == 400
    assert _crear(client, b"v", output="h264").status_code == 422
    assert client.get("/video/jobs/nada").status_code == 404
    assert client.get("/video/jobs/nada/file").status_code == 404


def test_cola_llena_da_503(client, monkeypatch):
    """503 con Retry-After."""
    def llena(hacer):
        raise ColaLlenaError

    monkeypatch.setattr(jobs.cola, "crear", llena)
    r = _crear(client, b"video", output="vp9")
    assert r.status_code == 503
    assert r.headers["retry-after"] == "30"


def test_las_salidas_son_los_codecs_y_la_ladder():
    """Un códec nuevo hay que añadirlo también aquí."""
    assert [s.value for s in JobOutput] == [*CODECS, "ladder"]


@pytest.mark.parametrize("pagina", ["/", "/player"])
def test_paginas_y_sus_archivos(client, pagina):
    """Las páginas cargan, y todo lo que enlazan de /static existe."""
    r = client.get(pagina)
    assert r.status_code == 200
    enlaces = re.findall(r'(?:src|href)="(/static/[^"]+)"', r.text)
    assert "/static/estilo.css" in enlaces
    css = client.get("/static/estilo.css").text
    enlaces += [f"/static/{u}" for u in re.findall(r"url\(([^)]+)\)", css)]
    assert {client.get(u).status_code for u in enlaces} == {200}
