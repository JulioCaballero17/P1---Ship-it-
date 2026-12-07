"""Punto de entrada de la API de practice1 (JPEG as a Service).

De momento (ejercicio 1) solo expone ``GET /health``. Los endpoints de
procesado de imagen llegarán en ejercicios posteriores.

Para arrancarla en local (desde la raíz del repo)::

    uvicorn app.main:app --reload

Fuentes:
    - Primeros pasos con FastAPI:
      https://fastapi.tiangolo.com/tutorial/first-steps/
    - Metadatos de la app (title, version, description):
      https://fastapi.tiangolo.com/tutorial/metadata/
"""

from fastapi import FastAPI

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


# El decorador registra la función como manejador de las peticiones
# GET a la ruta /health. "tags" solo sirve para agruparla en /docs.
@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    """Comprobación de vida (health check) del servicio.

    Sirve para saber, sin hacer nada costoso, que la API está levantada y
    responde. Docker, docker-compose o un balanceador pueden llamarla
    periódicamente.

    Returns:
        dict[str, str]: Siempre ``{"status": "ok"}``. FastAPI convierte
        el diccionario a JSON automáticamente.
    """
    return {"status": "ok"}
