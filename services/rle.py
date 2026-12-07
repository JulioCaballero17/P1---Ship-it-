"""Run-length encoding (RLE) y su inverso. Ejercicio 7 del S1.

En vez de repetir un valor, guardamos pares ``(valor, veces)``. Funciona muy
bien después del zigzag y la cuantización, porque los ceros del final del
bloque quedan todos seguidos y se convierten en un solo par.

Mismo algoritmo que en el S1, sin cambios.

Fuente: https://en.wikipedia.org/wiki/Run-length_encoding
"""

from collections.abc import Sequence
from typing import Any


def rle(lista: Sequence[Any]) -> list[tuple[Any, int]]:
    """Codifica una lista en pares ``(valor, veces)``.

    Args:
        lista: Lista de valores (no vacía, como en el S1).

    Returns:
        Lista de pares ``(valor, número de repeticiones seguidas)``.
    """
    res = []
    actual = lista[0]          # valor de la racha actual
    cont = 1                   # cuántas veces lo llevamos visto
    for i in range(1, len(lista)):
        if lista[i] == actual:
            cont = cont + 1    # sigue la misma racha
        else:
            res.append((actual, cont))   # se acaba la racha: la guardamos
            actual = lista[i]
            cont = 1
    # La última racha no se guarda dentro del bucle: ¡importante!
    res.append((actual, cont))
    return res


def inverse_rle(res: Sequence[tuple[Any, int]]) -> list[Any]:
    """Decodifica pares ``(valor, veces)`` a la lista original.

    Args:
        res: Lista de pares ``(valor, veces)`` como la que da :func:`rle`.

    Returns:
        La lista con cada valor repetido ``veces`` veces.
    """
    lista = []
    for par in res:
        for i in range(par[1]):
            lista.append(par[0])
    return lista
