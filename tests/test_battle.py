"""Tests de services.battle (batalla JPEG vs JPEG 2000, ejercicio 6).

No se comprueban valores exactos de PSNR/SSIM (dependen de la versión de
libjpeg/OpenJPEG que traiga Pillow), sino propiedades que tienen que
cumplirse siempre:

- si un codec dice que cabe en el objetivo, su archivo de verdad cabe;
- con más bytes la calidad no empeora;
- si el objetivo es imposible, se dice (``within_target=False``);
- las reglas del ganador (quien no cabe pierde, empates, la métrica más
  alta gana).

Fuentes:
    - pytest, ``parametrize``:
      https://docs.pytest.org/en/stable/how-to/parametrize.html
    - Pillow, comprobar soporte de JPEG 2000:
      https://pillow.readthedocs.io/en/stable/reference/features.html
"""

import math
from io import BytesIO

import numpy as np
import pytest
from PIL import Image, features

from services.battle import (EMPATE, JPEG, JPEG2000, BattleResult,
                             CodecResult, _ganador, battle)
from services.mini_jpeg import load_grayscale


@pytest.fixture(scope="module")
def imagen() -> np.ndarray:
    """Imagen 128x128 en gris con un degradado, un cuadrado y algo de
    ruido (semilla fija): tiene zonas suaves y bordes, como una foto, pero
    es pequeña para que los tests vayan rápido. Crudo = 16384 bytes."""
    y, x = np.mgrid[0:128, 0:128]
    img = (x + y).astype(float)                 # degradado 0..254
    img[40:90, 40:90] = 230.0                   # cuadrado claro
    rng = np.random.default_rng(7)
    return np.clip(img + rng.normal(0, 8, img.shape), 0, 255)


def _resultado(codec: str, within: bool, psnr: float,
               ssim: float) -> CodecResult:
    """CodecResult hecho a mano para probar ``_ganador``."""
    return CodecResult(codec=codec, parameter="x", size_bytes=1,
                       within_target=within, psnr=psnr, ssim=ssim)


def test_pillow_tiene_jpeg2000():
    """Sin OpenJPEG no hay batalla: las wheels de Pillow lo incluyen."""
    assert features.check("jpg_2000")


def test_formato_del_resultado(imagen):
    """Devuelve un BattleResult con los dos codecs bien etiquetados y los
    datos de la imagen (128x128 -> 16384 bytes en crudo, 1 por píxel)."""
    r = battle(imagen, 3000)
    assert isinstance(r, BattleResult)
    assert (r.width, r.height, r.raw_size_bytes) == (128, 128, 16384)
    assert r.target_bytes == 3000
    assert r.jpeg.codec == JPEG and r.jpeg2000.codec == JPEG2000
    assert r.jpeg.parameter.startswith("quality=")
    assert r.jpeg2000.parameter.startswith("ratio=")
    assert r.winner_psnr in (JPEG, JPEG2000, EMPATE)
    assert r.winner_ssim in (JPEG, JPEG2000, EMPATE)
    for c in (r.jpeg, r.jpeg2000):
        assert -1.0 <= c.ssim <= 1.0
        assert c.psnr > 0


@pytest.mark.parametrize("objetivo", [1500, 3000, 6000, 12000])
def test_si_dice_que_cabe_es_verdad(imagen, objetivo):
    """``within_target`` tiene que cuadrar con el tamaño real, y con estos
    objetivos (alcanzables) los dos codecs tienen que caber."""
    r = battle(imagen, objetivo)
    for c in (r.jpeg, r.jpeg2000):
        assert c.within_target == (c.size_bytes <= objetivo)
        assert c.within_target, f"{c.codec} no cabe en {objetivo} B"


def test_tamano_real_coincide_con_el_archivo(imagen):
    """``size_bytes`` es el tamaño de un archivo real: volvemos a
    comprimir con el mismo parámetro y sale el mismo número de bytes."""
    r = battle(imagen, 3000)
    calidad = int(r.jpeg.parameter.split("=")[1])
    buffer = BytesIO()
    Image.fromarray(np.round(imagen).astype(np.uint8)).save(
        buffer, format="JPEG", quality=calidad)
    assert len(buffer.getvalue()) == r.jpeg.size_bytes


def test_jpeg_elige_la_mayor_calidad_que_cabe(imagen):
    """Búsqueda binaria: la calidad elegida cabe y la siguiente (+1) ya
    no cabe (salvo que sea el máximo, 95)."""
    objetivo = 3000
    r = battle(imagen, objetivo)
    calidad = int(r.jpeg.parameter.split("=")[1])
    if calidad < 95:
        buffer = BytesIO()
        Image.fromarray(np.round(imagen).astype(np.uint8)).save(
            buffer, format="JPEG", quality=calidad + 1)
        assert len(buffer.getvalue()) > objetivo


