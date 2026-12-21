"""Vídeo con su histograma YUV al lado, con FFmpeg vía ``run_ffmpeg``.
S2, ex8.

La salida es un MP4 (H.264 ``yuv420p``, sin audio) de **896x360**:

- a la izquierda (640x360), el vídeo original escalado sin deformar (si
  no es 16:9, con bandas negras);
- a la derecha (256x360), el histograma de cada fotograma, con las tres
  componentes una debajo de otra: **Y** (luma) arriba, **U** (Cb) en
  medio y **V** (Cr) abajo. Cada gráfica tiene 256 columnas, una por
  valor (0..255), y la altura de cada columna es cuántos píxeles tienen
  ese valor (escala lineal, normalizada al máximo). Debajo de cada una
  hay una barra que dice qué color es cada valor.

Grafo de filtros (``-filter_complex``)::

    [0:v:0] format=yuv420p|yuv422p|yuv444p, split=2 [v][h];
    [v] scale=640:360:...:force_divisible_by=2, pad=640:360:..., setsar=1
        [izq];
    [h] histogram=display_mode=stack:level_height=108:scale_height=12:
        components=7 [der];
    [izq][der] hstack=inputs=2, format=yuv420p [out]

**Por qué el ``format`` del principio.** ``histogram`` no convierte nada:
dibuja los planos del formato de píxel que le llega. Si le llega YUV
(``yuv420p``, lo normal en H.264, como Big Buck Bunny) dibuja Y, U y V;
pero si le llega RGB (p. ej. un vídeo ``gbrp`` en FFV1 o ``libx264rgb``)
dibuja G, B y R. ``format=yuv420p|yuv422p|yuv444p`` le obliga a recibir
YUV de 8 bits: si la entrada ya está en uno de esos tres formatos se
queda tal cual (los histogramas de U y V cuentan las muestras de croma
REALES, sin interpolar); si no, ffmpeg la convierte al más parecido. Con
un vídeo rojo en RGB, sin el ``format`` salen tres picos de RGB; con él,
Y=81, U=90, V=240, los valores de BT.601 del rojo (probado en el ex8).

**Por qué ``split`` antes de ``scale``.** El histograma se calcula sobre
el fotograma ORIGINAL (sus píxeles reales), no sobre el escalado: escalar
interpola y cambiaría un poco las cuentas.

**Tamaños.** ``hstack`` necesita la misma altura en las dos entradas. El
histograma en modo ``stack`` mide 256 de ancho y
3 x (``level_height`` + ``scale_height``) = 3 x (108 + 12) = 360 de alto.
Por eso el vídeo va a 640x360 (16:9, como BBB): el resultado, 896x360,
es par en las dos dimensiones (lo exige ``yuv420p``) y siempre el mismo,
venga lo que venga. ``force_divisible_by=2`` evita anchos impares al
escalar sin deformar; ``pad`` centra la imagen y rellena con negro;
``setsar=1`` deja los píxeles cuadrados: si la entrada tiene otro SAR
(píxeles no cuadrados), ``pad`` lo conserva, el MP4 lo heredaría y el
reproductor estiraría todo, histograma incluido.

**El ``format=yuv420p`` del final.** ``histogram`` saca ``yuv444p`` (el
dibujo lleva color en la barra de escala); se pasa a 4:2:0 para que el
MP4 lo reproduzca cualquier navegador.

Este módulo no comprueba nada de HTTP: lo hace ``app/routers/video.py``.

Fuentes:
    - Filtro ``histogram``: https://ffmpeg.org/ffmpeg-filters.html#histogram
    - ``format``: https://ffmpeg.org/ffmpeg-filters.html#format-1
    - ``split``: https://ffmpeg.org/ffmpeg-filters.html#split_002c-asplit
    - ``scale`` (``force_original_aspect_ratio``, ``force_divisible_by``):
      https://ffmpeg.org/ffmpeg-filters.html#scale-1
    - ``pad``: https://ffmpeg.org/ffmpeg-filters.html#pad-1
    - ``hstack``: https://ffmpeg.org/ffmpeg-filters.html#hstack-1
    - Sintaxis de ``-filter_complex`` (etiquetas ``[v]``, ``;``):
      https://ffmpeg.org/ffmpeg-filters.html#Filtergraph-syntax-1
    - Encoder ``libx264``: https://trac.ffmpeg.org/wiki/Encode/H.264
"""

