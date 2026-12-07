"""Submuestreo de croma (4:4:4 / 4:2:2 / 4:2:0) con FFmpeg vía ``run_ffmpeg``.

Es la idea del ex3 del S1 ("chroma lie"): allí exportábamos la foto a
``.yuv`` crudo con ``-pix_fmt yuv420p`` etc. para comparar tamaños. Aquí
queremos además **ver** el resultado, así que la imagen hace el viaje
completo::

    entrada (RGB, JPEG...) -> YUV submuestreado -> RGB -> PNG

Comando (para 4:2:0)::

    ffmpeg -y -i <entrada> -vf format=yuv420p,format=rgb24 <salida.png>

Cómo se garantiza que el submuestreo ocurre DE VERDAD:
    Si solo pusiéramos ``-pix_fmt yuv420p`` con salida PNG, ffmpeg vería
    que el encoder de PNG no acepta ``yuv420p`` y elegiría otro formato
    (por ejemplo ``rgb24``) directamente desde la entrada, saltándose el
    submuestreo. En cambio, el filtro ``format`` obliga a que el enlace
    entre filtros tenga ESE formato: ffmpeg inserta un conversor
    (``auto_scale``) de entrada -> ``yuv420p`` y otro de ``yuv420p`` ->
    ``rgb24``. La imagen tiene que pasar por ``yuv420p`` (croma a mitad de
    ancho y de alto) antes de volver a RGB. Con ``-v verbose`` se ve:
    ``fmt:rgb24 -> fmt:yuv420p`` y luego ``fmt:yuv420p -> fmt:rgb24``.
    El segundo ``format=rgb24`` deja la imagen en un formato que el PNG
    acepta tal cual, así que ya no hay más conversiones.

Anchos/altos impares (4:2:2 y 4:2:0):
    FFmpeg los acepta en sus filtros: el plano de croma mide
    ``ceil(ancho / 2)`` (y ``ceil(alto / 2)`` en 4:2:0), así que la última
    columna/fila simplemente tiene su propia muestra de croma. Por eso NO
    recortamos ni rellenamos: la imagen devuelta mide exactamente lo mismo
    que la de entrada (lo comprueba un test real con una imagen de 63x47;
    ``s1/foto.jpeg`` es 1138x1161, con alto impar). Los encoders de vídeo
    como libx264 sí exigen tamaños pares, pero aquí no codificamos vídeo.

Fuentes:
    - Formatos de píxel de FFmpeg (``ffmpeg -pix_fmts``) y opción
      ``-pix_fmt``: https://ffmpeg.org/ffmpeg.html#Advanced-Video-options
    - Filtro ``format``: https://ffmpeg.org/ffmpeg-filters.html#format-1
    - Inserción automática de conversores en el filtergraph
      ("auto-inserted scaler"):
      https://ffmpeg.org/ffmpeg-filters.html#Filtergraph-description
    - Submuestreo de croma: https://en.wikipedia.org/wiki/Chroma_subsampling

Ejercicio 5: ya no llama a ``subprocess.run`` directamente, sino a
``services.ffmpeg_runner.run_ffmpeg`` (en local o a través del contenedor
de FFmpeg según ``FFMPEG_MODE``). Los filtros y los argumentos son los
mismos, y los fallos siguen siendo ``FFmpegError`` (la misma clase que se
importa de ``services.resize``).
"""

from pathlib import Path

# run_ffmpeg ejecuta ffmpeg y lanza FFmpegError (de services.ffmpeg_runner,
# re-exportada en services.resize) si falla: así la API puede capturar
# "cualquier fallo de ffmpeg" con un solo tipo.
from services.ffmpeg_runner import run_ffmpeg

# Modo de submuestreo (como lo escribimos en clase) -> formato de píxel
# planar de 8 bits de FFmpeg:
#   yuv444p: Y, U y V a resolución completa (no se pierde croma).
#   yuv422p: U y V a la mitad de ANCHO (misma altura).
#   yuv420p: U y V a la mitad de ancho Y de alto (1/4 de las muestras).
PIX_FMTS: dict[str, str] = {
    "4:4:4": "yuv444p",
    "4:2:2": "yuv422p",
    "4:2:0": "yuv420p",
}


def subsample_chroma(input_path: str | Path, output_path: str | Path,
                     mode: str) -> Path:
    """Pasa una imagen por el submuestreo de croma ``mode`` y la guarda en
    un formato visible (PNG RGB).

    Ejecuta (en una sola línea)::

        ffmpeg -y -i <input_path> -vf format=<pix_fmt>,format=rgb24
            <output_path>

    Args:
        input_path: Ruta de la imagen de entrada (cualquier formato que lea
            ffmpeg: JPEG, PNG...).
        output_path: Ruta de salida; con extensión ``.png`` ffmpeg guarda
            un PNG.
        mode: ``"4:4:4"``, ``"4:2:2"`` o ``"4:2:0"`` (claves de
            :data:`PIX_FMTS`).

    Returns:
        La ruta de salida como ``Path``.

    Raises:
        ValueError: Si ``mode`` no es uno de los tres modos (se comprueba
            antes de llamar a ffmpeg).
        FFmpegError: Si ffmpeg devuelve un código distinto de 0 (entrada
            que no es una imagen, ruta que no existe...). El mensaje
            incluye el final del stderr de ffmpeg.
        FileNotFoundError: Si el ejecutable ``ffmpeg`` no está instalado
            (modo ``local``; lo lanza ``subprocess.run`` dentro de
            ``run_ffmpeg``).
        FFmpegTimeoutError: (modo ``volume``) si el worker del contenedor
            de FFmpeg no responde a tiempo (es un ``FFmpegError``).
    """
    # Validamos el modo antes de nada: un modo raro no debe llegar a ffmpeg.
    if mode not in PIX_FMTS:
        raise ValueError(
            f"modo de croma no válido: {mode!r} "
            f"(usa uno de {', '.join(PIX_FMTS)})"
        )
    pix_fmt = PIX_FMTS[mode]
    # Cadena de filtros: primero al YUV submuestreado y después a RGB.
    # Ver el docstring del módulo: los dos "format" fuerzan el viaje real.
    filtros = "format=" + pix_fmt + ",format=rgb24"
    # Argumentos como lista (sin shell y sin "ffmpeg" delante), igual que
    # en resize.py.
    args = ["-y", "-i", str(input_path), "-vf", filtros, str(output_path)]
    # Si ffmpeg falla, run_ffmpeg lanza FFmpegError con el código, este
    # contexto (modo y formato) y el final del stderr (mismo mensaje que
    # en el ex4).
    run_ffmpeg(args, context=f"al submuestrear a {mode} ({pix_fmt}) "
                             f"{input_path!s} -> {output_path!s}")
    return Path(output_path)
