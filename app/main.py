"""Punto de entrada de la API de practice1 (JPEG as a Service).

Aquí solo se crea la app, se deja ``GET /health`` y se registran los
routers (ejercicio 4). Cada router vive en ``app/routers/`` y agrupa sus
endpoints:

- ``/color/...`` -> ``app/routers/color.py``
- ``/image/...`` -> ``app/routers/image.py``
- ``/jpeg/...``  -> ``app/routers/jpeg.py``
- ``/battle``    -> ``app/routers/battle.py`` (ejercicio 6)
- ``/video/...`` -> ``app/routers/video.py`` (S2, desde el ex2)

Para arrancarla en local (desde la raíz del repo)::

    uvicorn app.main:app --reload

Fuentes:
    - Primeros pasos con FastAPI:
      https://fastapi.tiangolo.com/tutorial/first-steps/
    - Metadatos de la app (title, version, description):
      https://fastapi.tiangolo.com/tutorial/metadata/
    - Bigger Applications (``APIRouter`` e ``include_router``):
      https://fastapi.tiangolo.com/tutorial/bigger-applications/
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.limites import LimiteCuerpo
from app.routers import battle, color, image, jobs, jpeg, stream, video

# Instancia principal de la aplicación. uvicorn busca esta variable
# cuando le decimos "app.main:app" (paquete app -> módulo main -> variable
# app). El título, la versión y la descripción aparecen en /docs y en
# /openapi.json, que FastAPI genera automáticamente.
app = FastAPI(
    title="practice1 – JPEG as a Service",
    version="0.1.0",
    description=(
        "API de la práctica P1 de codificación de vídeo (UPF). "
        "Convierte poco a poco el mini-JPEG del seminario S1 en un "
        "servicio con FastAPI y Docker."
    ),
)

# Ejercicio 10 (AI_ATTACKS.md): ningún cuerpo de petición de más de 20 MB
# (100 MB en /video/, desde el ex5 del S2: ver app/limites.py).
# Es un middleware: se ejecuta ANTES que cualquier endpoint, así que un
# archivo enorme se corta sin llegar a guardarse ni a leerse entero.
# https://fastapi.tiangolo.com/advanced/middleware/
app.add_middleware(LimiteCuerpo)


# El decorador registra la función como manejador de las peticiones
# GET a la ruta /health. "tags" solo sirve para agruparla en /docs.
# Ejercicio 10 (AI_ATTACKS.md, A12): "async def" y no "def". Los endpoints
# "def" se ejecutan en un grupo de 40 hilos; con 300 peticiones pesadas a
# la vez estaban todos ocupados y /health se quedaba esperando su turno
# (más de 30 s sin responder, y el healthcheck de Docker daba la API por
# muerta). Con "async def" se responde directamente en el bucle de
# eventos, sin esperar a ningún hilo. Es seguro porque no hace nada que
# bloquee.
# https://fastapi.tiangolo.com/async/#path-operation-functions
@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    """Comprobación de vida (health check) del servicio.

    Sirve para saber, sin hacer nada costoso, que la API está levantada y
    responde. Docker, docker-compose o un balanceador pueden llamarla
    periódicamente.

    Returns:
        dict[str, str]: Siempre ``{"status": "ok"}``. FastAPI convierte
        el diccionario a JSON automáticamente.
    """
    return {"status": "ok"}


# Ejercicio 4: registramos los routers. include_router copia en la app
# todas las rutas del router (con su prefix y sus tags), así que es como
# si estuvieran definidas aquí, pero cada grupo vive en su propio archivo.
app.include_router(color.router)
app.include_router(image.router)
app.include_router(jpeg.router)
app.include_router(battle.router)
# S2 (MPEG-4 Lab): endpoints de vídeo, a partir del ex2.
app.include_router(video.router)
# P2, ex5: streams HLS y reproductor.
app.include_router(stream.router)
# P2, ex6: trabajos en segundo plano y la web (GET / está en stream.py).
app.include_router(jobs.router)
app.mount("/static", StaticFiles(directory=stream.ESTATICOS), name="static")
