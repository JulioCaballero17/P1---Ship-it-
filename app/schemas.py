"""Modelos de Pydantic: la forma de los JSON que entran y salen de la API.

Cada clase que hereda de ``BaseModel`` describe un JSON: qué campos tiene,
de qué tipo es cada uno y qué valores se aceptan. FastAPI los usa para:

1. **Validar** la entrada: si el JSON no cumple el modelo (falta un campo,
   un texto donde va un número, un 300 donde el máximo es 255...), FastAPI
   responde solo un **422** con el detalle del error, sin llegar a ejecutar
   nuestra función.
2. **Filtrar y documentar** la salida (``response_model``).
3. **Generar el esquema OpenAPI** (``/openapi.json``), que es lo que lee
   ``/docs`` para pintar los formularios, los ejemplos y las descripciones.

Aquí no hay lógica de algoritmos: solo la descripción de los datos.

Fuentes:
    - Request Body (``BaseModel``):
      https://fastapi.tiangolo.com/tutorial/body/
    - Body - Fields (``Field``, ``ge``/``le``, ``description``):
      https://fastapi.tiangolo.com/tutorial/body-fields/
    - Declarar ejemplos (``examples``):
      https://fastapi.tiangolo.com/tutorial/schema-extra-example/
    - Response Model (``response_model``):
      https://fastapi.tiangolo.com/tutorial/response-model/
    - Pydantic ``Field``:
      https://docs.pydantic.dev/latest/concepts/fields/
    - Enums en parámetros (desplegable en /docs):
      https://fastapi.tiangolo.com/tutorial/path-params/#predefined-values
    - ``enum``: https://docs.python.org/3/library/enum.html
    - ``typing.Literal`` (``winner_psnr`` / ``winner_ssim``, ejercicio 6):
      https://docs.pydantic.dev/latest/api/standard_library_types/#typingliteral
    - Campos opcionales (``X | None``, ``null`` en el JSON; S2, ex4):
      https://docs.pydantic.dev/latest/concepts/models/#required-fields
"""

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class RGBIn(BaseModel):
    """Color RGB de entrada de ``POST /color/rgb-to-yuv``.

    Cada canal es un entero de 8 bits (0..255). ``ge`` = *greater or
    equal* (>=) y ``le`` = *less or equal* (<=): con ``r = 300`` o
    ``r = -1`` FastAPI devuelve un 422 automáticamente.
    """

    r: int = Field(ge=0, le=255, description="Rojo (0..255).",
                   examples=[255])
    g: int = Field(ge=0, le=255, description="Verde (0..255).",
                   examples=[0])
    b: int = Field(ge=0, le=255, description="Azul (0..255).",
                   examples=[0])


class YUVOut(BaseModel):
    """Color YUV (YCbCr de JPEG/JFIF) de salida de ``POST /color/rgb-to-yuv``.

    Son ``float`` sin redondear ni recortar (decisión R5 del review): el
    rojo puro da ``v = 255.5``, que no cabe en 8 bits.
    """

    y: float = Field(description="Luminancia Y (sin redondear).")
    u: float = Field(description="Crominancia azul U = Cb, centrada en 128 "
                                 "(sin redondear ni recortar).")
    v: float = Field(description="Crominancia roja V = Cr, centrada en 128 "
                                 "(sin redondear ni recortar: el rojo puro "
                                 "da 255.5).")


class VideoCodec(str, Enum):
    """Códec de salida de ``POST /video/convert`` (P2, ex2). Los valores
    son las claves de ``services.video_convert.CODECS``."""

    VP8 = "vp8"
    VP9 = "vp9"
    H265 = "h265"
    AV1 = "av1"


