"""Batalla JPEG vs JPEG 2000 con un tamaño de archivo objetivo (ejercicio 6).

Es la comparación del ex9 del S1 ("JPEG vs JPEG2000") hecha servicio: se
recibe una imagen y un tamaño objetivo en bytes, se comprime con los dos
codecs para que el archivo quepa en ese tamaño y se mide la calidad de cada
uno con PSNR y SSIM.

Decisiones (explicadas en PROMPTS.md, ejercicio 6):

- **Codecs reales con Pillow**: JPEG baseline (libjpeg) y JPEG 2000
  (OpenJPEG, que viene dentro de las wheels de Pillow). Así el tamaño es
  el de un archivo de verdad, con cabeceras y todo.
- **El mini-JPEG del S1 no participa**: su tamaño es una estimación
  (pares RLE x 2 bytes, ver ``mini_jpeg.estimate_size_bytes``), no un
  archivo. Compararlo con un archivo real sería una batalla trucada.
- **Sin el contenedor de FFmpeg**: para clavar el tamaño hay que comprimir
  varias veces, y cada viaje por la cola del volumen compartido (ex5)
  cuesta ~0.5 s. Pillow ya está en la API y lo hace en memoria.
- **En escala de grises**, como el mini-JPEG y el ex9 del S1. PSNR y SSIM
  se calculan sobre la imagen en gris original contra la decodificada.

Todo se hace en memoria (``io.BytesIO``): no se escribe ningún archivo.

Fuentes:
    - Pillow, opciones de guardado de JPEG (``quality``):
      https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html#jpeg-saving
    - Pillow, opciones de guardado de JPEG 2000 (``quality_mode``,
      ``quality_layers``, ``irreversible``):
      https://pillow.readthedocs.io/en/stable/handbook/image-file-formats.html#jpeg-2000-saving
    - Comprobar si Pillow tiene soporte de JPEG 2000
      (``PIL.features.check("jpg_2000")``):
      https://pillow.readthedocs.io/en/stable/reference/features.html
    - Búsqueda binaria: https://en.wikipedia.org/wiki/Binary_search
    - JPEG 2000, wavelets 5/3 (reversible) y 9/7 (irreversible):
      https://en.wikipedia.org/wiki/JPEG_2000#Wavelet_transform
"""

import math
from dataclasses import dataclass
from io import BytesIO

import numpy as np
from PIL import Image

from services.metrics import psnr, ssim

# Nombres de los codecs tal y como salen en el JSON.
JPEG = "jpeg"
JPEG2000 = "jpeg2000"
EMPATE = "tie"

# Lado mínimo de la imagen. SSIM necesita al menos 11x11 (su ventana) y,
# además, quita 5 píxeles de borde para la media: con 16x16 todavía quedan
# 6x6 píxeles "de verdad" con los que medir.
LADO_MINIMO = 16

# Rango de calidades de JPEG en la búsqueda. Pillow recomienda no pasar de
# 95: por encima se desactivan partes de la compresión y el archivo crece
# mucho sin mejorar casi nada la calidad (ver la doc de Pillow, opción
# ``quality``).
JPEG_CALIDAD_MIN = 1
JPEG_CALIDAD_MAX = 95

# JPEG 2000: como mucho este número de intentos para que el archivo quepa.
J2K_MAX_INTENTOS = 10
# Cuando un intento se pasa del objetivo, el ratio siguiente se sube en la
# misma proporción en la que nos hemos pasado y un 2 % más (margen).
J2K_MARGEN = 1.02


@dataclass(frozen=True)
class CodecResult:
    """Resultado de un codec en la batalla.

    Attributes:
        codec: ``"jpeg"`` o ``"jpeg2000"``.
        parameter: Parámetro con el que se ha comprimido, en texto:
            ``"quality=73"`` (JPEG), ``"ratio=44.12"`` (JPEG 2000 con
            pérdidas) o ``"lossless"`` (JPEG 2000 sin pérdidas).
        size_bytes: Tamaño real del archivo comprimido, en bytes.
        within_target: ``True`` si ``size_bytes <= target_bytes``.
        psnr: PSNR en dB (``math.inf`` si la imagen sale idéntica).
        ssim: SSIM medio (1 = idéntica).
    """

    codec: str
    parameter: str
    size_bytes: int
    within_target: bool
    psnr: float
    ssim: float


@dataclass(frozen=True)
class BattleResult:
    """Resultado completo de :func:`battle`.

    Attributes:
        target_bytes: Tamaño objetivo pedido.
        width: Ancho de la imagen en píxeles.
        height: Alto de la imagen en píxeles.
        raw_size_bytes: Tamaño sin comprimir (1 byte por píxel en gris).
        jpeg: Resultado de JPEG.
        jpeg2000: Resultado de JPEG 2000.
        winner_psnr: ``"jpeg"``, ``"jpeg2000"`` o ``"tie"``.
        winner_ssim: ``"jpeg"``, ``"jpeg2000"`` o ``"tie"``.
    """

    target_bytes: int
    width: int
    height: int
    raw_size_bytes: int
    jpeg: CodecResult
    jpeg2000: CodecResult
    winner_psnr: str
    winner_ssim: str


