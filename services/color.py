"""Conversión de color RGB <-> YUV (YCbCr de JPEG/JFIF). Ejercicio 2 del S1.

Las fórmulas son las de JPEG (JFIF), con el offset de 128 en U (Cb) y V (Cr).
Son exactamente las mismas que en ``s1/first_seminar.py``.

Fuentes:
    - https://en.wikipedia.org/wiki/YCbCr#JPEG_conversion
    - JFIF 1.02 (sección "Conversion to and from RGB"):
      https://www.w3.org/Graphics/JPEG/jfif3.pdf
    - ``@staticmethod``:
      https://docs.python.org/3/library/functions.html#staticmethod
"""

import numpy as np

# Un "valor" puede ser un número suelto o un array de numpy entero (por
# ejemplo un plano de una imagen): las fórmulas son sumas y productos, así
# que numpy las aplica elemento a elemento sin cambiar nada.
Valor = float | np.ndarray


class ColorTranslator:
    """Traduce colores entre RGB y YUV (YCbCr de JPEG).

    Los métodos son estáticos porque no usan ningún estado de la clase:
    se pueden llamar tanto desde la clase como desde una instancia::

        ColorTranslator.rgb_to_yuv(255, 0, 0)
        ColorTranslator().rgb_to_yuv(255, 0, 0)

    Ojo (decisión del S1, R5 de ``AI_REVIEW.md``): NO se redondea ni se
    recorta a 0..255. Así se ve que el rojo puro da V = 255.5, que no cabe
    en 8 bits; eso forma parte de la respuesta del ex2.
    """

    @staticmethod
    def rgb_to_yuv(r: Valor, g: Valor, b: Valor) -> tuple[Valor, Valor, Valor]:
        """Convierte un color RGB a YUV (Y, Cb, Cr) con las fórmulas JFIF.

        Args:
            r: Rojo (normalmente 0..255).
            g: Verde (normalmente 0..255).
            b: Azul (normalmente 0..255).

        Returns:
            La tupla ``(y, u, v)`` en float, sin redondear ni recortar.
        """
        # Y = luminancia: suma ponderada (el ojo es más sensible al verde).
        y = 0.299 * r + 0.587 * g + 0.114 * b
        # U (Cb) y V (Cr) = diferencias de color, centradas en 128.
        u = 128 - (0.168736 * r) - 0.331264 * g + 0.5 * b
        v = 128 + (0.5 * r) - 0.418688 * g - 0.081312 * b

        return y, u, v

    @staticmethod
    def yuv_to_rgb(y: Valor, u: Valor, v: Valor) -> tuple[Valor, Valor, Valor]:
        """Convierte un color YUV (Y, Cb, Cr) a RGB con las fórmulas JFIF.

        Args:
            y: Luminancia.
            u: Crominancia azul (Cb), centrada en 128.
            v: Crominancia roja (Cr), centrada en 128.

        Returns:
            La tupla ``(r, g, b)`` en float, sin redondear ni recortar
            (por eso el round-trip da errores del orden de 1e-5).
        """
        # Primero se quita el offset de 128 a U y V y luego se aplica la
        # inversa de la matriz de rgb_to_yuv (coeficientes con 6 decimales).
        r = y + 1.402 * (v - 128)
        g = y - 0.344136 * (u - 128) - 0.714136 * (v - 128)
        b = y + 1.772 * (u - 128)

        return r, g, b
