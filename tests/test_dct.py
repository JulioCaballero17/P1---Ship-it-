"""Tests de services.dct (DCT + cuantización, ex6 del S1).

Referencias independientes de nuestro código:
    - Tabla K.1 de ITU-T T.81: https://www.w3.org/Graphics/JPEG/itu-t81.pdf
    - Fórmula de escala del IJG calculada a mano (libjpeg, jcparam.c):
      https://github.com/libjpeg-turbo/libjpeg-turbo/blob/main/jcparam.c
    - Ejemplo resuelto 8x8 del artículo "JPEG" de Wikipedia (DC = -415 y la
      secuencia zigzag de los coeficientes cuantizados):
      https://en.wikipedia.org/wiki/JPEG#Discrete_cosine_transform
    - Teorema de Parseval (la DCT ortonormal conserva la energía):
      https://en.wikipedia.org/wiki/Parseval%27s_theorem
"""

import numpy as np
import pytest

from services.dct import DCT
from services.zigzag import zigzag

# Tabla K.1 de T.81 copiada del estándar (no de services/dct.py).
TABLA_K1 = np.array([[16, 11, 10, 16, 24, 40, 51, 61],
                     [12, 12, 14, 19, 26, 58, 60, 55],
                     [14, 13, 16, 24, 40, 57, 69, 56],
                     [14, 17, 22, 29, 51, 87, 80, 62],
                     [18, 22, 37, 56, 68, 109, 103, 77],
                     [24, 35, 55, 64, 81, 104, 113, 92],
                     [49, 64, 78, 87, 103, 121, 120, 101],
                     [72, 92, 95, 98, 112, 100, 103, 99]])

# Primeros 25 coeficientes cuantizados (q = 50) del ejemplo de Wikipedia,
# en orden zigzag, tal cual aparecen en el artículo.
ZIGZAG_WIKIPEDIA = [-26, -3, 0, -3, -2, -6, 2, -4, 1, -3, 1, 1, 5, 1, 2,
                    -1, 1, -1, 2, 0, 0, 0, 0, 0, -1]


@pytest.fixture
def d() -> DCT:
    """Un objeto DCT nuevo para cada test."""
    return DCT()


def test_tabla_es_la_k1(d):
    """La tabla de la clase es la tabla K.1 de luminancia de T.81."""
    np.testing.assert_array_equal(d.tabla, TABLA_K1)
    # Y se sigue llamando "tabla" (no se renombra, R10).
    assert hasattr(DCT, "tabla")


def test_dc_ejemplo_wikipedia(d, bloque_wikipedia):
    """El DC del ejemplo de Wikipedia es -415 (-415.375 sin redondear)
    (review T21)."""
    f = d.dct(bloque_wikipedia)
    assert f[0, 0] == pytest.approx(-415.375, abs=0.01)


def test_cuantizado_q50_ejemplo_wikipedia(d, bloque_wikipedia):
    """Con q = 50 la tabla escalada es la propia K.1, así que tiene que
    salir la secuencia del ejemplo de Wikipedia (review T21)."""
    fq = d.quantize(d.dct(bloque_wikipedia), 50)
    z = zigzag(fq.astype(int).tolist())
    assert z[:25] == ZIGZAG_WIKIPEDIA


@pytest.mark.parametrize("semilla", [0, 1, 2, 3])
def test_round_trip_sin_cuantizar(d, semilla):
    """IDCT(DCT(b)) == b exactamente para bloques enteros 0..255 (el S1:
    "without quantization we get the same block")."""
    rng = np.random.default_rng(semilla)
    b = rng.integers(0, 256, size=(8, 8))
    np.testing.assert_array_equal(d.idct(d.dct(b)), b)


def test_round_trip_ejemplo_wikipedia(d, bloque_wikipedia):
    """El mismo round-trip con el bloque del ex6 del S1."""
    np.testing.assert_array_equal(d.idct(d.dct(bloque_wikipedia)),
                                  bloque_wikipedia)


def test_parseval(d, bloque_wikipedia):
    """La DCT ortonormal conserva la energía: sum((b-128)²) == sum(F²)."""
    f = d.dct(bloque_wikipedia)
    energia_pixeles = np.sum((bloque_wikipedia - 128.0) ** 2)
    assert np.sum(f ** 2) == pytest.approx(energia_pixeles)


@pytest.mark.parametrize("valor", [0, 128, 200, 255])
def test_bloque_plano_solo_tiene_dc(d, valor):
    """Un bloque plano solo tiene DC = 8 * (valor - 128) y el resto 0
    (con la DCT ortonormal 8x8, DC = media * 8)."""
    f = d.dct(np.full((8, 8), valor))
    assert f[0, 0] == pytest.approx(8 * (valor - 128))
    f[0, 0] = 0
    np.testing.assert_allclose(f, 0, atol=1e-9)


def test_dct_con_uint8(d, bloque_wikipedia):
    """Regresión R7 (antes xfail T26): con uint8, "b - 128" daba la vuelta
    y el DC salía +1526 en vez de -415."""
    f_uint8 = d.dct(bloque_wikipedia.astype(np.uint8))
    f_float = d.dct(bloque_wikipedia.astype(float))
    np.testing.assert_allclose(f_uint8, f_float)


