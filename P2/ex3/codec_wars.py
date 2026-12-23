"""Codec Wars (P2, ex3), parte 1: codificar y medir tiempo y tamaño.

Convierte ``media/bbb_20s.mp4`` a los cuatro códecs a través de la API
(``POST /video/convert``) y guarda los vídeos en ``media/ex3/`` y las
medidas en ``P2/ex3/medidas.json``. La calidad la mide ``vmaf.py``.

Mismo bitrate de verdad: ``-b:v`` es un objetivo y cada encoder se desvía
a su manera (en el ex2, H.265 se pasó un 16 %). Por eso se mide el bitrate
real del vídeo con ``POST /video/gop`` y se corrige lo que se pide hasta
quedar a menos de un ``MARGEN`` del objetivo.

Tiempo: mediana de ``REPETICIONES`` peticiones completas (subir, comprobar,
codificar y descargar). El worker mira la cola cada 0,5 s, así que
diferencias de menos de medio segundo no significan nada.

Uso, desde la raíz del repo y con la API arrancada::

    docker compose run --rm --no-deps -v "${PWD}:/repo" \\
        --entrypoint python api /repo/P2/ex3/codec_wars.py

(en PowerShell, en una sola línea y sin la barra)

Solo usa la biblioteca estándar.
Fuente (multipart/form-data): https://www.rfc-editor.org/rfc/rfc7578
"""

import json
import os
import statistics
import time
import urllib.request
import uuid
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
ENTRADA = RAIZ / "media" / "bbb_20s.mp4"
CARPETA = RAIZ / "media" / "ex3"
API = os.environ.get("API", "http://api:8000")

CODECS = {"vp8": "webm", "vp9": "webm", "h265": "mp4", "av1": "webm"}
OBJETIVOS = (150, 300, 500)     # kb/s reales de vídeo
MARGEN = 0.02
INTENTOS = 8
REPETICIONES = 3
FPS = 24


def enviar(ruta: str, archivo: bytes, **campos) -> tuple[bytes, float]:
    """POST multipart con un archivo; devuelve la respuesta y los segundos
    que ha tardado."""
    limite = uuid.uuid4().hex
    partes = [f'--{limite}\r\nContent-Disposition: form-data; '
              f'name="{k}"\r\n\r\n{v}\r\n'.encode()
              for k, v in campos.items()]
    partes += [f'--{limite}\r\nContent-Disposition: form-data; '
               f'name="file"; filename="v"\r\n\r\n'.encode(),
               archivo, f"\r\n--{limite}--\r\n".encode()]
    peticion = urllib.request.Request(
        API + ruta, data=b"".join(partes),
        headers={"Content-Type": f"multipart/form-data; boundary={limite}"})
    inicio = time.perf_counter()
    with urllib.request.urlopen(peticion, timeout=120) as respuesta:
        datos = respuesta.read()
    return datos, time.perf_counter() - inicio


def bitrate_real(video: bytes) -> float:
    """kb/s de la pista de vídeo, sin audio ni contenedor."""
    resumen = json.loads(enviar("/video/gop", video)[0])["summary"]
    segundos = resumen["total_frames"] / FPS
    return resumen["total_size"] * 8 / segundos / 1000


def calibrar(original: bytes, codec: str, objetivo: int) -> tuple:
    """Busca el bitrate que hay que PEDIR para que salga ``objetivo``.

    Devuelve ``(pedido, real, vídeo, tiempo)`` del intento más cercano.
    """
    pedido, mejor = objetivo, None
    for _ in range(INTENTOS):
        video, segundos = enviar("/video/convert", original, codec=codec,
                                 bitrate=pedido)
        real = bitrate_real(video)
        if mejor is None or abs(real - objetivo) < abs(mejor[1] - objetivo):
            mejor = (pedido, real, video, segundos)
        if abs(real - objetivo) <= MARGEN * objetivo:
            break
        siguiente = max(50, round(pedido * objetivo / real))
        if siguiente == pedido:
            break
        pedido = siguiente
    return mejor


def main() -> None:
    CARPETA.mkdir(parents=True, exist_ok=True)
    original = ENTRADA.read_bytes()
    medidas = []
    for objetivo in OBJETIVOS:
        for codec, extension in CODECS.items():
            pedido, real, video, primero = calibrar(original, codec,
                                                    objetivo)
            tiempos = [primero] + [
                enviar("/video/convert", original, codec=codec,
                       bitrate=pedido)[1]
                for _ in range(REPETICIONES - 1)]
            nombre = f"{codec}_{objetivo}.{extension}"
            (CARPETA / nombre).write_bytes(video)
            medidas.append({
                "codec": codec, "objetivo_kbps": objetivo,
                "pedido_kbps": pedido, "real_kbps": round(real, 1),
                "bytes_video": round(real * 1000 / 8 * 20),
                "bytes_archivo": len(video), "archivo": nombre,
                "tiempos_s": [round(t, 2) for t in tiempos],
                "tiempo_s": round(statistics.median(tiempos), 2),
            })
            print(f"{codec:5} objetivo {objetivo} · pedido {pedido} · real "
                  f"{real:.0f} kb/s · {medidas[-1]['tiempo_s']:.2f} s",
                  flush=True)
    salida = Path(__file__).with_name("medidas.json")
    salida.write_text(json.dumps(medidas, indent=1) + "\n",
                      encoding="utf-8")
    print("Guardado en P2/ex3/medidas.json y media/ex3/")


if __name__ == "__main__":
    main()
