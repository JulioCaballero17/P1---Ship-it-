"""Recorrido en zigzag de un bloque 8x8 y su inverso. Ejercicio 5 del S1.

Es el mismo algoritmo del S1: recorremos las 15 diagonales ``s = i + j``
(de 0 a 14); en las pares subimos (i baja) y en las impares bajamos (i sube).
El recorrido se calcula una vez (``POSICIONES``) y lo usan las dos funciones.

¿Por qué este orden? Va de frecuencias bajas a altas, así que después de
cuantizar todos los ceros (altas frecuencias) quedan juntos al final y el
RLE los comprime muy bien.

Fuente del orden estándar (para comprobarlo en los tests): ITU-T T.81,
figura A.6, y ``jpeg_natural_order`` de libjpeg:
https://github.com/libjpeg-turbo/libjpeg-turbo/blob/main/jutils.c
"""

from collections.abc import Sequence
from typing import Any


def _posiciones() -> list[tuple[int, int]]:
    """Las 64 posiciones ``(i, j)`` de un bloque 8x8 en orden zigzag."""
    posiciones = []
    for s in range(15):                  # 15 diagonales: s = i + j = 0..14
        # Las filas de esta diagonal que caen dentro de la matriz.
        filas = range(max(0, s - 7), min(s, 7) + 1)
        if s % 2 == 0:                   # diagonal par: subiendo
            filas = reversed(filas)
        posiciones += [(i, s - i) for i in filas]
    return posiciones


# El recorrido es siempre el mismo: se calcula una sola vez.
POSICIONES = _posiciones()


def zigzag(m: Sequence[Sequence[Any]]) -> list[Any]:
    """Recorre una matriz 8x8 en zigzag y devuelve los 64 valores en lista.

    Args:
        m: Matriz 8x8 indexable como ``m[i][j]`` (lista de listas o array
            de numpy).

    Returns:
        Lista con los 64 valores en orden zigzag.
    """
    return [m[i][j] for i, j in POSICIONES]


def inverse_zigzag(lista: Sequence[Any]) -> list[list[Any]]:
    """Reconstruye la matriz 8x8 a partir de los 64 valores en zigzag.

    Hace exactamente el mismo recorrido que :func:`zigzag`, pero en vez de
    leer ``m[i][j]`` lo escribe con el siguiente valor de la lista.

    Args:
        lista: Los 64 valores en orden zigzag.

    Returns:
        Matriz 8x8 como lista de listas.
    """
    m = [[0] * 8 for _ in range(8)]   # matriz 8x8 vacía (llena de ceros)
    for k, (i, j) in enumerate(POSICIONES):
        m[i][j] = lista[k]
    return m
