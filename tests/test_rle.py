"""Tests de services.rle (ex7 del S1).

Los valores esperados salen de la definición de RLE (contar rachas a mano)
y de propiedades (round-trip, suma de repeticiones = longitud).
Fuente: https://en.wikipedia.org/wiki/Run-length_encoding
"""

import pytest

from services.dct import DCT
from services.rle import inverse_rle, rle
from services.zigzag import zigzag


# Rachas contadas a mano.
@pytest.mark.parametrize("lista, esperado", [
    # El ejemplo del S1: 5 x3, 2 x1, 0 x5, 1 x1, 0 x2.
    ([5, 5, 5, 2, 0, 0, 0, 0, 0, 1, 0, 0],
     [(5, 3), (2, 1), (0, 5), (1, 1), (0, 2)]),
    ([7], [(7, 1)]),                         # un solo elemento
    ([0] * 64, [(0, 64)]),                   # todo igual (bloque de ceros)
    ([1, 2, 1, 2], [(1, 1), (2, 1), (1, 1), (2, 1)]),   # sin repeticiones
    ([-3, -3, 4], [(-3, 2), (4, 1)]),        # negativos
])
def test_rle_valores_conocidos(lista, esperado):
    """rle da las rachas contadas a mano."""
    assert rle(lista) == esperado


@pytest.mark.parametrize("lista", [
    [5, 5, 5, 2, 0, 0, 0, 0, 0, 1, 0, 0], [7], [0] * 64, [1, 2, 1, 2],
    [9, 9, 1, 1, 1, 9],
])
def test_round_trip(lista):
    """inverse_rle(rle(x)) == x."""
    assert inverse_rle(rle(lista)) == lista


def test_ultima_racha_se_guarda():
    """La última racha también se guarda (el "important!!!" del S1)."""
    assert rle([1, 1, 2, 2, 2])[-1] == (2, 3)


@pytest.mark.parametrize("lista", [
    [5, 5, 5, 2, 0, 0, 0, 0, 0, 1, 0, 0], [3, 3, 3, 3, 1, 3],
])
def test_propiedades(lista):
    """La suma de repeticiones es la longitud y dos pares seguidos nunca
    tienen el mismo valor (las rachas son máximas)."""
    pares = rle(lista)
    assert sum(veces for _, veces in pares) == len(lista)
    for (a, _), (b, _) in zip(pares, pares[1:]):
        assert a != b


def test_inverse_rle_vacio():
    """Caso límite: sin pares, lista vacía."""
    assert inverse_rle([]) == []


@pytest.mark.parametrize("q", [90, 50, 10])
def test_con_bloque_cuantizado(bloque_wikipedia, q):
    """Con el zigzag del bloque cuantizado (como en el S1): menos de 64
    pares, el último par son los ceros del final y el round-trip funciona."""
    d = DCT()
    z = zigzag(d.quantize(d.dct(bloque_wikipedia), q).astype(int).tolist())
    pares = rle(z)
    assert len(pares) < 64
    assert pares[-1][0] == 0
    assert inverse_rle(pares) == z


def test_menos_calidad_menos_pares(bloque_wikipedia):
    """Al bajar la calidad hay más ceros seguidos, así que menos pares."""
    d = DCT()
    f = d.dct(bloque_wikipedia)
    n = [len(rle(zigzag(d.quantize(f, q).astype(int).tolist())))
         for q in [90, 50, 10]]
    assert n[0] > n[1] > n[2]
