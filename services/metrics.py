"""Métricas de calidad de imagen: MSE y PSNR. Usadas en el ex8 del S1.

En el S1 el PSNR se calculaba "a mano" dos veces dentro del script del ex8
(para el mini-JPEG y para ffmpeg). Aquí está en un solo sitio para que lo
use ``mini_jpeg`` y, más adelante, la API.

Fuentes:
    - https://en.wikipedia.org/wiki/Peak_signal-to-noise_ratio
    - https://en.wikipedia.org/wiki/Mean_squared_error
"""

import math

import numpy as np


def mse(original: np.ndarray, reconstruida: np.ndarray) -> float:
    """Error cuadrático medio entre dos imágenes del mismo tamaño.

    Args:
        original: Imagen de referencia.
        reconstruida: Imagen a comparar (mismo shape que ``original``).

    Returns:
        La media de ``(original - reconstruida) ** 2``.

    Raises:
        ValueError: Si los shapes no coinciden (arreglo R15: si no, numpy
            hace "broadcasting" y devuelve un número que no significa nada).
    """
    # Pasamos a float para que la resta no dé la vuelta con uint8.
    a = np.asarray(original, dtype=float)
    b = np.asarray(reconstruida, dtype=float)
    if a.shape != b.shape:
        raise ValueError(f"las imágenes tienen tamaños distintos: "
                         f"{a.shape} y {b.shape}")
    return float(np.mean((a - b) ** 2))


def psnr(original: np.ndarray, reconstruida: np.ndarray) -> float:
    """PSNR en dB entre dos imágenes de 8 bits: ``10 * log10(255² / MSE)``.

    Args:
        original: Imagen de referencia.
        reconstruida: Imagen a comparar (mismo shape que ``original``).

    Returns:
        El PSNR en decibelios. Si las imágenes son idénticas (MSE = 0)
        devuelve ``math.inf`` (arreglo R15: antes era una división entre 0).

    Raises:
        ValueError: Si los shapes no coinciden.
    """
    error = mse(original, reconstruida)
    if error == 0:
        return math.inf    # imágenes idénticas: PSNR infinito
    # 255 = valor máximo de un píxel de 8 bits.
    return 10 * math.log10(255**2 / error)
