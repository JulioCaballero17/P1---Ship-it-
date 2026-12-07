"""DCT 2D de bloques 8x8 y cuantización JPEG. Ejercicio 6 del S1.

Fuentes:
    - DCT/IDCT tipo II ortonormal de SciPy (``norm="ortho"``):
      https://docs.scipy.org/doc/scipy/reference/generated/scipy.fft.dctn.html
    - Tabla de cuantización de luminancia: ITU-T T.81, anexo K, tabla K.1:
      https://www.w3.org/Graphics/JPEG/itu-t81.pdf
    - Escala por calidad (fórmula del IJG / libjpeg, ``jpeg_quality_scaling``):
      https://github.com/libjpeg-turbo/libjpeg-turbo/blob/main/jcparam.c
"""

import numpy as np
from scipy.fft import dctn, idctn


class DCT:
    """DCT 8x8 con centrado en -128 y cuantización por calidad ``q``.

    ``dct`` e ``idct`` no usan estado, así que son ``@staticmethod``.
    ``quantize`` y ``dequantize`` sí usan la tabla de la clase
    (``self.tabla``), así que reciben ``self``.
    """

    # Tabla de luminancia de JPEG (T.81, tabla K.1). Se queda con el nombre
    # del S1 ("tabla"), como decidimos en AI_REVIEW.md (R10).
    tabla = np.array([[16, 11, 10, 16, 24, 40, 51, 61],
                      [12, 12, 14, 19, 26, 58, 60, 55],
                      [14, 13, 16, 24, 40, 57, 69, 56],
                      [14, 17, 22, 29, 51, 87, 80, 62],
                      [18, 22, 37, 56, 68, 109, 103, 77],
                      [24, 35, 55, 64, 81, 104, 113, 92],
                      [49, 64, 78, 87, 103, 121, 120, 101],
                      [72, 92, 95, 98, 112, 100, 103, 99]])

    @staticmethod
    def dct(b: np.ndarray) -> np.ndarray:
        """DCT 2D ortonormal de un bloque, restando antes 128 (como JPEG).

        Args:
            b: Bloque de píxeles (normalmente 8x8, valores 0..255). Puede
                ser de cualquier tipo numérico, también ``uint8``.

        Returns:
            Coeficientes DCT en float (mismo tamaño que el bloque).
        """
        # Arreglo R7: pasamos a float ANTES de restar 128. Con uint8,
        # "b - 128" da la vuelta (52 - 128 = 180 en uint8) y el DC salía
        # +1526 en vez de -415 en el ejemplo de Wikipedia.
        # -128 centra los valores en 0, como hace JPEG.
        return dctn(np.asarray(b, dtype=float) - 128, norm="ortho")

    @staticmethod
    def idct(f: np.ndarray) -> np.ndarray:
        """IDCT 2D ortonormal, sumando 128 y redondeando a enteros.

        Args:
            f: Coeficientes DCT.

        Returns:
            Bloque reconstruido (float con valores enteros, sin recortar a
            0..255; eso lo hace quien llama, como en el ex8).
        """
        return np.round(idctn(f, norm="ortho") + 128)

    def _tabla_escalada(self, q: float) -> np.ndarray:
        """Tabla de cuantización escalada según la calidad ``q`` (1..100).

        En el S1 este cálculo estaba copiado en ``quantize`` y
        ``dequantize``. Ahora está en un solo sitio (R10, parte aceptada),
        para que la validación de ``q`` sea igual en los dos.

        Args:
            q: Calidad entre 1 y 100 (100 = mejor calidad).

        Returns:
            Tabla 8x8 escalada, con todos los valores >= 1.

        Raises:
            ValueError: Si ``q`` no está entre 1 y 100 (arreglo R6: antes
                ``q = 0`` daba ``ZeroDivisionError``, ``q = 101`` se portaba
                como 100 sin avisar y ``q < 0`` daba escalas negativas).
        """
        if not 1 <= q <= 100:
            raise ValueError(f"la calidad q tiene que estar entre 1 y 100, "
                             f"no {q}")
        # Fórmula del IJG. Para q < 50 se usa "5000 / q" (división real),
        # exactamente como en el S1. libjpeg usa "5000 // q" (entera), que
        # era la sugerencia R8a de AI_REVIEW.md; NO se aplica para que los
        # números sean idénticos a los del S1 (para q = 10, 50 y 90 da
        # igual, pero para otros q < 50 podría cambiar algún valor).
        if q < 50:
            escala = 5000 / q
        else:
            escala = 200 - 2 * q
        # +50 y floor(... / 100) = redondear al entero más cercano.
        t = np.floor((self.tabla * escala + 50) / 100)
        # Ningún paso puede ser 0 (dividiríamos entre 0): mínimo 1.
        t[t < 1] = 1
        return t

    def quantize(self, f: np.ndarray, q: float) -> np.ndarray:
        """Cuantiza coeficientes DCT: divide por la tabla escalada y redondea.

        Args:
            f: Coeficientes DCT de un bloque 8x8.
            q: Calidad entre 1 y 100.

        Returns:
            Coeficientes cuantizados (float con valores enteros).

        Raises:
            ValueError: Si ``q`` no está entre 1 y 100.
        """
        # np.round redondea "al par" en los empates exactos (x.5); se queda
        # así a propósito (R9 rechazada en AI_REVIEW.md).
        return np.round(f / self._tabla_escalada(q))

    def dequantize(self, f: np.ndarray, q: float) -> np.ndarray:
        """Deshace la cuantización: multiplica por la tabla escalada.

        Args:
            f: Coeficientes cuantizados de un bloque 8x8.
            q: La misma calidad que se usó al cuantizar (1..100).

        Returns:
            Coeficientes DCT aproximados.

        Raises:
            ValueError: Si ``q`` no está entre 1 y 100.
        """
        return f * self._tabla_escalada(q)