def test_mas_bytes_no_empeora(imagen):
    """Con un objetivo más grande, la calidad de cada codec no baja."""
    pequeno = battle(imagen, 2000)
    grande = battle(imagen, 8000)
    assert grande.jpeg.psnr >= pequeno.jpeg.psnr
    assert grande.jpeg2000.psnr >= pequeno.jpeg2000.psnr
    assert grande.jpeg.size_bytes >= pequeno.jpeg.size_bytes


def test_objetivo_imposible(imagen):
    """Con 50 bytes no cabe ni la cabecera de un JPEG: JPEG se queda en
    calidad 1 y dice que no cabe (en vez de mentir o petar)."""
    r = battle(imagen, 50)
    assert r.jpeg.parameter == "quality=1"
    assert not r.jpeg.within_target
    assert r.jpeg.size_bytes > 50


def test_objetivo_mayor_que_crudo_es_sin_perdidas(imagen):
    """Si el objetivo es >= que la imagen en crudo, JPEG 2000 comprime sin
    pérdidas: la imagen sale idéntica (PSNR infinito, SSIM 1)."""
    r = battle(imagen, 16384)
    assert r.jpeg2000.parameter == "lossless"
    assert r.jpeg2000.psnr == math.inf
    assert r.jpeg2000.ssim == pytest.approx(1.0)


def test_uint8_y_float_dan_lo_mismo(imagen):
    """La imagen se puede pasar en float (como load_grayscale) o en
    uint8: el resultado es el mismo."""
    a = battle(imagen, 3000)
    b = battle(np.round(imagen).astype(np.uint8), 3000)
    assert a.jpeg == b.jpeg
    assert a.jpeg2000 == b.jpeg2000


@pytest.mark.parametrize("img, objetivo", [
    (np.zeros((32, 32, 3)), 1000),   # en color (3D)
    (np.zeros((15, 64)), 1000),      # menor que 16x16
    (np.zeros((32, 32)), 0),         # objetivo 0
    (np.zeros((32, 32)), -5),        # objetivo negativo
])
def test_entradas_invalidas_dan_value_error(img, objetivo):
    """Entradas sin sentido -> ValueError con un mensaje claro."""
    with pytest.raises(ValueError):
        battle(img, objetivo)


# --- Reglas del ganador ------------------------------------------------------

def test_gana_la_metrica_mas_alta():
    """Si los dos caben, gana el de PSNR / SSIM más alto."""
    j = _resultado(JPEG, True, psnr=30.0, ssim=0.90)
    k = _resultado(JPEG2000, True, psnr=35.0, ssim=0.85)
    assert _ganador(j, k, "psnr") == JPEG2000
    assert _ganador(j, k, "ssim") == JPEG


def test_quien_no_cabe_pierde():
    """Aunque tenga mejor PSNR, el que se pasa del objetivo pierde: ha
    gastado más bytes de los permitidos."""
    j = _resultado(JPEG, False, psnr=40.0, ssim=0.99)
    k = _resultado(JPEG2000, True, psnr=25.0, ssim=0.80)
    assert _ganador(j, k, "psnr") == JPEG2000
    assert _ganador(j, k, "ssim") == JPEG2000


def test_si_ninguno_cabe_se_compara_la_metrica():
    """Si ninguno cabe, la regla de "quien no cabe pierde" no decide nada
    y se compara la métrica."""
    j = _resultado(JPEG, False, psnr=40.0, ssim=0.99)
    k = _resultado(JPEG2000, False, psnr=25.0, ssim=0.80)
    assert _ganador(j, k, "psnr") == JPEG


@pytest.mark.parametrize("a, b", [
    (math.inf, math.inf),            # los dos sin pérdidas
    (33.0, 33.0),
    (33.0, 33.0 + 1e-12),            # diferencia de redondeo de float
])
def test_empates(a, b):
    """Métricas iguales (o casi, por redondeo) -> "tie"."""
    j = _resultado(JPEG, True, psnr=a, ssim=0.9)
    k = _resultado(JPEG2000, True, psnr=b, ssim=0.9)
    assert _ganador(j, k, "psnr") == EMPATE


# --- Con la foto del S1 ------------------------------------------------------

def test_foto_s1_bitrate_bajo_gana_jpeg2000(foto_s1):
    """Con s1/foto.jpeg y 10 KB, JPEG no puede bajar tanto (ni con
    calidad 1, ~17 KB: cada bloque 8x8 gasta bits en su DC) y JPEG 2000
    sí cabe, así que gana. Es el resultado esperado a bitrate bajo."""
    r = battle(load_grayscale(foto_s1), 10_000)
    assert not r.jpeg.within_target
    assert r.jpeg2000.within_target
    assert r.winner_psnr == JPEG2000 and r.winner_ssim == JPEG2000
