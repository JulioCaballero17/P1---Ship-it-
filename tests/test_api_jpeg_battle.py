"""Tests de POST /jpeg/encode y POST /battle (ex7).

No necesitan ffmpeg: el mini-JPEG y la batalla se hacen en la propia API
(numpy y Pillow), así que corren igual en local y dentro de Docker.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - https://www.python-httpx.org/quickstart/#sending-multipart-file-uploads
"""

import numpy as np
import pytest
from PIL import Image

from tests.helpers import imagen_a_bytes


@pytest.fixture
def png_gris_plano() -> bytes:
    """PNG en gris de 32x32 todo a 128: el mini-JPEG lo reconstruye
    perfecto (solo DC, y 128 - 128 = 0) -> PSNR infinito."""
    return imagen_a_bytes(Image.new("L", (32, 32), 128))


# --- /jpeg/encode ----------------------------------------------------------

def test_jpeg_encode_campos_y_tamano(client, png_color):
    """64x48 ya son múltiplos de 8: no se recorta. Devuelve todos los
    campos y estimated_size_bytes = rle_pairs * 2."""
    r = client.post("/jpeg/encode",
                    files={"file": ("foto.png", png_color, "image/png")},
                    data={"q": 50})
    assert r.status_code == 200
    datos = r.json()
    assert datos["quality"] == 50
    assert (datos["width"], datos["height"]) == (64, 48)
    assert datos["estimated_size_bytes"] == datos["rle_pairs"] * 2
    assert datos["psnr_db"] > 20


def test_jpeg_encode_q_por_defecto_es_50(client, png_color):
    """Sin q, se usa 50."""
    r = client.post("/jpeg/encode",
                    files={"file": ("foto.png", png_color, "image/png")})
    assert r.json()["quality"] == 50


def test_jpeg_encode_recorta_a_multiplo_de_8(client):
    """Una imagen de 20x13 se recorta a 16x8."""
    img = Image.new("L", (20, 13), 90)
    r = client.post("/jpeg/encode",
                    files={"file": ("x.png", imagen_a_bytes(img),
                                    "image/png")})
    assert (r.json()["width"], r.json()["height"]) == (16, 8)


def test_jpeg_encode_mas_calidad_mas_psnr(client, png_color):
    """q=90 tiene más pares RLE y más PSNR que q=10."""
    def pedir(q):
        return client.post(
            "/jpeg/encode",
            files={"file": ("foto.png", png_color, "image/png")},
            data={"q": q}).json()

    baja, alta = pedir(10), pedir(90)
    assert alta["rle_pairs"] > baja["rle_pairs"]
    assert alta["psnr_db"] > baja["psnr_db"]


def test_jpeg_encode_psnr_infinito_es_null(client, png_gris_plano):
    """Imagen plana a 128 -> reconstrucción perfecta -> PSNR infinito, que
    JSON no puede representar: la API devuelve null."""
    r = client.post("/jpeg/encode",
                    files={"file": ("plana.png", png_gris_plano,
                                    "image/png")},
                    data={"q": 50})
    assert r.status_code == 200
    assert r.json()["psnr_db"] is None


@pytest.mark.parametrize("q", [0, 101, "alta"])
def test_jpeg_encode_q_invalido_da_422(client, png_color, q):
    """q fuera de 1..100 o que no es un número -> 422."""
    r = client.post("/jpeg/encode",
                    files={"file": ("foto.png", png_color, "image/png")},
                    data={"q": q})
    assert r.status_code == 422


def test_jpeg_encode_no_imagen_da_400(client):
    """Texto -> 400."""
    r = client.post("/jpeg/encode",
                    files={"file": ("x.png", b"hola", "image/png")})
    assert r.status_code == 400


def test_jpeg_encode_imagen_menor_de_8x8_da_400(client):
    """Con menos de 8x8 no cabe ni un bloque -> 400."""
    img = Image.new("L", (7, 20), 0)
    r = client.post("/jpeg/encode",
                    files={"file": ("x.png", imagen_a_bytes(img),
                                    "image/png")})
    assert r.status_code == 400


# --- /battle ---------------------------------------------------------------

@pytest.fixture
def png_battle() -> bytes:
    """PNG en gris de 96x96 con degradado y ruido (semilla fija)."""
    y, x = np.mgrid[0:96, 0:96]
    rng = np.random.default_rng(3)
    img = np.clip(x * 2 + y + rng.normal(0, 6, (96, 96)), 0, 255)
    return imagen_a_bytes(Image.fromarray(img.astype(np.uint8)))


def test_battle_respuesta_completa(client, png_battle):
    """200 y el JSON con los dos codecs, las métricas y los ganadores."""
    r = client.post("/battle",
                    files={"file": ("x.png", png_battle, "image/png")},
                    data={"target_bytes": 2000})
    assert r.status_code == 200
    datos = r.json()
    assert datos["target_bytes"] == 2000
    assert (datos["width"], datos["height"]) == (96, 96)
    assert datos["raw_size_bytes"] == 96 * 96
    for codec in ("jpeg", "jpeg2000"):
        c = datos[codec]
        assert set(c) == {"parameter", "size_bytes", "within_target",
                          "psnr_db", "ssim"}
        assert c["within_target"] == (c["size_bytes"] <= 2000)
        assert -1 <= c["ssim"] <= 1
    assert datos["winner_psnr"] in ("jpeg", "jpeg2000", "tie")
    assert datos["winner_ssim"] in ("jpeg", "jpeg2000", "tie")


def test_battle_jpeg2000_gana_a_bitrate_bajo(client, png_battle):
    """A bitrate muy bajo JPEG 2000 gana a JPEG en PSNR."""
    r = client.post("/battle",
                    files={"file": ("x.png", png_battle, "image/png")},
                    data={"target_bytes": 600})
    assert r.json()["winner_psnr"] == "jpeg2000"


def test_battle_sin_perdidas_psnr_null(client, png_battle):
    """Objetivo >= crudo -> JPEG 2000 sin pérdidas -> psnr_db null."""
    r = client.post("/battle",
                    files={"file": ("x.png", png_battle, "image/png")},
                    data={"target_bytes": 96 * 96})
    j2k = r.json()["jpeg2000"]
    assert j2k["parameter"] == "lossless"
    assert j2k["psnr_db"] is None
    assert j2k["ssim"] == pytest.approx(1.0)


@pytest.mark.parametrize("objetivo", [499, 20_000_001, "mucho"])
def test_battle_objetivo_fuera_de_rango_da_422(client, png_battle, objetivo):
    """target_bytes fuera de 500..20 000 000 -> 422."""
    r = client.post("/battle",
                    files={"file": ("x.png", png_battle, "image/png")},
                    data={"target_bytes": objetivo})
    assert r.status_code == 422


def test_battle_no_imagen_da_400(client):
    """Texto -> 400."""
    r = client.post("/battle",
                    files={"file": ("x.png", b"hola", "image/png")},
                    data={"target_bytes": 1000})
    assert r.status_code == 400


def test_battle_imagen_menor_de_16x16_da_400(client):
    """Con menos de 16x16 no tiene sentido el SSIM -> 400."""
    img = Image.new("L", (15, 40), 0)
    r = client.post("/battle",
                    files={"file": ("x.png", imagen_a_bytes(img),
                                    "image/png")},
                    data={"target_bytes": 1000})
    assert r.status_code == 400
