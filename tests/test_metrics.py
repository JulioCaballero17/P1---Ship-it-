"""Tests de services.metrics (MSE y PSNR).

Valores esperados calculados a mano con la definición:
PSNR = 10 * log10(255² / MSE)
Fuente: https://en.wikipedia.org/wiki/Peak_signal-to-noise_ratio
"""

import math
import warnings

import numpy as np
import pytest

from services.metrics import mse, psnr


def test_mse_a_mano():
    """[0, 0, 0, 0] vs [1, 1, 1, 3]: (1 + 1 + 1 + 9) / 4 = 3."""
    assert mse(np.zeros(4), np.array([1, 1, 1, 3])) == pytest.approx(3.0)


def test_psnr_error_de_un_nivel():
    """Si todos los píxeles difieren en 1, MSE = 1 y
    PSNR = 10*log10(255²) = 20*log10(255) ≈ 48.13 dB."""
    a = np.full((8, 8), 100)
    b = a + 1
    assert psnr(a, b) == pytest.approx(20 * math.log10(255))
    assert psnr(a, b) == pytest.approx(48.1308, abs=1e-4)


def test_psnr_es_simetrico():
    """psnr(a, b) == psnr(b, a) (el error se eleva al cuadrado)."""
    rng = np.random.default_rng(0)
    a = rng.integers(0, 256, size=(16, 16))
    b = rng.integers(0, 256, size=(16, 16))
    assert psnr(a, b) == pytest.approx(psnr(b, a))


def test_psnr_imagenes_identicas_es_infinito():
    """Regresión R15: con MSE = 0 devuelve inf y sin avisos de división
    entre 0 (convertimos los avisos en errores para comprobarlo)."""
    a = np.full((4, 4), 77)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert psnr(a, a.copy()) == math.inf


def test_shapes_distintos_dan_value_error():
    """Regresión R15 (antes xfail T60): (4, 4) vs (1, 4) ya no hace
    broadcasting en silencio, lanza ValueError."""
    with pytest.raises(ValueError):
        psnr(np.zeros((4, 4)), np.zeros((1, 4)))
    with pytest.raises(ValueError):
        mse(np.zeros((4, 4)), np.zeros((1, 4)))


def test_uint8_no_da_la_vuelta():
    """Con uint8, 0 - 1 daría 255; se pasa a float antes de restar."""
    a = np.zeros((2, 2), dtype=np.uint8)
    b = np.ones((2, 2), dtype=np.uint8)
    assert mse(a, b) == pytest.approx(1.0)


def test_mas_error_menos_psnr():
    """Más ruido -> menos PSNR."""
    a = np.full((8, 8), 100.0)
    assert psnr(a, a + 1) > psnr(a, a + 5) > psnr(a, a + 20)
