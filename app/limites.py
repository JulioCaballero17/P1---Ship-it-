"""Límites de la API contra abusos (ejercicio 10: "AI as attacker").

En el ejercicio 10 atacamos la API (ver AI_ATTACKS.md) y funcionaron tres
ataques. Aquí están las defensas, en un solo sitio:

1. **Tamaño máximo del cuerpo de la petición** (``LimiteCuerpo``): un
   archivo de 300 MB se cargaba entero en memoria aunque luego diera 400.
   Ahora, a partir de ``MAX_BYTES`` se corta y se responde 413.
2. **Píxeles máximos** (``comprobar_pixeles``): un PNG de 77 KB de
   9000x9000 en negro (una "bomba de descompresión") tenía a la API 89 s al
   100 % de CPU y con 2,1 GB de RAM. Ahora se mira el tamaño en la
   CABECERA de la imagen, sin decodificarla, y si pasa de ``MAX_PIXELES``
   se responde 413 al momento. Las bombas todavía más grandes hacían que
   Pillow lanzara ``DecompressionBombError``, que no capturábamos: daba un
   500; ahora también es 413.
3. **Peticiones pesadas a la vez** (``limitar_concurrencia``): con 300
   peticiones a la vez, todos los hilos de la API se quedaban ocupados y
   ni /health respondía en 30 s. Ahora, como mucho ``MAX_PESADAS`` a la
   vez; las demás reciben 503 al momento (con ``Retry-After``) en vez de
   hacer cola y bloquearlo todo.

Los valores se pueden cambiar con variables de entorno (se leen al
arrancar la API).

**S2, ex5: límite propio para los vídeos.** Los 20 MB están pensados para
imágenes, pero el ex5 pide recortar Big Buck Bunny COMPLETO
(``media/bbb.mp4``, 62 MB): con 20 MB daría 413. Las rutas que empiezan
por ``/video/`` tienen su propio límite, ``MAX_VIDEO_BYTES`` (100 MB por
defecto, variable ``MAX_VIDEO_UPLOAD_BYTES``); el resto de la API sigue
con 20 MB. Por qué así y no subiendo el límite general:

- Las imágenes no necesitan más: un PNG de 100 MB solo serviría para
  atacar (``comprobar_pixeles`` mira los píxeles, pero el archivo ya se
  habría recibido y guardado entero).
- 100 MB da margen sobre los 62 MB de BBB sin abrir la puerta a vídeos
  enormes. Coste en memoria de la API: el cuerpo se guarda en un temporal
  (``/tmp``, que en Docker es memoria), luego se lee entero y se escribe
  en el volumen; unos 2-3 veces el archivo por petición. Con
  ``MAX_PESADAS`` = 4 a la vez, ~1,2 GB en el peor caso, dentro de los
  2,5 GB del contenedor de la API.
- Se decide por la RUTA (``scope["path"]``), que se conoce antes de leer
  el cuerpo: así se sigue cortando con 413 sin leer ni un byte de más.

Fuentes:
    - ASGI (scope, receive, send):
      https://asgi.readthedocs.io/en/latest/specs/www.html
    - Middleware ASGI "puro" en Starlette:
      https://www.starlette.io/middleware/#pure-asgi-middleware
    - 413 Content Too Large y 503 + Retry-After (RFC 9110, secciones
      15.5.14 y 15.6.4): https://www.rfc-editor.org/rfc/rfc9110
    - Bombas de descompresión en Pillow (``MAX_IMAGE_PIXELS``,
      ``DecompressionBombError``):
      https://pillow.readthedocs.io/en/stable/reference/Image.html#PIL.Image.open
    - Dependencias con yield en FastAPI:
      https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/
"""

import json
import os
from collections.abc import AsyncIterator, Awaitable, Callable
from io import BytesIO
from typing import Any

from fastapi import HTTPException
from PIL import Image

# --- Valores (configurables por variable de entorno) ----------------------

# 20 MB por petición. La foto del S1 pesa 68 KB; una foto de móvil en JPEG,
# unos pocos MB. Un PNG de 2048x2048 en color sin comprimir bien, ~12 MB.
MAX_BYTES = int(os.environ.get("MAX_UPLOAD_BYTES", 20 * 1024 * 1024))

