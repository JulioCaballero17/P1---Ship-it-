"""Los ataques del ejercicio 10 contra la API (ver AI_ATTACKS.md).

Lanza, uno detrás de otro, todos los ataques que probamos y dice, para cada
uno, qué ha respondido la API y si el ataque "funciona" (es decir, si la
API hace algo que no debería: tardar muchísimo, dar un 500, aceptar algo
que tendría que rechazar, dejar de responder...).

Solo usa la biblioteca estándar de Python (nada de Pillow, requests ni
curl), para poder lanzarlo desde cualquier sitio. Las imágenes de los
ataques (las "bombas") se fabrican aquí mismo con zlib.

Uso con la API levantada con docker compose, SIN instalar nada (un
contenedor de Python desechable, en la misma red que la API):

    docker run --rm --network practice1_default -v "${PWD}:/repo" \\
        python:3.13-slim-trixie \\
        python /repo/ataques/ataques.py --url http://api:8000

(en PowerShell, igual pero todo en una línea). O con Python instalado:

    python ataques/ataques.py --url http://localhost:8000

Fuentes:
    - Formato PNG (firma, chunks IHDR/IDAT/IEND, CRC):
      https://www.w3.org/TR/png-3/
    - multipart/form-data: https://www.rfc-editor.org/rfc/rfc7578
    - http.client (también el envío "chunked"):
      https://docs.python.org/3/library/http.client.html
    - ThreadPoolExecutor:
      https://docs.python.org/3/library/concurrent.futures.html
"""

import argparse
import http.client
import json
import struct
import time
import uuid
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

RAIZ = Path(__file__).resolve().parent.parent
FOTO = RAIZ / "s1" / "foto.jpeg"


# --- Fabricar archivos ------------------------------------------------------

def png_gris(ancho: int, alto: int, valor: int = 0) -> bytes:
    """PNG en escala de grises de ancho x alto, todo del mismo valor.

    Se comprime fila a fila con zlib, así que se pueden fabricar "bombas"
    enormes (20000x20000 = 400 megapíxeles) sin tener los 400 MB en
    memoria: todas las filas son iguales y comprimen muchísimo.
    """
    def chunk(tipo: bytes, datos: bytes) -> bytes:
        crc = zlib.crc32(tipo + datos) & 0xFFFFFFFF
        return struct.pack(">I", len(datos)) + tipo + datos + struct.pack(
            ">I", crc)

    # IHDR: ancho, alto, 8 bits, tipo de color 0 (gris), sin entrelazado.
    ihdr = struct.pack(">IIBBBBB", ancho, alto, 8, 0, 0, 0, 0)
    fila = b"\x00" + bytes([valor]) * ancho     # filtro 0 + píxeles
    comp = zlib.compressobj(9)
    idat = b"".join(comp.compress(fila) for _ in range(alto)) + comp.flush()
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", idat) + chunk(b"IEND", b""))


def multipart(campos: dict[str, str] | list[tuple[str, str]],
              archivo: tuple[str, bytes, str] | None = None
              ) -> tuple[bytes, str]:
    """Monta un cuerpo multipart/form-data. Los valores de los campos van
    TAL CUAL (curl -F interpreta ";" y "<", por eso en el ataque A8 nos
    engañó la primera vez)."""
    frontera = uuid.uuid4().hex
    partes = []
    items = campos.items() if isinstance(campos, dict) else campos
    for nombre, valor in items:
        partes.append(
            f"--{frontera}\r\nContent-Disposition: form-data; "
            f"name=\"{nombre}\"\r\n\r\n{valor}\r\n".encode())
    if archivo is not None:
        nombre_archivo, datos, tipo = archivo
        partes.append(
            f"--{frontera}\r\nContent-Disposition: form-data; name=\"file\"; "
            f"filename=\"{nombre_archivo}\"\r\nContent-Type: {tipo}\r\n\r\n"
            .encode() + datos + b"\r\n")
    partes.append(f"--{frontera}--\r\n".encode())
    return b"".join(partes), f"multipart/form-data; boundary={frontera}"


# --- Hacer peticiones -------------------------------------------------------