class ChromaMode(str, Enum):
    """Modo de submuestreo de croma de ``POST /image/chroma``.

    Hereda de ``str`` y de ``Enum``: cada miembro ES un texto
    (``ChromaMode.S420 == "4:2:0"``). FastAPI pone los valores posibles en
    el esquema OpenAPI (``"enum": ["4:4:4", "4:2:2", "4:2:0"]``) y por eso
    ``/docs`` enseña un desplegable; cualquier otro valor da 422.

    Los nombres de los miembros no pueden empezar por número ni llevar
    ``:``, por eso se llaman ``S444``... (S = *subsampling*); lo que viaja
    por la API es el valor, p. ej. ``"4:2:0"``.
    """

    S444 = "4:4:4"
    S422 = "4:2:2"
    S420 = "4:2:0"


class JpegEncodeOut(BaseModel):
    """Resultado de ``POST /jpeg/encode`` (mini-JPEG del ex8 del S1, en gris).

    OJO: no se genera ningún archivo JPEG. El mini-JPEG solo hace
    DCT -> cuantización -> zigzag -> RLE por bloques 8x8; no hay
    codificación Huffman, ni cabeceras, ni bytes reales. El tamaño es una
    estimación a partir del número de pares RLE.
    """

    quality: int = Field(description="Calidad q usada (1..100).",
                         examples=[50])
    width: int = Field(description="Ancho en píxeles DESPUÉS de recortar a "
                                   "múltiplo de 8.", examples=[1136])
    height: int = Field(description="Alto en píxeles DESPUÉS de recortar a "
                                    "múltiplo de 8.", examples=[1160])
    rle_pairs: int = Field(description="Número total de pares RLE "
                                       "(valor, veces) de todos los bloques "
                                       "8x8.", examples=[76519])
    estimated_size_bytes: int = Field(
        description=(
            "Tamaño ESTIMADO = rle_pairs x 2 bytes (cada par son 2 números "
            "y contamos 1 byte por número, como en el comentario del ex8 "
            "del S1). NO es el tamaño de un archivo JPEG real: no hay "
            "Huffman, ni cabeceras, ni bytes reales; es solo un orden de "
            "magnitud para comparar calidades."
        ),
        examples=[153038],
    )
    psnr_db: float | None = Field(
        description=(
            "PSNR en dB entre la imagen en gris recortada y la "
            "reconstrucción. null si la reconstrucción es perfecta "
            "(MSE = 0 -> PSNR infinito, que JSON no puede representar)."
        ),
        examples=[46.83],
    )


# --- POST /battle (ejercicio 6) ----------------------------------------------

# Los tres valores posibles del ganador. Con Literal, Pydantic solo acepta
# estos textos y /docs los enseña en el esquema.
Ganador = Literal["jpeg", "jpeg2000", "tie"]


class CodecResultOut(BaseModel):
    """Resultado de un codec en ``POST /battle``.

    A diferencia de ``/jpeg/encode``, aquí SÍ se genera un archivo de
    verdad (en memoria) con Pillow, así que ``size_bytes`` es real.
    """

    parameter: str = Field(
        description=(
            "Con qué se ha comprimido: \"quality=N\" (JPEG, 1..95), "
            "\"ratio=R\" (JPEG 2000 con pérdidas, R = bytes en crudo / "
            "bytes del archivo) o \"lossless\" (JPEG 2000 sin pérdidas, "
            "si el objetivo es >= que la imagen en crudo)."
        ),
        examples=["quality=27"],
    )
    size_bytes: int = Field(description="Tamaño REAL del archivo "
                                        "comprimido, en bytes.",
                            examples=[29693])
    within_target: bool = Field(
        description=(
            "true si size_bytes <= target_bytes. false si el codec no "
            "puede bajar tanto (por ejemplo JPEG con objetivos muy "
            "pequeños: ni con calidad 1 cabe)."
        ),
        examples=[True],
    )
    psnr_db: float | None = Field(
        description=(
            "PSNR en dB entre la imagen en gris original y la "
            "decodificada. null si es infinito (sin pérdidas): JSON no "
            "puede representar Infinity."
        ),
        examples=[42.95],
    )
    ssim: float = Field(description="SSIM medio (Wang et al. 2004): 1 = "
                                    "idéntica; cuanto más bajo, peor.",
                        examples=[0.9788])