# S2, ex5: 100 MB por petición en las rutas /video/ (ver arriba). BBB
# completo (320x180, ~10 min) pesa 62 MB.
MAX_VIDEO_BYTES = int(os.environ.get("MAX_VIDEO_UPLOAD_BYTES",
                                     100 * 1024 * 1024))

# Prefijo de las rutas que usan MAX_VIDEO_BYTES (el del router de vídeo).
PREFIJO_VIDEO = "/video/"

# 4 megapíxeles (2048 x 2048), unas 3 veces la foto del S1 (1138 x 1161).
# Medido en el ex10: con 16 MP, /battle llegaba a 1,7 GB de RAM y
# /jpeg/encode tardaba 20 s; con 4 MP es ~4 veces menos.
MAX_PIXELES = int(os.environ.get("MAX_IMAGE_PIXELS", 2048 * 2048))

# Peticiones pesadas (las que procesan imágenes) a la vez. FastAPI tiene 40
# hilos para los endpoints "def"; dejamos de sobra para /health y /color.
MAX_PESADAS = int(os.environ.get("MAX_HEAVY_REQUESTS", 4))

# Segundos que recomendamos esperar al cliente al darle un 503.
REINTENTAR_EN = "5"


# --- 1. Tamaño del cuerpo --------------------------------------------------

class _CuerpoDemasiadoGrande(Exception):
    """Se lanza desde ``receive`` cuando el cuerpo se pasa de ``MAX_BYTES``
    (solo se usa dentro de este módulo)."""


async def _responder_413(send: Callable[[dict], Awaitable[None]],
                         limite: int) -> None:
    """Manda a mano (ASGI) una respuesta 413 en JSON, con el mismo formato
    ``{"detail": ...}`` que los errores de FastAPI."""
    cuerpo = json.dumps({
        "detail": f"El archivo es demasiado grande (máximo "
                  f"{limite // (1024 * 1024)} MB)."
    }, ensure_ascii=False).encode("utf-8")
    cabeceras = [(b"content-type", b"application/json; charset=utf-8"),
                 (b"content-length", str(len(cuerpo)).encode())]
    await send({"type": "http.response.start", "status": 413,
                "headers": cabeceras})
    await send({"type": "http.response.body", "body": cuerpo})


class LimiteCuerpo:
    """Middleware ASGI que corta las peticiones de más de ``max_bytes``
    (o de ``max_bytes_video`` si la ruta empieza por ``/video/``).

    - Si la petición dice cuánto ocupa (cabecera ``Content-Length``) y se
      pasa, 413 sin leer ni un byte del cuerpo.
    - Si no lo dice (envío "chunked") o miente, se van contando los bytes
      a medida que llegan y, en cuanto se pasa, se deja de leer y se
      responde 413.

    Va ANTES de FastAPI, así que protege también a los endpoints JSON
    (/color) y al parser de formularios, que si no guardaría el archivo
    entero en un temporal antes de llegar a nuestro código.
    """

    def __init__(self, app: Any, max_bytes: int = MAX_BYTES,
                 max_bytes_video: int = MAX_VIDEO_BYTES) -> None:
        self.app = app
        self.max_bytes = max_bytes
        self.max_bytes_video = max_bytes_video

    def limite_para(self, ruta: str) -> int:
        """Bytes máximos para una ruta: el de vídeo (S2, ex5) o el normal.

        Args:
            ruta: La ruta de la petición (``scope["path"]``).

        Returns:
            ``max_bytes_video`` si empieza por ``/video/``; si no,
            ``max_bytes``.
        """
        if ruta.startswith(PREFIJO_VIDEO):
            return self.max_bytes_video
        return self.max_bytes

    async def __call__(self, scope: dict, receive: Callable,
                       send: Callable) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        limite = self.limite_para(scope.get("path", ""))
        cabeceras = dict(scope.get("headers", []))
        declarado = cabeceras.get(b"content-length", b"")
        if declarado.isdigit() and int(declarado) > limite:
            await _responder_413(send, limite)
            return

        recibidos = 0
        excedido = False
        respuesta_empezada = False

        async def receive_con_limite() -> dict:
            nonlocal recibidos, excedido
            mensaje = await receive()
            if mensaje["type"] == "http.request":
                recibidos += len(mensaje.get("body", b""))
                if recibidos > limite:
                    excedido = True
                    raise _CuerpoDemasiadoGrande
            return mensaje

        async def send_vigilado(mensaje: dict) -> None:
            nonlocal respuesta_empezada
            # Si nos hemos pasado, NO dejamos salir la respuesta de la app:
            # FastAPI captura nuestra excepción al leer el formulario y la
            # convierte en un 400 ("There was an error parsing the body").
            # La tiramos y abajo mandamos nuestro 413, que es lo correcto.
            if excedido:
                return
            if mensaje["type"] == "http.response.start":
                respuesta_empezada = True
            await send(mensaje)

        try:
            await self.app(scope, receive_con_limite, send_vigilado)
        except _CuerpoDemasiadoGrande:
            pass
        if excedido and not respuesta_empezada:
            await _responder_413(send, limite)