def _a_uint8(img: np.ndarray) -> np.ndarray:
    """Pasa la imagen a uint8 (0..255), que es lo que guardan los codecs.

    ``load_grayscale`` devuelve float para la DCT del mini-JPEG; aquí hace
    falta uint8 para que Pillow cree una imagen en gris (modo ``"L"``).
    """
    return np.clip(np.round(np.asarray(img, dtype=float)), 0,
                   255).astype(np.uint8)


def _codificar_jpeg(img: np.ndarray, calidad: int) -> bytes:
    """Comprime en JPEG con la calidad dada y devuelve los bytes."""
    buffer = BytesIO()
    # Con un array uint8 2D, Pillow ya crea la imagen en gris (modo "L");
    # no se pasa mode="L" porque ese argumento de fromarray está obsoleto
    # desde Pillow 11.3:
    # https://pillow.readthedocs.io/en/stable/deprecations.html
    Image.fromarray(img).save(buffer, format="JPEG", quality=calidad)
    return buffer.getvalue()


def _codificar_jpeg2000(img: np.ndarray, ratio: float | None) -> bytes:
    """Comprime en JPEG 2000 y devuelve los bytes.

    Args:
        img: Imagen uint8 en gris.
        ratio: Ratio de compresión (``bytes en crudo / bytes del archivo``)
            o ``None`` para comprimir sin pérdidas.

    Con pérdidas se usa ``irreversible=True``: la wavelet 9/7, que es la
    del JPEG 2000 con pérdidas estándar (a igual tamaño da 1.5-2.5 dB más
    que la 5/3 en nuestra foto). Sin pérdidas hace falta la 5/3
    (``irreversible=False``, la opción por defecto de Pillow), porque es la
    única que se puede invertir exactamente con enteros.
    """
    buffer = BytesIO()
    imagen = Image.fromarray(img)
    if ratio is None:
        imagen.save(buffer, format="JPEG2000")
    else:
        # quality_mode="rates": cada número de quality_layers es un ratio
        # de compresión. Con una sola capa, ese es el ratio del archivo.
        imagen.save(buffer, format="JPEG2000", quality_mode="rates",
                    quality_layers=[ratio], irreversible=True)
    return buffer.getvalue()


def _decodificar(datos: bytes) -> np.ndarray:
    """Abre los bytes de un JPEG / JPEG 2000 y los devuelve en float."""
    with Image.open(BytesIO(datos)) as img:
        return np.array(img.convert("L")).astype(float)


def _mejor_jpeg(img: np.ndarray, objetivo: int) -> tuple[str, bytes]:
    """Busca la MAYOR calidad de JPEG cuyo archivo quepa en ``objetivo``.

    Búsqueda binaria en 1..95: como el tamaño crece con la calidad, si una
    calidad cabe probamos más alta, y si no cabe, más baja. Son unas
    7 compresiones (log2(95) ≈ 6.6) en vez de 95.

    Ojo: que el tamaño crezca con la calidad es lo normal, pero no está
    garantizado al 100 % (puede haber saltitos de unos bytes). Si pasara,
    la búsqueda podría quedarse con una calidad un poco más baja que la
    óptima, pero el archivo seguiría cabiendo, que es lo importante.

    Returns:
        ``("quality=N", bytes)``. Si ni con calidad 1 cabe, devuelve la de
        calidad 1 (la más pequeña posible) y quien llama verá que se pasa.
    """
    bajo, alto = JPEG_CALIDAD_MIN, JPEG_CALIDAD_MAX
    mejor: tuple[int, bytes] | None = None
    while bajo <= alto:
        medio = (bajo + alto) // 2
        datos = _codificar_jpeg(img, medio)
        if len(datos) <= objetivo:
            mejor = (medio, datos)      # cabe: apuntamos y probamos más alta
            bajo = medio + 1
        else:
            alto = medio - 1            # no cabe: probamos más baja
    if mejor is None:
        mejor = (JPEG_CALIDAD_MIN,
                 _codificar_jpeg(img, JPEG_CALIDAD_MIN))
    calidad, datos = mejor
    return f"quality={calidad}", datos


