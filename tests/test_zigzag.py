"""Tests de services.zigzag (ex5 del S1).

Referencia independiente: el orden zigzag estándar de JPEG (ITU-T T.81,
figura A.6), que es la tabla ``jpeg_natural_order`` de libjpeg:
https://github.com/libjpeg-turbo/libjpeg-turbo/blob/main/jutils.c
"""

import numpy as np
import pytest

from services.zigzag import inverse_zigzag, zigzag

# Orden zigzag estándar: posición (i*8 + j) del k-ésimo coeficiente.
# Copiado de jpeg_natural_order (libjpeg), NO de nuestra función.
ORDEN_ESTANDAR = [
    0, 1, 8, 16, 9, 2, 3, 10,
    17, 24, 32, 25, 18, 11, 4, 5,
    12, 19, 26, 33, 40, 48, 41, 34,
    27, 20, 13, 6, 7, 14, 21, 28,
    35, 42, 49, 56, 57, 50, 43, 36,
    29, 22, 15, 23, 30, 37, 44, 51,
    58, 59, 52, 45, 38, 31, 39, 46,
    53, 60, 61, 54, 47, 55, 62, 63,
]


@pytest.fixture
def matriz_0_63() -> list[list[int]]:
    """Matriz 8x8 con los números 0..63 (fila a fila), como en el S1: así
    cada valor es su propia posición i*8 + j."""
    return [[i * 8 + j for j in range(8)] for i in range(8)]


def test_orden_estandar_jpeg(matriz_0_63):
    """El zigzag coincide con el orden estándar de T.81 (review T12)."""
    assert zigzag(matriz_0_63) == ORDEN_ESTANDAR


def test_devuelve_64_valores_sin_repetir(matriz_0_63):
    """Salen los 64 valores y cada uno una sola vez."""
    z = zigzag(matriz_0_63)
    assert len(z) == 64
    assert sorted(z) == list(range(64))


def test_inverse_zigzag_del_orden_estandar(matriz_0_63):
    """Si le damos el orden estándar, inverse_zigzag recupera la matriz
    0..63 (review T16)."""
    assert inverse_zigzag(ORDEN_ESTANDAR) == matriz_0_63


@pytest.mark.parametrize("semilla", [0, 1, 2])
def test_round_trip_matriz_aleatoria(semilla):
    """inverse_zigzag(zigzag(m)) == m con matrices aleatorias."""
    rng = np.random.default_rng(semilla)
    m = rng.integers(-1000, 1000, size=(8, 8)).tolist()
    assert inverse_zigzag(zigzag(m)) == m


def test_funciona_con_array_numpy(matriz_0_63):
    """También acepta un array de numpy (se indexa igual, m[i][j])."""
    assert [int(x) for x in zigzag(np.array(matriz_0_63))] == ORDEN_ESTANDAR


def test_bloque_de_ceros():
    """Caso límite: un bloque todo a cero da 64 ceros y vuelve igual."""
    ceros = [[0] * 8 for _ in range(8)]
    assert zigzag(ceros) == [0] * 64
    assert inverse_zigzag([0] * 64) == ceros