class Api:
    """Peticiones HTTP a la API con http.client (biblioteca estándar)."""

    def __init__(self, url: str) -> None:
        u = urlparse(url)
        self.host = u.hostname
        self.port = u.port or 80

    def peticion(self, metodo: str, ruta: str, cuerpo=None,
                 cabeceras: dict | None = None, chunked: bool = False,
                 timeout: float = 120) -> tuple[int, str, float]:
        """Hace una petición y devuelve (código, texto, segundos).
        Código 0 = no hubo respuesta (timeout o conexión cortada)."""
        conexion = http.client.HTTPConnection(self.host, self.port,
                                              timeout=timeout)
        inicio = time.perf_counter()
        try:
            conexion.request(metodo, ruta, body=cuerpo,
                             headers=cabeceras or {}, encode_chunked=chunked)
            r = conexion.getresponse()
            texto = r.read().decode("utf-8", "replace")
            return r.status, texto, time.perf_counter() - inicio
        except (OSError, http.client.HTTPException) as error:
            return 0, f"sin respuesta ({error})", time.perf_counter() - inicio
        finally:
            conexion.close()

    def subir(self, ruta: str, campos, archivo,
              **kw) -> tuple[int, str, float]:
        cuerpo, tipo = multipart(campos, archivo)
        return self.peticion("POST", ruta, cuerpo,
                             {"Content-Type": tipo}, **kw)


# --- Los ataques ------------------------------------------------------------

resultados: list[tuple[str, str, str]] = []


def apuntar(ataque: str, funciona: bool, detalle: str) -> None:
    """Guarda y enseña el resultado de un ataque."""
    estado = "FUNCIONA" if funciona else "no funciona"
    resultados.append((ataque, estado, detalle))
    print(f"[{estado:>11}] {ataque}: {detalle}", flush=True)