class BattleOut(BaseModel):
    """Resultado de ``POST /battle``: JPEG vs JPEG 2000 con el mismo
    tamaño objetivo, en escala de grises."""

    target_bytes: int = Field(description="Tamaño objetivo pedido, en "
                                          "bytes.", examples=[30000])
    width: int = Field(description="Ancho de la imagen en píxeles.",
                       examples=[1138])
    height: int = Field(description="Alto de la imagen en píxeles.",
                        examples=[1161])
    raw_size_bytes: int = Field(description="Tamaño sin comprimir: 1 byte "
                                            "por píxel (gris).",
                                examples=[1321218])
    jpeg: CodecResultOut = Field(description="Resultado de JPEG.")
    jpeg2000: CodecResultOut = Field(description="Resultado de JPEG 2000.")
    winner_psnr: Ganador = Field(
        description=(
            "Ganador en PSNR. Si solo un codec cabe en el objetivo, gana "
            "ese; si no, el de PSNR más alto; \"tie\" si empatan."
        ),
        examples=["jpeg2000"],
    )
    winner_ssim: Ganador = Field(description="Ganador en SSIM (mismas "
                                             "reglas que winner_psnr).",
                                 examples=["jpeg2000"])


# --- POST /video/info (S2, ex4) ----------------------------------------------
# Todo lo que viene de ffprobe puede faltar (p. ej. un MKV no guarda el
# bitrate de cada pista): por eso casi todos los campos son "X | None".

class ContainerInfoOut(BaseModel):
    """El contenedor (sección ``format`` de ffprobe)."""

    format_name: str | None = Field(
        description="Formato del contenedor según ffprobe (los demuxers "
                    "que lo leen, separados por comas).",
        examples=["mov,mp4,m4a,3gp,3g2,mj2"],
    )
    format_long_name: str | None = Field(description="Nombre largo del "
                                                     "formato.",
                                         examples=["QuickTime / MOV"])
    duration_s: float | None = Field(description="Duración en segundos.",
                                     examples=[20.011])
    size_bytes: int | None = Field(description="Tamaño del archivo en "
                                               "bytes.",
                                   examples=[2054511])
    bit_rate: int | None = Field(description="Bitrate total (todas las "
                                             "pistas + contenedor), en "
                                             "bits por segundo.",
                                 examples=[821366])
    nb_streams: int | None = Field(description="Número de pistas (vídeo, "
                                               "audio, subtítulos...).",
                                   examples=[2])


class VideoStreamInfoOut(BaseModel):
    """La primera pista de vídeo."""

    codec_name: str | None = Field(description="Codec de vídeo.",
                                   examples=["h264"])
    codec_long_name: str | None = Field(
        description="Nombre largo del codec.",
        examples=["H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10"],
    )
    profile: str | None = Field(description="Perfil del codec: qué "
                                            "herramientas de codificación "
                                            "usa.",
                                examples=["Constrained Baseline"])
    level: int | None = Field(
        description="Nivel tal cual lo da ffprobe (en H.264, el nivel x10: "
                    "13 = 1.3). Límites de resolución, fps y bitrate que "
                    "tiene que aguantar el decodificador.",
        examples=[13],
    )
    width: int | None = Field(description="Ancho en píxeles.",
                              examples=[320])
    height: int | None = Field(description="Alto en píxeles.",
                               examples=[180])
    fps: float | None = Field(description="Fotogramas por segundo medios "
                                          "(desde avg_frame_rate).",
                              examples=[24.0])
    pix_fmt: str | None = Field(description="Formato de píxel (espacio de "
                                            "color, submuestreo de croma y "
                                            "bits por muestra).",
                                examples=["yuv420p"])
    bit_rate: int | None = Field(description="Bitrate del vídeo, en bits "
                                             "por segundo.",
                                 examples=[656143])
    nb_frames: int | None = Field(description="Número de fotogramas.",
                                  examples=[480])


