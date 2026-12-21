"""Tests de las defensas del ejercicio 10 (app/limites.py, AI_ATTACKS.md).

Cada test reproduce, en pequeño, uno de los ataques que funcionaron y
comprueba que ahora la API responde lo que tiene que responder:

- A1/A10: cuerpo demasiado grande -> 413 (con y sin Content-Length).
- A2/A3: bombas de descompresión -> 413, sin decodificar la imagen.
- A12: demasiadas peticiones pesadas a la vez -> 503 y /health sigue vivo.
- S2, ex5: las rutas ``/video/`` tienen su propio límite (100 MB) y el
  resto sigue con 20 MB.

Para que vayan rápido, los límites se bajan con monkeypatch (o se usa un
middleware con un límite pequeño) en vez de mandar archivos de verdad de
20 MB o imágenes de 4 MP.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - https://docs.pytest.org/en/stable/how-to/monkeypatch.html
    - Subida "chunked" con httpx (cuerpo de un generador, sin
      Content-Length):
      https://www.python-httpx.org/advanced/clients/#streaming-requests
"""

import asyncio

import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from PIL import Image

import app.limites as limites
from app.main import health
from tests.helpers import imagen_a_bytes


# --- A1 / A10: tamaño del cuerpo ------------------------------------------

@pytest.fixture
def mini_app() -> TestClient:
    """App mínima con LimiteCuerpo a 100 bytes: un endpoint que devuelve
    cuántos bytes ha recibido."""
    app = FastAPI()

    @app.post("/eco")
    async def eco(request: Request) -> dict[str, int]:
        return {"bytes": len(await request.body())}

    app.add_middleware(limites.LimiteCuerpo, max_bytes=100)
    return TestClient(app)


def test_cuerpo_pequeno_pasa(mini_app):
    """Por debajo del límite, la petición llega entera."""
    r = mini_app.post("/eco", content=b"x" * 100)
    assert r.status_code == 200
    assert r.json() == {"bytes": 100}


def test_content_length_grande_da_413(mini_app):
    """A1: con Content-Length > límite, 413 sin leer el cuerpo."""
    r = mini_app.post("/eco", content=b"x" * 101)
    assert r.status_code == 413
    assert "demasiado grande" in r.json()["detail"]


def test_chunked_grande_da_413(mini_app):
    """A1b: sin Content-Length (el cuerpo sale de un generador, httpx lo
    manda "chunked"), se cuentan los bytes y se corta con 413. Antes del
    arreglo final esto daba 400 ("error parsing the body")."""
    def trozos():
        for _ in range(10):
            yield b"x" * 50

    r = mini_app.post("/eco", content=trozos())
    assert r.status_code == 413


def test_la_api_real_tiene_el_limite(client):
    """La app de verdad lleva el middleware: 21 MB a /color -> 413."""
    r = client.post("/color/rgb-to-yuv", content=b"{" + b" " * (21 << 20),
                    headers={"Content-Type": "application/json"})
    assert r.status_code == 413


# --- S2, ex5: límite propio para /video/ -----------------------------------

@pytest.fixture
def mini_app_video() -> TestClient:
    """App mínima con 100 bytes de límite normal y 1000 para /video/."""
    app = FastAPI()

    @app.post("/eco")
    async def eco(request: Request) -> dict[str, int]:
        return {"bytes": len(await request.body())}

    @app.post("/video/eco")
    async def eco_video(request: Request) -> dict[str, int]:
        return {"bytes": len(await request.body())}

    app.add_middleware(limites.LimiteCuerpo, max_bytes=100,
                       max_bytes_video=1000)
    return TestClient(app)


def test_video_tiene_su_propio_limite(mini_app_video):
    """500 bytes: 413 en /eco, pero pasan en /video/eco."""
    assert mini_app_video.post("/eco", content=b"x" * 500).status_code == 413
    r = mini_app_video.post("/video/eco", content=b"x" * 500)
    assert r.status_code == 200
    assert r.json() == {"bytes": 500}


