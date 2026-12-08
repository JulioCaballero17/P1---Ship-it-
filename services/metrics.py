"""Métricas de calidad de imagen: MSE, PSNR y SSIM.

MSE y PSNR vienen del ex8 del S1. SSIM se añade en el ejercicio 6 de la P1
(``POST /battle``), que pide PSNR **y** SSIM de cada codec.

En el S1 el PSNR se calculaba "a mano" dos veces dentro del script del ex8
(para el mini-JPEG y para ffmpeg). Aquí está en un solo sitio para que lo
use ``mini_jpeg`` y, más adelante, la API.

Fuentes:
    - https://en.wikipedia.org/wiki/Peak_signal-to-noise_ratio
    - https://en.wikipedia.org/wiki/Mean_squared_error
    - SSIM, paper original: Z. Wang, A. C. Bovik, H. R. Sheikh y
      E. P. Simoncelli, "Image Quality Assessment: From Error Visibility to
      Structural Similarity", IEEE Trans. Image Processing, 13(4), 2004.
      https://www.cns.nyu.edu/pub/eero/wang03-reprint.pdf
    - https://en.wikipedia.org/wiki/Structural_similarity_index_measure
    - Filtro gaussiano separable (lo que hace ``scipy.ndimage.
      gaussian_filter``, que usábamos antes del ejercicio 9):
      https://docs.scipy.org/doc/scipy/reference/generated/scipy.ndimage.gaussian_filter.html
    - Relleno "reflect" de SciPy = ``mode="symmetric"`` de ``np.pad``:
      https://numpy.org/doc/stable/reference/generated/numpy.pad.html
    - Implementación de referencia con la que se compara en los tests
      (``skimage.metrics.structural_similarity``):
      https://scikit-image.org/docs/stable/api/skimage.metrics.html#skimage.metrics.structural_similarity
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


# --- SSIM (ejercicio 6) ----------------------------------------------------
# Constantes del paper de Wang et al. (2004), sección III-C.
SSIM_K1 = 0.01      # estabiliza la parte de luminancia (medias)
SSIM_K2 = 0.03      # estabiliza la parte de contraste/estructura (varianzas)
SSIM_L = 255        # rango dinámico de un píxel de 8 bits
SSIM_SIGMA = 1.5    # desviación de la ventana gaussiana
# Con truncate=3.5 y sigma=1.5 el radio es int(3.5 * 1.5 + 0.5) = 5, o sea
# una ventana de 11x11 píxeles, la misma que usa el paper.
SSIM_TRUNCATE = 3.5
SSIM_RADIO = int(SSIM_TRUNCATE * SSIM_SIGMA + 0.5)   # = 5
SSIM_VENTANA = 2 * SSIM_RADIO + 1                    # = 11


def _filtro_gaussiano(x: np.ndarray) -> np.ndarray:
    """Filtro gaussiano 2D (sigma 1.5, ventana 11x11) con numpy.

    Ejercicio 9: antes era ``scipy.ndimage.gaussian_filter``; se ha quitado
    SciPy de la imagen (~113 MB, AI_REVIEW.md, P1, R3). Hace lo mismo:

    1. Pesos 1D: ``exp(-x² / (2σ²))`` para x = -5..5, normalizados para
       que sumen 1.
    2. La gaussiana 2D es separable: filtrar las columnas y luego las filas
       con esos pesos da lo mismo que la ventana 11x11 entera, y son 22
       multiplicaciones por píxel en vez de 121.
    3. En los bordes se rellena "en espejo" (``np.pad`` con
       ``mode="symmetric"``: ...c b a | a b c...), que es el
       ``mode="reflect"`` de SciPy.

    Args:
        x: Imagen 2D en float.

    Returns:
        La imagen filtrada, del mismo tamaño.
    """
    r = SSIM_RADIO
    posiciones = np.arange(-r, r + 1)
    pesos = np.exp(-0.5 * (posiciones / SSIM_SIGMA) ** 2)
    pesos = pesos / pesos.sum()
    alto, ancho = x.shape

    # Columnas (eje 0): sumamos 11 copias desplazadas de la imagen
    # rellenada, cada una por su peso.
    p = np.pad(x, ((r, r), (0, 0)), mode="symmetric")
    x = sum(w * p[k:k + alto, :] for k, w in enumerate(pesos))
    # Filas (eje 1): lo mismo en horizontal.
    p = np.pad(x, ((0, 0), (r, r)), mode="symmetric")
    return sum(w * p[:, k:k + ancho] for k, w in enumerate(pesos))


def ssim(original: np.ndarray, reconstruida: np.ndarray) -> float:
    """SSIM (Structural Similarity) entre dos imágenes en gris de 8 bits.

    Idea: el PSNR solo mira cuánto se equivoca cada píxel; el SSIM compara,
    en cada zona pequeña de la imagen (una ventana gaussiana de 11x11), tres
    cosas que el ojo sí nota: el brillo medio (luminancia), cuánto varía
    (contraste) y si las variaciones van "en la misma dirección"
    (estructura, la covarianza). En cada píxel se calcula::

        SSIM = ((2·μa·μb + C1) · (2·σab + C2))
               / ((μa² + μb² + C1) · (σa² + σb² + C2))

    con ``C1 = (K1·L)²`` y ``C2 = (K2·L)²`` para no dividir entre 0 en
    zonas planas. El resultado es la media de ese mapa: 1 = idénticas,
    cuanto más bajo, peor (puede ser negativo, mínimo -1).

    Detalles (los mismos que ``skimage`` con ``gaussian_weights=True``,
    ``sigma=1.5``, ``use_sample_covariance=False`` y ``data_range=255``,
    para poder comparar en los tests):

    - Las medias locales se calculan filtrando con una gaussiana
      (``_filtro_gaussiano``), y las varianzas como ``E[x²] - E[x]²``
      (covarianza "de población", dividiendo entre N, como el paper).
    - En los bordes la gaussiana tiene que inventarse píxeles de fuera
      (``mode="reflect"``), así que esos 5 píxeles de cada lado no se
      cuentan en la media.

    Args:
        original: Imagen de referencia, 2D, valores 0..255.
        reconstruida: Imagen a comparar (mismo shape que ``original``).

    Returns:
        El SSIM medio, un float en [-1, 1].

    Raises:
        ValueError: Si los shapes no coinciden, si no son 2D o si la imagen
            es más pequeña que la ventana (11x11): no quedaría ningún píxel
            lejos del borde para hacer la media.
    """
    a = np.asarray(original, dtype=float)
    b = np.asarray(reconstruida, dtype=float)
    if a.shape != b.shape:
        raise ValueError(f"las imágenes tienen tamaños distintos: "
                         f"{a.shape} y {b.shape}")
    if a.ndim != 2:
        raise ValueError(f"SSIM espera imágenes 2D (en gris), no {a.ndim}D")
    if min(a.shape) < SSIM_VENTANA:
        raise ValueError(f"la imagen mide {a.shape} y SSIM necesita al "
                         f"menos {SSIM_VENTANA}x{SSIM_VENTANA}")

    def media_local(x: np.ndarray) -> np.ndarray:
        # Media ponderada con la gaussiana alrededor de cada píxel.
        return _filtro_gaussiano(x)

    mu_a = media_local(a)
    mu_b = media_local(b)
    # Var(X) = E[X²] - E[X]²  y  Cov(X, Y) = E[XY] - E[X]·E[Y]
    var_a = media_local(a * a) - mu_a ** 2
    var_b = media_local(b * b) - mu_b ** 2
    cov_ab = media_local(a * b) - mu_a * mu_b

    c1 = (SSIM_K1 * SSIM_L) ** 2
    c2 = (SSIM_K2 * SSIM_L) ** 2
    mapa = (((2 * mu_a * mu_b + c1) * (2 * cov_ab + c2))
            / ((mu_a ** 2 + mu_b ** 2 + c1) * (var_a + var_b + c2)))

    # Quitamos el borde de 5 píxeles (donde el filtro ha usado píxeles
    # "reflejados") y hacemos la media del resto.
    r = SSIM_RADIO
    return float(mapa[r:-r, r:-r].mean())