class AudioStreamInfoOut(BaseModel):
    """La primera pista de audio."""

    codec_name: str | None = Field(description="Codec de audio.",
                                   examples=["aac"])
    sample_rate: int | None = Field(description="Frecuencia de muestreo "
                                                "en Hz.",
                                    examples=[48000])
    channels: int | None = Field(description="Número de canales.",
                                 examples=[2])
    channel_layout: str | None = Field(description="Disposición de los "
                                                   "canales.",
                                       examples=["stereo"])
    bit_rate: int | None = Field(description="Bitrate del audio, en bits "
                                             "por segundo.",
                                 examples=[160874])


class VideoInfoOut(BaseModel):
    """Respuesta de ``POST /video/info``: resumen de ``ffprobe``."""

    container: ContainerInfoOut = Field(description="El contenedor.")
    video: VideoStreamInfoOut = Field(description="La primera pista de "
                                                  "vídeo.")
    audio: AudioStreamInfoOut | None = Field(description="La primera "
                                                         "pista de audio; "
                                                         "null si no hay.")


# --- POST /video/tracks (S2, ex6) --------------------------------------------

class TrackOut(BaseModel):
    """Una pista (stream) del contenedor."""

    index: int | None = Field(description="Posición de la pista en el "
                                          "contenedor (la de -map 0:N).",
                              examples=[1])
    type: str | None = Field(description="Tipo de pista según ffprobe: "
                                         "video, audio, subtitle, data o "
                                         "attachment.",
                             examples=["audio"])
    codec: str | None = Field(description="Códec de la pista.",
                              examples=["aac"])
    codec_long_name: str | None = Field(description="Nombre largo del "
                                                    "códec.",
                                        examples=["AAC (Advanced Audio "
                                                  "Coding)"])
    language: str | None = Field(description="Idioma (ISO 639-2); null si "
                                             "no tiene o es \"und\".",
                                 examples=["eng"])
    title: str | None = Field(description="Título de la pista (etiqueta "
                                          "title o, en MP4, name).",
                              examples=["AAC mono"])
    channels: int | None = Field(description="Canales (solo audio).",
                                 examples=[1])
    width: int | None = Field(description="Ancho en píxeles (solo "
                                          "vídeo).",
                              examples=[None])
    height: int | None = Field(description="Alto en píxeles (solo "
                                           "vídeo).",
                               examples=[None])


class VideoTracksOut(BaseModel):
    """Respuesta de ``POST /video/tracks``: las pistas del archivo."""

    total: int = Field(description="Número de pistas.", examples=[4])
    by_type: dict[str, int] = Field(description="Cuántas pistas hay de "
                                                "cada tipo.",
                                    examples=[{"video": 1, "audio": 3}])
    tracks: list[TrackOut] = Field(description="Las pistas, en el orden "
                                               "del contenedor.")


# --- POST /video/gop (S2, ex9) -----------------------------------------------

class GopFrameOut(BaseModel):
    """Un fotograma, en orden de presentación."""

    n: int = Field(description="Posición del fotograma (0 = el primero).",
                   examples=[0])
    type: str = Field(description="Tipo de fotograma según el decoder: I, "
                                  "P o B (\"?\" si no lo sabe).",
                      examples=["I"])
    size: int = Field(description="Bytes del fotograma comprimido "
                                  "(pkt_size).",
                      examples=[15829])
    key_frame: bool = Field(description="Si se puede empezar a "
                                        "decodificar en él.",
                            examples=[True])
    time: float | None = Field(description="Instante en que se muestra, "
                                           "en segundos.",
                               examples=[0.0])


class GopTypeOut(BaseModel):
    """Cuántos fotogramas hay de un tipo y cuánto ocupan."""

    count: int = Field(description="Número de fotogramas de este tipo.",
                       examples=[40])
    avg_size: float | None = Field(description="Tamaño medio en bytes; "
                                               "null si no hay ninguno.",
                                   examples=[15829.0])
    total_size: int = Field(description="Suma de sus tamaños, en bytes.",
                            examples=[633162])


