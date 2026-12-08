"""Tests de services.metrics (MSE, PSNR y SSIM).

Valores esperados calculados a mano con la definición:
PSNR = 10 * log10(255² / MSE)
Fuente: https://en.wikipedia.org/wiki/Peak_signal-to-noise_ratio

SSIM (ejercicio 6): propiedades que salen de la fórmula del paper (Wang et
al. 2004), un caso calculado a mano y, si scikit-image está instalado, la
comparación con su implementación (que es la referencia más usada).
Fuente: https://www.cns.nyu.edu/pub/eero/wang03-reprint.pdf
"""

import math
import warnings

import numpy as np
import pytest

from services.metrics import mse, psnr, ssim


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


# --- SSIM (ejercicio 6) ----------------------------------------------------

@pytest.fixture
def ruido() -> np.ndarray:
    """Imagen 64x64 de ruido aleatorio (semilla fija -> siempre la misma)."""
    rng = np.random.default_rng(42)
    return rng.integers(0, 256, size=(64, 64)).astype(float)


def test_ssim_imagen_consigo_misma_es_1(ruido):
    """Con a == b: μa = μb y σab = σa² = σb², así que numerador y
    denominador de la fórmula son iguales en cada píxel -> SSIM = 1."""
    assert ssim(ruido, ruido.copy()) == pytest.approx(1.0)


def test_ssim_a_mano_imagenes_planas():
    """Dos imágenes planas (100 y 110): las varianzas y la covarianza son 0
    y la fórmula se queda en la parte de luminancia:
    (2·100·110 + C1) / (100² + 110² + C1), con C1 = (0.01·255)² = 6.5025.
    -> 22006.5025 / 22106.5025 ≈ 0.995476."""
    a = np.full((16, 16), 100.0)
    b = np.full((16, 16), 110.0)
    c1 = (0.01 * 255) ** 2
    esperado = (2 * 100 * 110 + c1) / (100 ** 2 + 110 ** 2 + c1)
    assert ssim(a, b) == pytest.approx(esperado)
    assert ssim(a, b) == pytest.approx(0.995476, abs=1e-6)


def test_ssim_es_simetrico(ruido):
    """La fórmula es simétrica en a y b -> ssim(a, b) == ssim(b, a)."""
    otra = np.clip(ruido + 30, 0, 255)
    assert ssim(ruido, otra) == pytest.approx(ssim(otra, ruido))


def test_ssim_mas_ruido_menos_ssim():
    """Cuanto más ruido se añade a una imagen suave, más baja el SSIM."""
    x = np.add.outer(np.arange(64), np.arange(64)) * 2.0   # degradado
    rng = np.random.default_rng(0)
    valores = [ssim(x, np.clip(x + rng.normal(0, s, x.shape), 0, 255))
               for s in (2, 10, 40)]
    assert valores[0] > valores[1] > valores[2]


def test_ssim_imagen_invertida_es_negativo(ruido):
    """255 - x tiene la estructura "al revés" (covarianza negativa), así
    que el SSIM es negativo, pero nunca menor que -1."""
    valor = ssim(ruido, 255 - ruido)
    assert -1.0 <= valor < 0


@pytest.mark.parametrize("a, b", [
    (np.zeros((16, 16)), np.zeros((16, 17))),        # shapes distintos
    (np.zeros((16, 16, 3)), np.zeros((16, 16, 3))),  # en color (3D)
    (np.zeros((10, 16)), np.zeros((10, 16))),        # menor que 11x11
])
def test_ssim_entradas_invalidas_dan_value_error(a, b):
    """Shapes distintos, imágenes que no son 2D o más pequeñas que la
    ventana de 11x11 -> ValueError (no un número sin sentido)."""
    with pytest.raises(ValueError):
        ssim(a, b)


def test_ssim_uint8_no_da_la_vuelta():
    """Con uint8, a * a o a - b darían la vuelta; se pasa a float antes."""
    a = np.full((16, 16), 200, dtype=np.uint8)
    b = np.full((16, 16), 10, dtype=np.uint8)
    assert ssim(a, b) == pytest.approx(ssim(a.astype(float),
                                            b.astype(float)))


def test_ssim_igual_que_scikit_image(ruido):
    """Mismo valor que ``skimage.metrics.structural_similarity`` con los
    parámetros del paper. Si scikit-image no está instalado el test hace
    skip: NO es una dependencia del proyecto, solo una referencia externa.
    Fuente: https://scikit-image.org/docs/stable/api/skimage.metrics.html
    """
    metrics = pytest.importorskip("skimage.metrics")
    rng = np.random.default_rng(1)
    otra = np.clip(ruido + rng.normal(0, 25, ruido.shape), 0, 255)
    esperado = metrics.structural_similarity(
        ruido, otra, gaussian_weights=True, sigma=1.5,
        use_sample_covariance=False, data_range=255)
    assert ssim(ruido, otra) == pytest.approx(esperado)
