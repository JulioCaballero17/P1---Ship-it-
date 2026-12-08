"""Tests de los endpoints GET /health y POST /color/rgb-to-yuv (ex7).

Se usa el TestClient de FastAPI (fixture ``client`` de conftest.py): hace
peticiones HTTP de verdad a la app, pero en memoria.

Valores esperados: fórmulas YCbCr de JFIF, calculadas a mano.
Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - JFIF (YCbCr): https://www.w3.org/Graphics/JPEG/jfif3.pdf
"""

import pytest


def test_health(client):
    """GET /health -> 200 y exactamente {"status": "ok"} (ex1)."""
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_docs_y_openapi_listan_todos_los_endpoints(client):
    """/docs responde y el esquema OpenAPI tiene los 6 endpoints."""
    assert client.get("/docs").status_code == 200
    rutas = client.get("/openapi.json").json()["paths"]
    for ruta in ("/health", "/color/rgb-to-yuv", "/image/resize",
                 "/image/chroma", "/jpeg/encode", "/battle"):
        assert ruta in rutas


@pytest.mark.parametrize("rgb, yuv", [
    # Negro y blanco: sin croma (U = V = 128).
    ((0, 0, 0), (0.0, 128.0, 128.0)),
    ((255, 255, 255), (255.0, 128.0, 128.0)),
    # Rojo puro: Y = 0.299*255, U = 128 - 0.168736*255, V = 128 + 0.5*255.
    ((255, 0, 0), (76.245, 84.97232, 255.5)),
    # Gris medio.
    ((128, 128, 128), (128.0, 128.0, 128.0)),
])
def test_rgb_to_yuv_valores(client, rgb, yuv):
    """JSON in, JSON out con los valores de las fórmulas de JFIF."""
    r = client.post("/color/rgb-to-yuv",
                    json={"r": rgb[0], "g": rgb[1], "b": rgb[2]})
    assert r.status_code == 200
    datos = r.json()
    assert datos["y"] == pytest.approx(yuv[0])
    assert datos["u"] == pytest.approx(yuv[1])
    assert datos["v"] == pytest.approx(yuv[2])


def test_rgb_to_yuv_rojo_no_se_recorta(client):
    """Decisión R5: V del rojo puro es 255.5 (no cabe en 8 bits) y la API
    lo devuelve tal cual, sin recortar a 255."""
    r = client.post("/color/rgb-to-yuv", json={"r": 255, "g": 0, "b": 0})
    assert r.json()["v"] == 255.5


@pytest.mark.parametrize("cuerpo", [
    {"r": 256, "g": 0, "b": 0},          # fuera de rango
    {"r": -1, "g": 0, "b": 0},           # negativo
    {"r": 10, "g": 20},                  # falta b
    {"r": "rojo", "g": 0, "b": 0},       # no es un número
])
def test_rgb_to_yuv_entrada_invalida_da_422(client, cuerpo):
    """Pydantic valida el JSON antes de llamar a la función -> 422."""
    r = client.post("/color/rgb-to-yuv", json=cuerpo)
    assert r.status_code == 422
