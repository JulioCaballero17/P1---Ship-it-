"""DCT 2D de bloques 8x8 y cuantización JPEG. Ejercicio 6 del S1.

Ejercicio 9 de la P1: la DCT ya no usa ``scipy.fft.dctn``, se calcula con
numpy multiplicando por la matriz de la DCT. SciPy pesaba ~113 MB en la
imagen Docker y solo la usábamos aquí y en el SSIM (ver AI_REVIEW.md, P1,
sugerencia R3). El resultado es el mismo (DCT-II ortonormal) y lo
comprueban los tests con el ejemplo de Wikipedia.

Fuentes:
    - DCT-II ortonormal y su matriz (es la que usaba SciPy con
      ``norm="ortho"``):
      https://en.wikipedia.org/wiki/Discrete_cosine_transform#DCT-II
      https://docs.scipy.org/doc/scipy/reference/generated/scipy.fft.dct.html
    - Tabla de cuantización de luminancia: ITU-T T.81, anexo K, tabla K.1:
      https://www.w3.org/Graphics/JPEG/itu-t81.pdf
    - Escala por calidad (fórmula del IJG / libjpeg, ``jpeg_quality_scaling``):
      https://github.com/libjpeg-turbo/libjpeg-turbo/blob/main/jcparam.c
"""

from functools import lru_cache

import numpy as np


@lru_cache(maxsize=None)
def _matriz_dct(n: int) -> np.ndarray:
    """Matriz C (n x n) de la DCT-II ortonormal.

    Cada fila k es un coseno de frecuencia k muestreado en los n píxeles::

        C[k, i] = a(k) * cos(pi * (2i + 1) * k / (2n))
        a(0) = sqrt(1/n),  a(k > 0) = sqrt(2/n)

    Con esos a(k) la matriz es ortogonal (C · Cᵀ = I), así que la inversa
    es la traspuesta. Una DCT 2D separable es "DCT de las columnas y luego
    de las filas": ``F = C_alto · B · C_anchoᵀ`` y ``B = C_altoᵀ · F ·
    C_ancho``.

    ``lru_cache`` guarda la matriz: con bloques 8x8 se calcula una vez y se
    reutiliza en todos los bloques de la imagen.

    Args:
        n: Tamaño (8 en JPEG).

    Returns:
        La matriz n x n (float). No se debe modificar (está en caché).
    """
    k = np.arange(n).reshape(-1, 1)     # frecuencias (filas)
    i = np.arange(n).reshape(1, -1)     # posiciones (columnas)
    c = np.cos(np.pi * (2 * i + 1) * k / (2 * n))
    a = np.full((n, 1), np.sqrt(2 / n))
    a[0, 0] = np.sqrt(1 / n)
    return a * c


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
        x = np.asarray(b, dtype=float) - 128
        alto, ancho = x.shape
        return _matriz_dct(alto) @ x @ _matriz_dct(ancho).T

    @staticmethod
    def idct(f: np.ndarray) -> np.ndarray:
        """IDCT 2D ortonormal, sumando 128 y redondeando a enteros.

        Args:
            f: Coeficientes DCT.

        Returns:
            Bloque reconstruido (float con valores enteros, sin recortar a
            0..255; eso lo hace quien llama, como en el ex8).
        """
        f = np.asarray(f, dtype=float)
        alto, ancho = f.shape
        # Inversa = traspuesta, porque C es ortogonal.
        x = _matriz_dct(alto).T @ f @ _matriz_dct(ancho)
        return np.round(x + 128)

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
        #
        # Ejercicio 9 de la P1: antes de redondear, quitamos el ruido de
        # float redondeando a 9 decimales. En la foto del S1 hay miles de
        # coeficientes que, en aritmética exacta, caen JUSTO en x.5 (sobre
        # todo en bloques planos). Con ruido de 1e-13 salen como x.4999...
        # o x.5000...1 según la librería que haga la DCT, y se redondean
        # hacia lados distintos: al cambiar la DCT de SciPy a numpy cambiaba
        # el número de pares RLE. Así el empate se resuelve siempre igual,
        # con cualquier implementación. Ver AI_REVIEW.md, P1, R3.
        cociente = np.round(f / self._tabla_escalada(q), 9)
        return np.round(cociente)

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
