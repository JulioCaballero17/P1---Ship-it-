"""Mini-JPEG en escala de grises: el pipeline del ex8 del S1 como funciones.

Pipeline por cada bloque 8x8 (igual que en el S1)::

    codificar:   DCT -> cuantizar(q) -> zigzag -> RLE
    decodificar: RLE inverso -> zigzag inverso -> descuantizar(q) -> IDCT

Al final se recorta a 0..255 y se calcula el PSNR contra la original.

Este módulo no implementa nada nuevo: solo une las piezas de los otros
módulos de ``services`` (por eso las importa). Así cada pieza se puede
probar por separado y aquí solo se prueba que el conjunto funciona.

La comparación con ffmpeg del ex8 NO está aquí: era un experimento del S1
que escribe archivos y depende del encoder de ffmpeg instalado. Se queda en
``s1/first_seminar.py`` como referencia.

Fuentes:
    - Abrir y convertir a gris con Pillow (modo "L"); ``Image.open``
      acepta una ruta o un objeto tipo archivo:
      https://pillow.readthedocs.io/en/stable/reference/Image.html#PIL.Image.open
    - ``dataclasses``: https://docs.python.org/3/library/dataclasses.html
"""

from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

import numpy as np
from PIL import Image

from services.dct import DCT
from services.metrics import psnr
from services.rle import inverse_rle, rle
from services.zigzag import inverse_zigzag, zigzag


# Bytes que contamos por cada par RLE (valor, veces): 2 números y 1 byte
# por número, como en el comentario del ex8 del S1 ("each pair is at least
# 2 numbers"). Solo sirve para estimar un orden de magnitud.
BYTES_POR_PAR_RLE = 2


@dataclass(frozen=True)
class MiniJpegResult:
    """Resultado de comprimir una imagen con :func:`compress`.

    Attributes:
        reconstruction: Imagen reconstruida (float, valores 0..255), del
            tamaño de la imagen recortada a múltiplo de 8.
        rle_pairs: Número total de pares RLE de todos los bloques (lo que
            en el S1 llamábamos ``simbolos``).
        psnr: PSNR en dB entre la imagen recortada y la reconstrucción.
    """

    reconstruction: np.ndarray
    rle_pairs: int
    psnr: float


def load_grayscale(path: str | Path | BinaryIO) -> np.ndarray:
    """Abre una imagen, la pasa a escala de grises y la devuelve en float.

    Args:
        path: Ruta de la imagen (cualquier formato que lea Pillow) o un
            objeto tipo archivo abierto en binario, por ejemplo
            ``io.BytesIO(datos)`` con los bytes de una subida (ejercicio 4:
            ``POST /jpeg/encode``). ``Image.open`` ya aceptaba las dos
            cosas; solo se ha ampliado el type hint, el comportamiento es
            el mismo.

    Returns:
        Array 2D de float con valores 0..255. Float porque con uint8 el
        "-128" de la DCT lo rompe todo (comentario del S1).
    """
    with Image.open(path) as img:
        return np.array(img.convert("L")).astype(float)


def crop_to_multiple_of_8(img: np.ndarray) -> np.ndarray:
    """Recorta los bordes de abajo y de la derecha para que alto y ancho
    sean múltiplos de 8 (igual que en el S1).

    Args:
        img: Imagen 2D.

    Returns:
        La imagen recortada (una vista del mismo array, sin copiar).
    """
    alto = img.shape[0] - img.shape[0] % 8
    ancho = img.shape[1] - img.shape[1] % 8
    return img[:alto, :ancho]


def encode_block(bloque: np.ndarray, q: float,
                 dct: DCT | None = None) -> list[tuple[int, int]]:
    """Codifica un bloque 8x8: DCT -> cuantización -> zigzag -> RLE.

    Args:
        bloque: Bloque 8x8 de píxeles (0..255).
        q: Calidad entre 1 y 100.
        dct: Objeto :class:`DCT` a reutilizar (si es ``None`` se crea uno).

    Returns:
        Lista de pares RLE ``(valor, veces)`` del bloque.

    Raises:
        ValueError: Si ``q`` no está entre 1 y 100.
    """
    d = dct if dct is not None else DCT()
    f = d.dct(bloque)
    fq = d.quantize(f, q)
    # .astype(int).tolist(): el zigzag y el RLE trabajan con listas de
    # enteros de Python (como en el S1).
    z = zigzag(fq.astype(int).tolist())
    return rle(z)


def decode_block(pares: list[tuple[int, int]], q: float,
                 dct: DCT | None = None) -> np.ndarray:
    """Decodifica un bloque: RLE inverso -> zigzag inverso -> descuantización
    -> IDCT.

    Args:
        pares: Pares RLE de un bloque (lo que devuelve :func:`encode_block`).
        q: La misma calidad que al codificar.
        dct: Objeto :class:`DCT` a reutilizar (si es ``None`` se crea uno).

    Returns:
        Bloque 8x8 reconstruido (float, sin recortar a 0..255).

    Raises:
        ValueError: Si ``q`` no está entre 1 y 100.
    """
    d = dct if dct is not None else DCT()
    z = inverse_rle(pares)
    fq = np.array(inverse_zigzag(z))
    f = d.dequantize(fq, q)
    return d.idct(f)


def compress(img: np.ndarray, q: float) -> MiniJpegResult:
    """Comprime y descomprime una imagen en gris con el mini-JPEG del ex8.

    Args:
        img: Imagen 2D en escala de grises (0..255), de cualquier tamaño y
            tipo numérico. Se pasa a float y se recorta a múltiplo de 8.
        q: Calidad entre 1 y 100.

    Returns:
        Un :class:`MiniJpegResult` con la reconstrucción, el número de
        pares RLE y el PSNR.

    Raises:
        ValueError: Si ``q`` no está entre 1 y 100.
    """
    # float para que el -128 no dé la vuelta, y recorte a múltiplo de 8.
    img = crop_to_multiple_of_8(np.asarray(img, dtype=float))
    alto, ancho = img.shape
    d = DCT()
    simbolos = 0
    rec = np.zeros((alto, ancho))
    # Recorremos la imagen de 8 en 8 (bloque a bloque).
    for i in range(0, alto, 8):
        for j in range(0, ancho, 8):
            pares = encode_block(img[i:i + 8, j:j + 8], q, d)
            simbolos = simbolos + len(pares)
            rec[i:i + 8, j:j + 8] = decode_block(pares, q, d)
    # Valores fuera de 0..255 no son píxeles válidos.
    rec = np.clip(rec, 0, 255)
    return MiniJpegResult(reconstruction=rec, rle_pairs=simbolos,
                          psnr=psnr(img, rec))


def estimate_size_bytes(rle_pairs: int) -> int:
    """Estima el tamaño en bytes del mini-JPEG a partir de los pares RLE.

    Es ``rle_pairs * BYTES_POR_PAR_RLE`` (2 bytes por par), la misma cuenta
    que el comentario del ex8 del S1. NO es el tamaño de un archivo JPEG
    real: el mini-JPEG no tiene codificación Huffman (que gastaría menos
    bytes en los valores frecuentes), ni cabeceras, ni tablas, ni escribe
    bytes; un valor grande tampoco cabría en 1 byte. Sirve para comparar
    calidades entre sí, no con el tamaño de un ``.jpg``.

    Args:
        rle_pairs: Número total de pares RLE (``MiniJpegResult.rle_pairs``).

    Returns:
        El tamaño estimado en bytes.
    """
    return rle_pairs * BYTES_POR_PAR_RLE