# --- 2. Píxeles ------------------------------------------------------------

def comprobar_pixeles(datos: bytes, maximo: int | None = None) -> None:
    """Comprueba el tamaño de la imagen SIN decodificarla.

    ``Image.open`` es "perezoso": solo lee la cabecera (formato y tamaño);
    los píxeles no se decodifican hasta ``load()``. Así una bomba de
    descompresión se descarta en microsegundos, sin gastar memoria.

    Si no se puede abrir (no es una imagen, está vacía...), no hace nada:
    lo detectará después el código de cada endpoint y dará su 400 de
    siempre.

    Args:
        datos: Bytes del archivo subido.
        maximo: Píxeles máximos (ancho x alto). Si es ``None``, se usa
            ``MAX_PIXELES`` en el momento de la llamada (así los tests lo
            pueden cambiar con monkeypatch).

    Raises:
        HTTPException: 413 si la imagen tiene más de ``maximo`` píxeles, o
            si Pillow la considera una bomba de descompresión.
    """
    if maximo is None:
        maximo = MAX_PIXELES
    try:
        with Image.open(BytesIO(datos)) as img:
            ancho, alto = img.size
    except Image.DecompressionBombError:
        # Más del doble de Image.MAX_IMAGE_PIXELS (~179 MP): Pillow ni
        # siquiera la abre. Antes esto llegaba sin capturar -> 500.
        raise HTTPException(status_code=413, detail=_texto_pixeles(maximo))
    except (OSError, ValueError):
        return
    if ancho * alto > maximo:
        raise HTTPException(status_code=413, detail=_texto_pixeles(maximo))


def _texto_pixeles(maximo: int) -> str:
    """Mensaje del 413 por píxeles."""
    return (f"La imagen es demasiado grande: como mucho {maximo} píxeles "
            f"(por ejemplo 2048x2048). Redúcela antes de subirla.")


# --- 3. Peticiones pesadas a la vez -----------------------------------------

# Cuántas peticiones pesadas hay en marcha. Es un entero normal porque la
# dependencia es "async def": FastAPI la ejecuta en el bucle de eventos, que
# es UN solo hilo, así que no hay dos peticiones tocándolo a la vez.
_en_curso = 0


async def limitar_concurrencia() -> AsyncIterator[None]:
    """Dependencia de FastAPI: deja pasar como mucho ``MAX_PESADAS``
    peticiones pesadas a la vez; las demás, 503 inmediato.

    Se usa con ``dependencies=[Depends(limitar_concurrencia)]`` en los
    endpoints que procesan imágenes. Con ``yield``: lo de antes se ejecuta
    al llegar la petición y lo del ``finally``, al terminar (aunque haya
    error).

    Raises:
        HTTPException: 503 con ``Retry-After`` si ya hay ``MAX_PESADAS`` en
            marcha.
    """
    global _en_curso
    if _en_curso >= MAX_PESADAS:
        raise HTTPException(
            status_code=503,
            detail="La API está ocupada procesando otras imágenes. "
                   "Vuelve a intentarlo en unos segundos.",
            headers={"Retry-After": REINTENTAR_EN},
        )
    _en_curso += 1
    try:
        yield
    finally:
        _en_curso -= 1
