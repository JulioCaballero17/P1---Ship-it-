"""Tests de services.mini_jpeg (el pipeline del ex8 del S1).

Aquí se prueba que las piezas (DCT, zigzag, RLE, PSNR) funcionan juntas;
cada pieza ya tiene sus propios tests. Al final hay un test de regresión
con ``s1/foto.jpeg`` que compara con los números del S1.
"""

import math

import numpy as np
import pytest

from services.mini_jpeg import (MiniJpegResult, compress,
                                crop_to_multiple_of_8, decode_block,
                                encode_block, estimate_size_bytes,
                                load_grayscale)


@pytest.fixture
def imagen_sintetica() -> np.ndarray:
    """Imagen 2D de 37x45 (no múltiplo de 8) con degradado + ruido, para
    que haya detalle que comprimir. Semilla fija = siempre la misma."""
    rng = np.random.default_rng(42)
    filas, columnas = np.mgrid[0:37, 0:45]
    degradado = 3 * filas + 2 * columnas
    return np.clip(degradado + rng.normal(0, 20, size=(37, 45)), 0, 255)


@pytest.mark.parametrize("shape, esperado", [
    ((37, 45), (32, 40)), ((16, 24), (16, 24)), ((8, 15), (8, 8)),
    ((1161, 1138), (1160, 1136)),    # el tamaño de foto.jpeg del S1
])
def test_crop_to_multiple_of_8(shape, esperado):
    """Recorta abajo y a la derecha hasta el múltiplo de 8 anterior."""
    assert crop_to_multiple_of_8(np.zeros(shape)).shape == esperado


def test_encode_decode_bloque_q100(bloque_wikipedia):
    """Con q = 100 la tabla es toda 1: el bloque vuelve casi igual (solo
    pierde el redondeo de los coeficientes, como mucho unos niveles)."""
    pares = encode_block(bloque_wikipedia, 100)
    rec = decode_block(pares, 100)
    assert rec.shape == (8, 8)
    assert np.max(np.abs(rec - bloque_wikipedia)) <= 2


def test_encode_block_q50_ejemplo_wikipedia(bloque_wikipedia):
    """El primer par RLE del bloque de Wikipedia con q = 50 es el DC
    cuantizado, -26, una vez (secuencia del artículo "JPEG")."""
    assert encode_block(bloque_wikipedia, 50)[0] == (-26, 1)


def test_compress_devuelve_resultado(imagen_sintetica):
    """compress devuelve un MiniJpegResult con la reconstrucción del tamaño
    recortado, valores en 0..255, pares entre nº de bloques y 64 por
    bloque, y un PSNR positivo."""
    res = compress(imagen_sintetica, 50)
    assert isinstance(res, MiniJpegResult)
    assert res.reconstruction.shape == (32, 40)
    assert res.reconstruction.min() >= 0
    assert res.reconstruction.max() <= 255
    bloques = (32 // 8) * (40 // 8)
    assert bloques <= res.rle_pairs <= 64 * bloques
    assert res.psnr > 0


def test_imagen_plana_128_es_perfecta():
    """Una imagen toda a 128 da DCT = 0: un par por bloque y
    reconstrucción perfecta (PSNR infinito)."""
    res = compress(np.full((16, 16), 128.0), 10)
    assert res.rle_pairs == 4             # 4 bloques, un (0, 64) cada uno
    assert res.psnr == math.inf


def test_menos_calidad_menos_pares_y_menos_psnr(imagen_sintetica):
    """Al bajar q: menos pares RLE y menos PSNR (la conclusión del ex8)."""
    r90, r50, r10 = (compress(imagen_sintetica, q) for q in [90, 50, 10])
    assert r90.rle_pairs > r50.rle_pairs > r10.rle_pairs
    assert r90.psnr > r50.psnr > r10.psnr


def test_uint8_da_lo_mismo_que_float(imagen_sintetica):
    """Una imagen uint8 da el mismo resultado que en float (se convierte
    dentro, para que el -128 no dé la vuelta)."""
    img_uint8 = imagen_sintetica.astype(np.uint8)
    a = compress(img_uint8, 50)
    b = compress(img_uint8.astype(float), 50)
    assert a.rle_pairs == b.rle_pairs
    np.testing.assert_array_equal(a.reconstruction, b.reconstruction)


@pytest.mark.parametrize("q", [0, 101])
def test_q_invalido(imagen_sintetica, q):
    """q fuera de 1..100 -> ValueError (viene de DCT, arreglo R6)."""
    with pytest.raises(ValueError):
        compress(imagen_sintetica, q)


def test_load_grayscale(tmp_path):
    """load_grayscale devuelve un array 2D de float (pasa RGB a gris)."""
    from PIL import Image
    ruta = tmp_path / "color.png"
    Image.fromarray(np.full((10, 12, 3), 200, dtype=np.uint8)).save(ruta)
    img = load_grayscale(ruta)
    assert img.shape == (10, 12)
    assert img.dtype == float
    assert img[0, 0] == pytest.approx(200)


def test_load_grayscale_desde_bytes():
    """Ejercicio 4: load_grayscale también acepta un objeto tipo archivo
    (BytesIO con los bytes de una subida) y da lo mismo que desde ruta."""
    from io import BytesIO
    from PIL import Image
    buffer = BytesIO()
    Image.fromarray(np.full((10, 12, 3), 200, dtype=np.uint8)).save(
        buffer, format="PNG")
    img = load_grayscale(BytesIO(buffer.getvalue()))
    assert img.shape == (10, 12)
    assert img[0, 0] == pytest.approx(200)


@pytest.mark.parametrize("pares, esperado", [
    (0, 0), (1, 2), (76519, 153038),    # 76519 = foto.jpeg con q = 50
])
def test_estimate_size_bytes(pares, esperado):
    """Estimación del ex8 del S1: 2 bytes por par RLE."""
    assert estimate_size_bytes(pares) == esperado


# Números del ex8 que están en los comentarios de s1/first_seminar.py:
#   mini jpeg quality 90 -> 98970 rle pairs, psnr 58.95
#   mini jpeg quality 50 -> 76594 rle pairs, psnr 46.83
#   mini jpeg quality 10 -> 47986 rle pairs, psnr 36.59
# Ejercicio 9 de la P1: los PSNR siguen siendo esos, pero los pares RLE
# cambian un poco (98971, 76519 y 47885). En el S1 dependían del ruido de
# float de SciPy en los coeficientes que caen justo en x.5; ahora la DCT es
# de numpy y quantize() quita ese ruido antes de redondear, así que el
# resultado ya no depende de la librería (con SciPy + ese mismo arreglo
# salen exactamente estos números). Ver AI_REVIEW.md, P1, R3.
@pytest.mark.parametrize("q, pares_s1, psnr_s1", [
    (90, 98971, 58.95), (50, 76519, 46.83), (10, 47885, 36.59),
])
def test_regresion_foto_s1(foto_s1, q, pares_s1, psnr_s1):
    """Regresión: con s1/foto.jpeg salen los PSNR del S1 y los pares RLE
    deterministas del ejercicio 9 de la P1 (ver el comentario de arriba).
    Pares exactos; PSNR con tolerancia 0.01 dB (en el S1 se apuntó con 2
    decimales). Hace skip si no está la imagen (fixture foto_s1)."""
    res = compress(load_grayscale(foto_s1), q)
    assert res.rle_pairs == pares_s1
    assert res.psnr == pytest.approx(psnr_s1, abs=0.01)