def lanzar(api: Api) -> None:
    png_ok = png_gris(64, 64, 120)
    foto = FOTO.read_bytes() if FOTO.exists() else png_gris(1138, 1161, 90)

    # A1: archivo enorme (300 MB), con y sin Content-Length.
    enorme = b"\x00" * (300 << 20)
    cod, _, t = api.subir("/jpeg/encode", {}, ("enorme.bin", enorme,
                                               "image/png"))
    apuntar("A1 300 MB con Content-Length", cod != 413,
            f"HTTP {cod} en {t:.2f} s")
    cuerpo, tipo = multipart({}, ("enorme.bin", enorme, "image/png"))
    trozos = (cuerpo[i:i + (1 << 20)] for i in range(0, len(cuerpo),
                                                     1 << 20))
    cod, _, t = api.peticion("POST", "/jpeg/encode", trozos,
                             {"Content-Type": tipo}, chunked=True)
    apuntar("A1b 300 MB sin Content-Length (chunked)", cod != 413,
            f"HTTP {cod} en {t:.2f} s")
    del enorme, cuerpo

    # A2 / A3: bombas de descompresión.
    bomba_grande = png_gris(20000, 20000)
    bomba_pequena = png_gris(9000, 9000)
    for nombre, bomba in (("A2 bomba 20000x20000", bomba_grande),
                          ("A3 bomba 9000x9000", bomba_pequena)):
        for ruta, campos in (("/jpeg/encode", {}),
                             ("/battle", {"target_bytes": "5000"}),
                             ("/image/resize", {"factor": "2"}),
                             ("/image/chroma", {"mode": "4:2:0"})):
            cod, _, t = api.subir(ruta, campos, ("b.png", bomba,
                                                 "image/png"))
            apuntar(f"{nombre} ({len(bomba) // 1024} KB) a {ruta}",
                    cod != 413 or t > 5, f"HTTP {cod} en {t:.2f} s")

    # A4: nombre de archivo con "../".
    for nombre in ("../../../../tmp/HACKEADO.png", "../../etc/passwd"):
        cod, _, t = api.subir("/image/resize", {"factor": "2"},
                              (nombre, png_ok, "image/png"))
        apuntar(f"A4 filename={nombre}", cod not in (200, 400),
                f"HTTP {cod} (el nombre no se usa para nada)")

    # A5: JPEG cortado.  A6: cabecera PNG + basura.  A7: lista HLS.
    otros = [("A5 JPEG cortado por la mitad", foto[:len(foto) // 2]),
             ("A6 cabecera PNG + basura",
              b"\x89PNG\r\n\x1a\n" + bytes(range(256)) * 20),
             ("A7 lista HLS que pide file:///etc/passwd",
              b"#EXTM3U\n#EXTINF:10.0,\nfile:///etc/passwd\n"
              b"#EXT-X-ENDLIST\n")]
    for nombre, datos in otros:
        cod, _, t = api.subir("/image/resize", {"factor": "2"},
                              ("x.png", datos, "image/png"))
        apuntar(nombre, cod != 400, f"HTTP {cod}")

    # A8: inyección en los campos del formulario.
    for ruta, campos in (("/image/chroma", {"mode": "4:2:0; rm -rf /"}),
                         ("/image/resize", {"factor": "2 -i /etc/passwd"}),
                         ("/image/resize", {"factor": "2\n-y"})):
        cod, _, t = api.subir(ruta, campos, ("x.png", png_ok, "image/png"))
        apuntar(f"A8 {ruta} {campos}", cod != 422, f"HTTP {cod}")

    # A9: 2000 campos en un formulario.
    campos = [("factor", "2")] + [(f"x{i}", "1") for i in range(2000)]
    cod, _, t = api.subir("/image/resize", campos,
                          ("x.png", png_ok, "image/png"))
    apuntar("A9 2000 campos en el formulario", cod not in (400, 413),
            f"HTTP {cod}")

    # A10: JSON de 27 MB en /color.
    grande = {"r": 1, "g": 2, "b": 3}
    grande.update({f"k{i}": i for i in range(1400000)})
    cuerpo = json.dumps(grande).encode()
    cod, _, t = api.peticion("POST", "/color/rgb-to-yuv", cuerpo,
                             {"Content-Type": "application/json"})
    apuntar(f"A10 JSON de {len(cuerpo) >> 20} MB a /color", cod != 413,
            f"HTTP {cod} en {t:.2f} s")

    # A11: valores raros en /color.
    for valor in ('{"r":1e308,"g":0,"b":0}', '{"r":1.5,"g":0,"b":0}',
                  '{"r":null,"g":0,"b":0}', "[1,2,3]"):
        cod, _, _ = api.peticion("POST", "/color/rgb-to-yuv",
                                 valor.encode(),
                                 {"Content-Type": "application/json"})
        apuntar(f"A11 /color {valor}", cod != 422, f"HTTP {cod}")

    # A12: 300 peticiones a la vez y, mientras, /health.
    def una(_: int) -> int:
        return api.subir("/image/resize", {"factor": "2"},
                         ("foto.jpeg", foto, "image/jpeg"), timeout=90)[0]

    with ThreadPoolExecutor(max_workers=300) as grupo:
        futuro = [grupo.submit(una, i) for i in range(300)]
        time.sleep(2)
        cod_h, _, t_h = api.peticion("GET", "/health", timeout=30)
        codigos = [f.result() for f in futuro]
    resumen = ", ".join(f"{codigos.count(c)} x {c}"
                        for c in sorted(set(codigos)))
    apuntar("A12 300 peticiones a la vez",
            cod_h != 200 or t_h > 5,
            f"/health durante el ataque: HTTP {cod_h} en {t_h:.2f} s; "
            f"respuestas: {resumen}")
    cod, _, _ = api.subir("/image/resize", {"factor": "2"},
                          ("foto.jpeg", foto, "image/jpeg"))
    apuntar("A12b petición normal después del ataque", cod != 200,
            f"HTTP {cod}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--url", default="http://localhost:8000",
                        help="URL de la API (por defecto %(default)s)")
    args = parser.parse_args()
    api = Api(args.url)
    cod, _, _ = api.peticion("GET", "/health", timeout=10)
    if cod != 200:
        raise SystemExit(f"La API no responde en {args.url} (HTTP {cod})")
    lanzar(api)
    funcionan = [r for r in resultados if r[1] == "FUNCIONA"]
    print(f"\n{len(resultados)} pruebas, {len(funcionan)} ataques que "
          f"funcionan.")


if __name__ == "__main__":
    main()