def test_video_por_encima_de_su_limite_da_413(mini_app_video):
    """Más de 1000 bytes en /video/ -> 413 (con y sin Content-Length), y
    el mensaje dice el límite de vídeo."""
    def trozos():
        for _ in range(30):
            yield b"x" * 50

    r = mini_app_video.post("/video/eco", content=b"x" * 1001)
    assert r.status_code == 413
    assert mini_app_video.post("/video/eco",
                               content=trozos()).status_code == 413


@pytest.mark.parametrize("ruta, limite", [
    ("/video/bbb-container", 1000),
    ("/video/info", 1000),
    ("/image/resize", 100),
    ("/videos", 100),            # no empieza por "/video/"
    ("/", 100),
])
def test_limite_para_cada_ruta(ruta, limite):
    """Qué límite se aplica a cada ruta."""
    middleware = limites.LimiteCuerpo(None, max_bytes=100,
                                      max_bytes_video=1000)
    assert middleware.limite_para(ruta) == limite


def test_valores_por_defecto():
    """20 MB para todo y 100 MB para los vídeos (BBB completo, 62 MB,
    cabe)."""
    assert limites.MAX_BYTES == 20 * 1024 * 1024
    assert limites.MAX_VIDEO_BYTES == 100 * 1024 * 1024
    assert limites.MAX_VIDEO_BYTES > 62 * 1024 * 1024


def _status_con_content_length(ruta: str, bytes_: int) -> int:
    """Llama a la app DE VERDAD (ASGI, sin TestClient) con una cabecera
    Content-Length de ``bytes_`` y sin cuerpo, y devuelve el código.
    Así se prueba el límite de 100 MB sin mandar 100 MB."""
    from app.main import app

    scope = {"type": "http", "method": "POST", "path": ruta,
             "raw_path": ruta.encode(), "query_string": b"",
             "root_path": "", "scheme": "http", "http_version": "1.1",
             "server": ("test", 80), "client": ("test", 1),
             "headers": [(b"content-length", str(bytes_).encode()),
                         (b"content-type", b"multipart/form-data; "
                                           b"boundary=x")]}
    enviados = []

    async def receive() -> dict:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(mensaje: dict) -> None:
        enviados.append(mensaje)

    asyncio.run(app(scope, receive, send))
    return next(m["status"] for m in enviados
                if m["type"] == "http.response.start")


def test_la_api_real_usa_100_mb_en_video():
    """En la app de verdad: 62 MB (BBB) pasan el middleware en /video/
    (luego falla por otra cosa, pero no es 413); 101 MB, 413; en
    /image/, 21 MB ya es 413."""
    mb = 1024 * 1024
    assert _status_con_content_length("/video/bbb-container",
                                      62 * mb) != 413
    assert _status_con_content_length("/video/bbb-container",
                                      101 * mb) == 413
    assert _status_con_content_length("/image/resize", 21 * mb) == 413


# --- A2 / A3: bombas de descompresión -------------------------------------

@pytest.fixture
def bomba() -> bytes:
    """PNG de 300x300 todo negro: pesa muy poco pero tiene 90 000 píxeles
    (con el límite bajado a 64x64 en los tests, es una "bomba")."""
    return imagen_a_bytes(Image.new("L", (300, 300), 0))


@pytest.mark.parametrize("ruta, datos", [
    ("/jpeg/encode", {"q": "50"}),
    ("/battle", {"target_bytes": "1000"}),
    ("/image/resize", {"factor": "2"}),
    ("/image/chroma", {"mode": "4:2:0"}),
])
def test_imagen_con_demasiados_pixeles_da_413(client, bomba, monkeypatch,
                                              ruta, datos):
    """A2/A3: más píxeles que MAX_PIXELES -> 413 en los 4 endpoints que
    reciben imágenes (antes: 89 s y 2,1 GB de RAM, o un 500)."""
    monkeypatch.setattr(limites, "MAX_PIXELES", 64 * 64)
    r = client.post(ruta, files={"file": ("b.png", bomba, "image/png")},
                    data=datos)
    assert r.status_code == 413
    assert "demasiado grande" in r.json()["detail"]