from pathlib import Path

from services.ffmpeg_runner import run_ffmpeg

# Tamaño de la zona del vídeo (16:9) y de cada gráfica del histograma.
ANCHO_VIDEO, ALTO_VIDEO = 640, 360
ALTO_GRAFICA = 108      # level_height: alto de las barras de cada gráfica
ALTO_ESCALA = 12        # scale_height: la barra de color de debajo
COMPONENTES = 3         # Y, U, V (components=7 -> bits 1+2+4)

# hstack exige la misma altura: 3 x (108 + 12) = 360 = ALTO_VIDEO.
assert COMPONENTES * (ALTO_GRAFICA + ALTO_ESCALA) == ALTO_VIDEO

# Ancho y alto del MP4 de salida (896x360).
ANCHO_SALIDA = ANCHO_VIDEO + 256
ALTO_SALIDA = ALTO_VIDEO

FILTRO_HISTOGRAMA = (
    # Que histogram reciba YUV de 8 bits (si no, con RGB dibuja R, G, B).
    "[0:v:0]format=yuv420p|yuv422p|yuv444p,split=2[v][h];"
    # Izquierda: el vídeo a 640x360 sin deformar, centrado.
    f"[v]scale={ANCHO_VIDEO}:{ALTO_VIDEO}"
    ":force_original_aspect_ratio=decrease:force_divisible_by=2,"
    f"pad={ANCHO_VIDEO}:{ALTO_VIDEO}:(ow-iw)/2:(oh-ih)/2,setsar=1[izq];"
    # Derecha: Y, U y V una debajo de otra (256 x 360).
    f"[h]histogram=display_mode=stack:level_height={ALTO_GRAFICA}"
    f":scale_height={ALTO_ESCALA}:components=7[der];"
    # Juntas, y a 4:2:0 para el MP4.
    "[izq][der]hstack=inputs=2,format=yuv420p[out]"
)


def draw_yuv_histogram(input_path: str | Path,
                       output_path: str | Path) -> Path:
    """Recodifica el vídeo en MP4 (H.264, sin audio) con el original a la
    izquierda y su histograma Y, U, V a la derecha.

    Ejecuta (en una sola línea)::

        ffmpeg -y -i <input_path> -filter_complex <FILTRO_HISTOGRAMA>
            -map [out] -c:v libx264 -crf 18 -pix_fmt yuv420p -an
            <output_path>

    Args:
        input_path: Ruta del vídeo de entrada.
        output_path: Ruta del MP4 de salida.

    Returns:
        La ruta de salida como ``Path``.

    Raises:
        FFmpegError: Si ffmpeg devuelve un código distinto de 0.
        FFmpegTimeoutError: (modo ``volume``) si el worker no responde a
            tiempo (es un ``FFmpegError``).
        FileNotFoundError: (modo ``local``) si ffmpeg no está instalado.
    """
    args = [
        "-y",
        "-i", str(input_path),
        "-filter_complex", FILTRO_HISTOGRAMA,
        # La salida es lo que sale del grafo (etiqueta [out]); sin audio.
        "-map", "[out]",
        # CRF 18, como en el ex7: las barras del histograma son líneas de
        # 1 px y con el 23 por defecto se emborronan más.
        "-c:v", "libx264",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-an",
        str(output_path),
    ]
    run_ffmpeg(args, context=f"al dibujar el histograma YUV "
                             f"{input_path!s} -> {output_path!s}")
    return Path(output_path)