class GopSummaryOut(BaseModel):
    """Resumen del GOP."""

    total_frames: int = Field(description="Número de fotogramas.",
                              examples=[480])
    total_size: int = Field(description="Bytes de todos los fotogramas "
                                        "(solo el vídeo, sin audio ni "
                                        "contenedor).",
                            examples=[1640359])
    by_type: dict[str, GopTypeOut] = Field(
        description="Resumen de los I, P y B (siempre las tres claves).")
    i_positions: list[int] = Field(description="Posiciones de los "
                                               "fotogramas I.",
                                   examples=[[0, 12, 24]])
    gop_lengths: list[int] = Field(description="Longitud de cada GOP: de "
                                               "un I al siguiente (el "
                                               "último, hasta el final).",
                                   examples=[[12, 12, 12]])


class VideoGopOut(BaseModel):
    """Respuesta de ``POST /video/gop``: tipo y tamaño de cada
    fotograma."""

    sequence: str = Field(description="Tipo de cada fotograma, uno por "
                                      "carácter, en orden de "
                                      "presentación.",
                          examples=["IPPPPPPPPPPPIPPP"])
    frames: list[GopFrameOut] = Field(description="Los fotogramas.")
    summary: GopSummaryOut = Field(description="Resumen por tipo y GOPs.")


# --- POST /video/hls (P2, ex5) -----------------------------------------------

class RenditionOut(BaseModel):
    """Una versión de la ladder dentro de un stream."""

    name: str = Field(description="Nombre.", examples=["720p"])
    height: int = Field(description="Alto en píxeles.", examples=[720])
    target_kbps: int = Field(description="Bitrate pedido, en kb/s.",
                             examples=[1800])
    size_bytes: int = Field(description="Lo que ocupan todos sus trozos.",
                            examples=[5_600_000])


class StreamOut(BaseModel):
    """Respuesta de ``POST /video/hls``: el stream y dónde verlo."""

    id: str = Field(description="Id del stream.",
                    examples=["0b0f1c2d3e4f5a6b7c8d9e0f1a2b3c4d"])
    master_url: str = Field(description="Ruta de la playlist maestra.")
    player_url: str = Field(description="Ruta del reproductor.")
    renditions: list[RenditionOut] = Field(
        description="Versiones, de mayor a menor.")


# --- Trabajos en segundo plano (P2, ex6) -------------------------------------

class JobOutput(str, Enum):
    """Qué se le puede pedir a ``POST /video/jobs``: un códec de
    ``/video/convert`` o la ladder en streaming de ``/video/hls``."""

    VP8 = "vp8"
    VP9 = "vp9"
    H265 = "h265"
    AV1 = "av1"
    LADDER = "ladder"


class JobResultOut(BaseModel):
    """Lo que ha salido de un trabajo."""

    url: str = Field(description="El vídeo convertido o, con la ladder, la "
                                 "playlist maestra.")
    media_type: str = Field(description="Tipo MIME de ``url``.",
                            examples=["video/webm"])
    size_bytes: int = Field(description="Tamaño (de todas las versiones).")
    stream_id: str | None = Field(default=None,
                                  description="Id del stream (ladder).")
    renditions: list[RenditionOut] = Field(
        default=[], description="Versiones de la ladder.")


class JobOut(BaseModel):
    """Estado de un trabajo."""

    id: str
    status: str = Field(description="queued, running, done o error.",
                        examples=["running"])
    progress: float = Field(description="De 0 a 100.", examples=[42.5])
    elapsed_s: float = Field(description="Segundos trabajando.")
    error: str | None = Field(default=None, description="Qué ha fallado.")
    result: JobResultOut | None = None


# --- Volumen (P2, ex7) -------------------------------------------------------

class LoudnessOut(BaseModel):
    """Respuesta de ``POST /video/loudness``."""

    integrated_lufs: float = Field(description="Volumen medio percibido, en "
                                               "LUFS.", examples=[-30.8])
    range_lu: float = Field(description="Rango de volumen (LRA), en LU.",
                            examples=[4.2])
    true_peak_dbtp: float = Field(description="Pico real, en dBTP.",
                                  examples=[-9.3])