# Escala del IJG calculada a mano para algunas calidades:
#   q = 50  -> escala 100 -> tabla = K.1 tal cual (16, 99)
#   q = 90  -> escala 20  -> floor((16*20 + 50)/100) = 3,
#                            floor((99*20 + 50)/100) = 20
#   q = 10  -> escala 500 -> floor((16*500 + 50)/100) = 80,
#                            floor((99*500 + 50)/100) = 495
#   q = 100 -> escala 0   -> floor(50/100) = 0 -> se sube a 1
#   q = 1   -> escala 5000 -> 16*50 = 800, 99*50 = 4950
@pytest.mark.parametrize("q, esquina_sup_izq, esquina_inf_der", [
    (50, 16, 99), (90, 3, 20), (10, 80, 495), (100, 1, 1), (1, 800, 4950),
])
def test_escala_de_la_tabla(d, q, esquina_sup_izq, esquina_inf_der):
    """dequantize(unos, q) devuelve la tabla escalada (f * t con f = 1);
    comprobamos dos esquinas contra la fórmula del IJG hecha a mano."""
    t = d.dequantize(np.ones((8, 8)), q)
    assert t[0, 0] == esquina_sup_izq
    assert t[7, 7] == esquina_inf_der
    assert t.min() >= 1


@pytest.mark.parametrize("q", [0, -5, 101, 1000])
def test_q_fuera_de_rango_da_value_error(d, bloque_wikipedia, q):
    """Regresión R6 (antes xfail T34): q fuera de 1..100 lanza ValueError
    en quantize y en dequantize (q = 0 daba ZeroDivisionError)."""
    f = d.dct(bloque_wikipedia)
    with pytest.raises(ValueError):
        d.quantize(f, q)
    with pytest.raises(ValueError):
        d.dequantize(f, q)


@pytest.mark.parametrize("q", [1, 100])
def test_q_en_los_limites_es_valido(d, bloque_wikipedia, q):
    """q = 1 y q = 100 son válidos (los límites se incluyen)."""
    f = d.dct(bloque_wikipedia)
    assert d.quantize(f, q).shape == (8, 8)


def test_menos_calidad_mas_ceros(d, bloque_wikipedia):
    """Al bajar la calidad hay menos coeficientes distintos de 0: las altas
    frecuencias se van a 0 (la observación del ex6)."""
    f = d.dct(bloque_wikipedia)
    no_ceros = [np.count_nonzero(d.quantize(f, q)) for q in [90, 50, 10]]
    assert no_ceros[0] >= no_ceros[1] >= no_ceros[2]
    # Con q = 10 la esquina de abajo a la derecha (altas frecuencias) es 0.
    assert not np.any(d.quantize(f, 10)[4:, 4:])


@pytest.mark.parametrize("valor", range(0, 256, 5))
def test_bloque_plano_error_maximo_un_nivel(d, valor):
    """Bloques planos (los únicos con empates exactos x.5, R9): tras
    cuantizar con q = 50 y volver, el error es de 1 nivel como mucho.
    (DC = 8*(v-128), paso 16 -> error de DC <= 8 -> error de píxel <= 1.)
    (review T51)"""
    b = np.full((8, 8), valor)
    rec = d.idct(d.dequantize(d.quantize(d.dct(b), 50), 50))
    assert np.max(np.abs(rec - b)) <= 1


def test_dct_e_idct_son_estaticos():
    """dct e idct no usan estado: se pueden llamar desde la clase."""
    b = np.full((8, 8), 128)
    np.testing.assert_allclose(DCT.dct(b), 0, atol=1e-9)
    np.testing.assert_array_equal(DCT.idct(np.zeros((8, 8))), b)


@pytest.mark.parametrize("ruido", [-1e-12, 0.0, 1e-12])
def test_empate_x5_no_depende_del_ruido_de_float(d, ruido):
    """Ejercicio 9 de la P1: un coeficiente que cae JUSTO en 2.5 pasos de
    la tabla se redondea igual (al par: 2) aunque la DCT lo dé con un poco
    de ruido por arriba o por abajo, como pasaba entre SciPy y numpy."""
    t = d._tabla_escalada(50)
    f = np.zeros((8, 8))
    f[0, 0] = 2.5 * t[0, 0] + ruido
    assert d.quantize(f, 50)[0, 0] == 2


def test_dct_igual_que_la_definicion(d):
    """Ejercicio 9: la DCT con la matriz da lo mismo que la definición de
    la DCT-II ortonormal 2D calculada con dos bucles (Wikipedia), sin
    usar ninguna librería de DCT."""
    rng = np.random.default_rng(5)
    b = rng.integers(0, 256, (8, 8)).astype(float)
    x = b - 128
    n = 8
    esperado = np.zeros((n, n))
    for u in range(n):
        for v in range(n):
            au = np.sqrt(1 / n) if u == 0 else np.sqrt(2 / n)
            av = np.sqrt(1 / n) if v == 0 else np.sqrt(2 / n)
            suma = 0.0
            for i in range(n):
                for j in range(n):
                    suma += (x[i, j]
                             * np.cos(np.pi * (2 * i + 1) * u / (2 * n))
                             * np.cos(np.pi * (2 * j + 1) * v / (2 * n)))
            esperado[u, v] = au * av * suma
    np.testing.assert_allclose(d.dct(b), esperado, atol=1e-9)
