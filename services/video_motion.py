"""Dibujar los macroblocks y los vectores de movimiento de un vídeo con
FFmpeg vía ``run_ffmpeg``. S2, ex7.

La salida es un MP4 (H.264 ``yuv420p``, sin audio) con el mismo tamaño que
la entrada y, encima de cada fotograma:

- **Vectores de movimiento** (flechas): los que el ENCODER guardó en el
  vídeo original. No se calculan: el decoder de H.264 los exporta como
  *side data* de cada fotograma (``-flags2 +export_mvs``) y el filtro
  ``codecview`` los pinta (``mv=pf+bf+bb``). Un vector cero (bloque que no
  se mueve) sale como un punto en el centro del bloque.
- **Macroblocks** (rejilla): el decoder exporta también los parámetros
  de codificación de cada bloque (``-export_side_data +venc_params``, el
  QP de cada macroblock con su posición y tamaño) y ``codecview`` dibuja
  el borde de cada bloque (``block=1``). En H.264 el decoder de FFmpeg los
  exporta por **macroblock de 16x16**, así que la rejilla es la de los
  macroblocks reales del vídeo, pero NO la partición interna de cada
  uno (16x8, 8x8, 4x4...): eso FFmpeg no lo exporta.

Las dos opciones de decoder van ANTES de ``-i``: son opciones de entrada
(se aplican al decodificar ese archivo). Si van después, ffmpeg las toma
como opciones de salida (del encoder) y no pasa nada: no salen flechas.

Qué entradas sirven: solo los códecs cuyo decoder exporta vectores (H.264,
MPEG-1/2, MPEG-4 Part 2...). Con otros (HEVC, VP9, AV1) ffmpeg no falla
pero no salen flechas. Big Buck Bunny es H.264 Constrained Baseline:
**no tiene fotogramas B**, así que solo hay vectores hacia delante de los
P (``pf``); ``bf`` y ``bb`` se dejan para que también salgan con vídeos que
sí tengan B. En los fotogramas I no hay vectores (todo es intra).

Por qué hay que recodificar: ``codecview`` es un filtro, y los filtros
trabajan con fotogramas decodificados; luego hay que volver a comprimir
(``libx264``). Los vectores que se ven son los del ORIGINAL, no los de la
nueva codificación. Esa recodificación es con pérdidas y puede emborronar
las líneas de 1 px: por eso se usa ``-crf 18`` y no el 23 por defecto.

Este módulo no comprueba nada de HTTP: lo hace ``app/routers/video.py``.

Fuentes:
    - Filtro ``codecview``: https://ffmpeg.org/ffmpeg-filters.html#codecview
    - ``-flags2 +export_mvs``:
      https://ffmpeg.org/ffmpeg-codecs.html#Codec-Options
    - ``-export_side_data +venc_params`` (mismo apartado):
      https://ffmpeg.org/ffmpeg-codecs.html#Codec-Options
    - Ejemplo de la wiki (vectores de movimiento):
      https://trac.ffmpeg.org/wiki/Debug/MacroblocksAndMotionVectors
    - Encoder ``libx264``: https://trac.ffmpeg.org/wiki/Encode/H.264
"""

from pathlib import Path

from services.ffmpeg_runner import run_ffmpeg

# mv=pf+bf+bb: vectores hacia delante de los P (pf), hacia delante de los
# B (bf) y hacia atrás de los B (bb). block=1: borde de cada bloque.
FILTRO_CODECVIEW = "codecview=mv=pf+bf+bb:block=1"


def draw_motion_vectors(input_path: str | Path,
                        output_path: str | Path) -> Path:
    """Recodifica el vídeo en MP4 (H.264, sin audio) con los macroblocks y
    los vectores de movimiento dibujados encima.

    Ejecuta (en una sola línea)::

        ffmpeg -y -flags2 +export_mvs -export_side_data +venc_params
            -i <input_path> -map 0:v:0
            -vf codecview=mv=pf+bf+bb:block=1
            -c:v libx264 -crf 18 -pix_fmt yuv420p -an <output_path>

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
        # Opciones del DECODER (antes de -i): que guarde en cada fotograma
        # sus vectores de movimiento y los parámetros de cada macroblock.
        "-flags2", "+export_mvs",
        "-export_side_data", "+venc_params",
        "-i", str(input_path),
        # Solo el primer vídeo: el resultado es una visualización, sin
        # audio ni subtítulos.
        "-map", "0:v:0",
        "-vf", FILTRO_CODECVIEW,
        # H.264 4:2:0 de 8 bits, el que reproduce cualquier navegador.
        # CRF 18 (más calidad que el 23 por defecto): las flechas y los
        # puntos son de 1 px. Con 23, libx264 codifica el fotograma I del
        # original como P/B copiando bloques del anterior sin residuo, y
        # se ven "puntos fantasma" donde no hay vectores (ver
        # S2_RESULTS.md, ex7). Coste: ~1,8x más bytes.
        "-c:v", "libx264",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-an",
        str(output_path),
    ]
    run_ffmpeg(args, context=f"al dibujar los vectores de movimiento "
                             f"{input_path!s} -> {output_path!s}")
    return Path(output_path)
