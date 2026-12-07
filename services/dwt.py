"""Transformada wavelet discreta 2D (DWT) con PyWavelets. Ejercicio 9 del S1.

Es la base de JPEG 2000: en vez de bloques 8x8 con DCT, la imagen entera se
separa en 4 subbandas (LL = aproximación, LH/HL/HH = detalles).

Fuentes:
    - ``pywt.dwt2`` / ``pywt.idwt2``:
      https://pywavelets.readthedocs.io/en/latest/ref/2d-dwt-and-idwt.html
    - Wavelet de Haar: https://en.wikipedia.org/wiki/Haar_wavelet
"""

from pathlib import Path

import numpy as np
import pywt
from PIL import Image


class DWT:
    """DWT 2D de un nivel con la wavelet que se elija (Haar por defecto).

    Usa ``self`` porque guarda estado: el nombre de la wavelet.
    """

    def __init__(self, wavelet: str = "haar") -> None:
        """Crea el transformador.

        Args:
            wavelet: Nombre de la wavelet de pywt ("haar" es la más simple).
        """
        self.wavelet = wavelet

    def encode(self, img: np.ndarray) -> tuple[np.ndarray, np.ndarray,
                                               np.ndarray, np.ndarray]:
        """Separa la imagen en sus 4 subbandas.

        Args:
            img: Imagen 2D.

        Returns:
            ``(LL, LH, HL, HH)``. Cada subbanda mide la mitad (redondeando
            hacia arriba si el tamaño es impar).
        """
        LL, (LH, HL, HH) = pywt.dwt2(img.astype(float), self.wavelet)
        return LL, LH, HL, HH

    def decode(self, LL: np.ndarray, LH: np.ndarray, HL: np.ndarray,
               HH: np.ndarray) -> np.ndarray:
        """Reconstruye la imagen a partir de las 4 subbandas.

        Si la imagen original tenía un tamaño impar, el resultado tiene una
        fila/columna de más: hay que recortarlo fuera (decisión R18).

        Args:
            LL: Aproximación.
            LH: Detalle (primera banda de detalle de pywt).
            HL: Detalle (segunda banda de detalle de pywt).
            HH: Detalle diagonal.

        Returns:
            La imagen reconstruida.
        """
        return pywt.idwt2((LL, (LH, HL, HH)), self.wavelet)

    def show_subbands(self, LL: np.ndarray, LH: np.ndarray, HL: np.ndarray,
                      HH: np.ndarray, salida: str | Path) -> None:
        """Guarda una imagen con las 4 subbandas en cuadrícula 2x2.

        Arriba LL | LH, abajo HL | HH. Cada subbanda se normaliza a 0..255
        para que se vea (de los detalles se usa el valor absoluto).

        Args:
            LL: Aproximación.
            LH: Detalle.
            HL: Detalle.
            HH: Detalle diagonal.
            salida: Ruta del archivo de imagen a guardar (p. ej. ``.png``).
        """

        def escalar(x: np.ndarray) -> np.ndarray:
            # Arreglo R17: si la banda es toda 0 (imagen plana), x.max() es
            # 0 y "0 / 0" daba NaN y avisos. En ese caso la banda es negra.
            if x.max() == 0:
                return np.zeros(x.shape, dtype=np.uint8)
            return (x / x.max() * 255).astype(np.uint8)

        def normalizar(x: np.ndarray) -> np.ndarray:
            # Los detalles pueden ser negativos: usamos el valor absoluto.
            return escalar(np.abs(x))

        ll = escalar(LL)    # LL como en el S1: sin valor absoluto
        arriba = np.hstack([ll, normalizar(LH)])
        abajo = np.hstack([normalizar(HL), normalizar(HH)])
        Image.fromarray(np.vstack([arriba, abajo])).save(salida)