def test_justo_en_el_limite_pasa(client, monkeypatch):
    """Una imagen de exactamente MAX_PIXELES se acepta (el límite es
    "más de", no "igual o más")."""
    monkeypatch.setattr(limites, "MAX_PIXELES", 64 * 64)
    img = imagen_a_bytes(Image.new("L", (64, 64), 90))
    r = client.post("/jpeg/encode",
                    files={"file": ("x.png", img, "image/png")})
    assert r.status_code == 200


def test_bomba_que_pillow_ni_abre_da_413(client, monkeypatch):
    """A2: si la imagen pasa del doble de Image.MAX_IMAGE_PIXELS, Pillow
    lanza DecompressionBombError al abrirla. Antes no se capturaba y la API
    daba 500; ahora es un 413. (Se baja el límite de Pillow para no tener
    que crear una imagen de 180 megapíxeles.)"""
    monkeypatch.setattr(Image, "MAX_IMAGE_PIXELS", 1000)
    img = imagen_a_bytes(Image.new("L", (100, 100), 0))   # 10 000 > 2000
    r = client.post("/jpeg/encode",
                    files={"file": ("x.png", img, "image/png")})
    assert r.status_code == 413


def test_comprobar_pixeles_no_decodifica(monkeypatch):
    """comprobar_pixeles solo lee la cabecera: no llama a load(). Si lo
    hiciera, una bomba ya habría gastado la memoria."""
    # Primero creamos la imagen (save() sí llama a load()) y DESPUÉS
    # ponemos la trampa.
    datos = imagen_a_bytes(Image.new("L", (300, 300), 0))

    def load_prohibido(self):
        raise AssertionError("no se debería decodificar la imagen")

    monkeypatch.setattr(Image.Image, "load", load_prohibido)
    with pytest.raises(Exception) as error:
        limites.comprobar_pixeles(datos, maximo=100)
    assert getattr(error.value, "status_code", None) == 413


def test_comprobar_pixeles_ignora_lo_que_no_es_imagen():
    """Si no es una imagen, no decide nada: el 400 lo da cada endpoint."""
    assert limites.comprobar_pixeles(b"hola") is None


# --- A12: peticiones pesadas a la vez -------------------------------------

def test_sin_hueco_da_503_con_retry_after(client, png_color, monkeypatch):
    """A12: si ya hay MAX_PESADAS en marcha, 503 al momento con
    Retry-After, sin llegar a procesar la imagen."""
    monkeypatch.setattr(limites, "_en_curso", limites.MAX_PESADAS)
    r = client.post("/jpeg/encode",
                    files={"file": ("x.png", png_color, "image/png")})
    assert r.status_code == 503
    assert r.headers["retry-after"] == limites.REINTENTAR_EN


def test_health_y_color_no_se_limitan(client, monkeypatch):
    """Con la API "llena" de peticiones pesadas, /health y /color siguen
    respondiendo (no llevan la dependencia de concurrencia)."""
    monkeypatch.setattr(limites, "_en_curso", limites.MAX_PESADAS)
    assert client.get("/health").status_code == 200
    r = client.post("/color/rgb-to-yuv", json={"r": 1, "g": 2, "b": 3})
    assert r.status_code == 200


def test_el_contador_vuelve_a_cero(client, png_color):
    """Después de una petición (bien o con error), el hueco se libera."""
    antes = limites._en_curso
    client.post("/jpeg/encode",
                files={"file": ("x.png", png_color, "image/png")})
    client.post("/jpeg/encode",
                files={"file": ("x.png", b"no es imagen", "image/png")})
    assert limites._en_curso == antes


def test_health_es_async():
    """A12: /health es "async def", así no espera a los hilos ocupados."""
    assert asyncio.iscoroutinefunction(health)