def _mejor_jpeg2000(img: np.ndarray, objetivo: int) -> tuple[str, bytes]:
    """Comprime en JPEG 2000 lo más cerca posible de ``objetivo`` sin
    pasarse.

    JPEG 2000 deja pedir directamente un ratio de compresión, así que se
    empieza con ``ratio = bytes en crudo / objetivo``. OpenJPEG casi lo
    clava, pero a veces se pasa unos bytes (cabeceras, redondeos de las
    capas): en ese caso se sube el ratio en la proporción en la que nos
    hemos pasado (+2 %) y se vuelve a probar, como mucho
    ``J2K_MAX_INTENTOS`` veces.

    Si el objetivo es igual o mayor que la imagen en crudo, no tiene
    sentido perder calidad: se comprime sin pérdidas.

    Returns:
        ``("ratio=R", bytes)`` o ``("lossless", bytes)``. Si tras todos
        los intentos sigue sin caber (objetivo diminuto), devuelve el
        último intento y quien llama verá que se pasa.
    """
    crudo = img.size        # 1 byte por píxel en gris
    if objetivo >= crudo:
        return "lossless", _codificar_jpeg2000(img, None)

    ratio = crudo / objetivo
    datos = _codificar_jpeg2000(img, ratio)
    for _ in range(J2K_MAX_INTENTOS - 1):
        if len(datos) <= objetivo:
            break
        ratio = ratio * len(datos) / objetivo * J2K_MARGEN
        datos = _codificar_jpeg2000(img, ratio)
    return f"ratio={ratio:.2f}", datos


def _resultado(codec: str, parametro: str, datos: bytes,
               original: np.ndarray, objetivo: int) -> CodecResult:
    """Decodifica, mide PSNR y SSIM y arma el :class:`CodecResult`."""
    reconstruida = _decodificar(datos)
    return CodecResult(
        codec=codec,
        parameter=parametro,
        size_bytes=len(datos),
        within_target=len(datos) <= objetivo,
        psnr=psnr(original, reconstruida),
        ssim=ssim(original, reconstruida),
    )


def _ganador(jpeg: CodecResult, j2k: CodecResult, metrica: str) -> str:
    """Decide quién gana en una métrica (``"psnr"`` o ``"ssim"``).

    Reglas:
    1. Si solo uno de los dos cabe en el objetivo, gana ese: el otro ha
       usado más bytes de los permitidos y la comparación no sería justa.
    2. Si no, gana el que tenga la métrica más alta.
    3. Si son iguales (por ejemplo, los dos sin pérdidas con PSNR
       infinito), ``"tie"``. Se compara con ``math.isclose`` para que
       diferencias de redondeo de float no cuenten como victoria.
    """
    if jpeg.within_target != j2k.within_target:
        return JPEG if jpeg.within_target else JPEG2000
    a = getattr(jpeg, metrica)
    b = getattr(j2k, metrica)
    if a == b or math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12):
        return EMPATE
    return JPEG if a > b else JPEG2000


def battle(img: np.ndarray, target_bytes: int) -> BattleResult:
    """Comprime ``img`` con JPEG y JPEG 2000 para que quepa en
    ``target_bytes`` y compara la calidad con PSNR y SSIM.

    Args:
        img: Imagen 2D en escala de grises (0..255), por ejemplo la que
            devuelve ``mini_jpeg.load_grayscale``.
        target_bytes: Tamaño máximo del archivo comprimido, en bytes.

    Returns:
        Un :class:`BattleResult` con el resultado de cada codec y el
        ganador en PSNR y en SSIM.

    Raises:
        ValueError: Si la imagen no es 2D, mide menos de 16x16 o
            ``target_bytes`` no es positivo.
    """
    original = np.asarray(img, dtype=float)
    if original.ndim != 2:
        raise ValueError(f"la imagen tiene que ser 2D (en gris), no "
                         f"{original.ndim}D")
    if min(original.shape) < LADO_MINIMO:
        raise ValueError(f"la imagen mide {original.shape} y hace falta "
                         f"al menos {LADO_MINIMO}x{LADO_MINIMO}")
    if target_bytes <= 0:
        raise ValueError("target_bytes tiene que ser positivo")

    pixeles = _a_uint8(original)
    # Las métricas se miden contra la imagen que de verdad se comprime
    # (ya en uint8), no contra la float con decimales.
    referencia = pixeles.astype(float)

    jpeg = _resultado(JPEG, *_mejor_jpeg(pixeles, target_bytes),
                      referencia, target_bytes)
    j2k = _resultado(JPEG2000, *_mejor_jpeg2000(pixeles, target_bytes),
                     referencia, target_bytes)

    alto, ancho = pixeles.shape
    return BattleResult(
        target_bytes=target_bytes,
        width=ancho,
        height=alto,
        raw_size_bytes=pixeles.size,
        jpeg=jpeg,
        jpeg2000=j2k,
        winner_psnr=_ganador(jpeg, j2k, "psnr"),
        winner_ssim=_ganador(jpeg, j2k, "ssim"),
    )
