"""Tests de services.color (ColorTranslator, ex2 del S1).

Los valores esperados se calculan a mano con las fórmulas JFIF, no se
copian de la salida de nuestro código.
Fuentes:
    - https://en.wikipedia.org/wiki/YCbCr#JPEG_conversion
    - https://www.w3.org/Graphics/JPEG/jfif3.pdf
    - ``pytest.approx``:
      https://docs.pytest.org/en/stable/reference/reference.html#pytest-approx
"""

import numpy as np
import pytest

from services.color import ColorTranslator


# (r, g, b) -> (y, u, v) calculado a mano con las fórmulas JFIF:
#   rojo:   Y = 0.299*255 = 76.245; U = 128 - 0.168736*255 = 84.97232;
#           V = 128 + 0.5*255 = 255.5
#   blanco: los coeficientes de Y suman 1 -> Y = 255; los de U y V suman 0
#           -> U = V = 128
#   negro:  Y = 0, U = V = 128 (solo queda el offset)
#   gris:   igual que el blanco, Y = el propio valor, U = V = 128
@pytest.mark.parametrize("rgb, yuv_esperado", [
    ((255, 0, 0), (76.245, 84.97232, 255.5)),
    ((255, 255, 255), (255.0, 128.0, 128.0)),
    ((0, 0, 0), (0.0, 128.0, 128.0)),
    ((100, 100, 100), (100.0, 128.0, 128.0)),
])
def test_rgb_to_yuv_valores_conocidos(rgb, yuv_esperado):
    """rgb_to_yuv da los valores calculados a mano con JFIF (review T1-T3)."""
    assert ColorTranslator.rgb_to_yuv(*rgb) == pytest.approx(yuv_esperado)


def test_rojo_puro_no_se_recorta():
    """V = 255.5 para el rojo puro: no se recorta a 255 (R5 rechazada)."""
    _, _, v = ColorTranslator.rgb_to_yuv(255, 0, 0)
    assert v == pytest.approx(255.5)


@pytest.mark.parametrize("rgb", [
    (255, 0, 0), (0, 255, 0), (0, 0, 255), (123, 45, 87), (0, 0, 0),
    (255, 255, 255),
])
def test_round_trip_rgb_yuv_rgb(rgb):
    """RGB -> YUV -> RGB vuelve casi igual (error ~1e-5 por los 6 decimales
    de los coeficientes): la respuesta del ex2."""
    y, u, v = ColorTranslator.rgb_to_yuv(*rgb)
    assert ColorTranslator.yuv_to_rgb(y, u, v) == pytest.approx(rgb,
                                                                abs=1e-3)


def test_round_trip_no_es_exacto():
    """El round-trip NO es exacto (ex2: "do you get exactly the same
    values?" -> no). Con el rojo puro la G sale ~3.4e-5, no 0."""
    r, g, b = ColorTranslator.yuv_to_rgb(
        *ColorTranslator.rgb_to_yuv(255, 0, 0))
    assert g != 0
    assert abs(g) < 1e-3


def test_funciona_con_arrays_numpy():
    """Las fórmulas se aplican elemento a elemento a arrays (review T5),
    que es como se convierte un plano de una imagen real."""
    r = np.array([255, 0, 123])
    g = np.array([0, 255, 45])
    b = np.array([0, 0, 87])
    y, u, v = ColorTranslator.rgb_to_yuv(r, g, b)
    assert y.shape == (3,)
    # Cada elemento tiene que coincidir con la conversión de un solo color.
    for k in range(3):
        esperado = ColorTranslator.rgb_to_yuv(int(r[k]), int(g[k]),
                                              int(b[k]))
        assert (y[k], u[k], v[k]) == pytest.approx(esperado)


def test_se_puede_llamar_desde_una_instancia():
    """Regresión R3 (antes xfail T7): sin @staticmethod,
    ColorTranslator().rgb_to_yuv(...) daba TypeError."""
    ct = ColorTranslator()
    assert ct.rgb_to_yuv(0, 0, 0) == pytest.approx((0, 128, 128))
    assert ct.yuv_to_rgb(0, 128, 128) == pytest.approx((0, 0, 0))


def test_la_clase_no_tiene_restos_de_la_demo():
    """Regresión R4: el código de prueba del S1 estaba dentro de la clase
    y dejaba r, g, b, y, u, v como atributos de clase."""
    for nombre in ["r", "g", "b", "y", "u", "v"]:
        assert not hasattr(ColorTranslator, nombre)
