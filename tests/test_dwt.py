"""Tests de services.dwt (DWT con PyWavelets, ex9 del S1).

Fuentes:
    - https://pywavelets.readthedocs.io/en/latest/ref/2d-dwt-and-idwt.html
    - Haar: https://en.wikipedia.org/wiki/Haar_wavelet
"""

import warnings

import numpy as np
import pytest
from PIL import Image

from services.dwt import DWT


@pytest.fixture
def imagen() -> np.ndarray:
    """Imagen aleatoria 0..255 de 20x30 (semilla fija)."""
    return np.random.default_rng(0).integers(0, 256, size=(20, 30))


def test_wavelet_por_defecto_es_haar():
    """Por defecto se usa Haar (la del S1)."""
    assert DWT().wavelet == "haar"


def test_subbandas_miden_la_mitad(imagen):
    """Cada subbanda mide la mitad de la imagen."""
    for banda in DWT().encode(imagen):
        assert banda.shape == (10, 15)


def test_tamano_impar_redondea_hacia_arriba():
    """Con tamaño impar pywt redondea hacia arriba (comentario del ex9:
    1161 -> 581)."""
    LL, LH, HL, HH = DWT().encode(np.zeros((1161, 1137)))
    assert LL.shape == (581, 569)


@pytest.mark.parametrize("shape", [(20, 30), (21, 31), (8, 8)])
@pytest.mark.parametrize("wavelet", ["haar", "db2"])
def test_round_trip_perfecto(shape, wavelet):
    """decode(encode(img)) == img (error de coma flotante ~1e-13). Con
    tamaños impares se recorta fuera, como en el S1 (R18)."""
    img = np.random.default_rng(1).integers(0, 256, size=shape)
    w = DWT(wavelet)
    rec = w.decode(*w.encode(img))[:shape[0], :shape[1]]
    np.testing.assert_allclose(rec, img, atol=1e-9)


def test_haar_2x2_a_mano():
    """Haar 2D de un bloque [[a, b], [c, d]] calculado a mano:
    LL = (a+b+c+d)/2 y los 3 detalles valen |a+b-c-d|/2, |a-b+c-d|/2 y
    |a-b-c+d|/2 (review T66: solo magnitudes, porque el signo y qué banda
    se llama LH o HL dependen del convenio de pywt)."""
    a, b, c, d = 10.0, 20.0, 30.0, 60.0
    LL, LH, HL, HH = DWT().encode(np.array([[a, b], [c, d]]))
    assert LL[0, 0] == pytest.approx((a + b + c + d) / 2)
    magnitudes = sorted(abs(x[0, 0]) for x in (LH, HL, HH))
    esperadas = sorted([abs(a + b - c - d) / 2, abs(a - b + c - d) / 2,
                        abs(a - b - c + d) / 2])
    assert magnitudes == pytest.approx(esperadas)


def test_show_subbands_guarda_la_imagen(imagen, tmp_path):
    """show_subbands guarda una imagen 2x2 de subbandas (doble de cada
    banda en alto y ancho) en la ruta que le pasamos."""
    w = DWT()
    salida = tmp_path / "subbandas.png"
    w.show_subbands(*w.encode(imagen), salida)
    with Image.open(salida) as img:
        assert img.size == (30, 20)    # (ancho, alto) = 2*15, 2*10


def test_show_subbands_imagen_plana(tmp_path):
    """Regresión R17 (antes xfail T70): con una imagen plana los detalles
    son 0 y "0/0" daba NaN y RuntimeWarnings. Ahora no hay avisos y los
    detalles salen negros."""
    w = DWT()
    salida = tmp_path / "plana.png"
    with warnings.catch_warnings():
        warnings.simplefilter("error")   # cualquier aviso = fallo
        w.show_subbands(*w.encode(np.full((8, 8), 100)), salida)
    pixeles = np.array(Image.open(salida))
    assert pixeles[:4, :4].max() == 255     # LL: plano -> todo 255
    assert pixeles[:4, 4:].max() == 0       # detalle de arriba: negro
    assert pixeles[4:, :].max() == 0        # detalles de abajo: negro
