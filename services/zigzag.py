"""Recorrido en zigzag de un bloque 8x8 y su inverso. Ejercicio 5 del S1.

Es el mismo algoritmo del S1, con los dos bucles: recorremos las 15
diagonales ``s = i + j`` (de 0 a 14); en las pares subimos (i baja) y en las
impares bajamos (i sube). Las posiciones que caen fuera de la matriz 8x8 se
saltan.

¿Por qué este orden? Va de frecuencias bajas a altas, así que después de
cuantizar todos los ceros (altas frecuencias) quedan juntos al final y el
RLE los comprime muy bien.

Fuente del orden estándar (para comprobarlo en los tests): ITU-T T.81,
figura A.6, y ``jpeg_natural_order`` de libjpeg:
https://github.com/libjpeg-turbo/libjpeg-turbo/blob/main/jutils.c
"""

from collections.abc import Sequence
from typing import Any


def zigzag(m: Sequence[Sequence[Any]]) -> list[Any]:
    """Recorre una matriz 8x8 en zigzag y devuelve los 64 valores en lista.

    Args:
        m: Matriz 8x8 indexable como ``m[i][j]`` (lista de listas o array
            de numpy).

    Returns:
        Lista con los 64 valores en orden zigzag.
    """
    lista = []
    for s in range(15):                  # 15 diagonales: s = i + j = 0..14
        if s % 2 == 0:
            for i in range(s, -1, -1):   # diagonal par: subiendo
                j = s - i
                if i < 8 and j < 8:      # saltar posiciones fuera de la matriz
                    lista.append(m[i][j])
        else:
            for i in range(0, s + 1):    # diagonal impar: bajando
                j = s - i
                if i < 8 and j < 8:
                    lista.append(m[i][j])
    return lista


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
    k = 0                             # posición actual dentro de la lista
    for s in range(15):
        if s % 2 == 0:
            for i in range(s, -1, -1):
                j = s - i
                if i < 8 and j < 8:
                    m[i][j] = lista[k]
                    k = k + 1
        else:
            for i in range(0, s + 1):
                j = s - i
                if i < 8 and j < 8:
                    m[i][j] = lista[k]
                    k = k + 1
    return m
