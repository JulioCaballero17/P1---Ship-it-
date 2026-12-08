# Dockerfile de practice1 (JPEG as a Service) – ejercicio 1.
#
# Construir:  docker build -t practice1 .
# Ejecutar:   docker run --rm -p 8000:8000 --name practice1 practice1
#
# Ejercicio 5: con "docker compose up" esta imagen es el servicio "api"
# (imagen practice1-api). Desde el ex5 corre como el usuario 1000:1000 (el
# mismo UID que el contenedor de FFmpeg) y trae la carpeta /data, donde se
# monta el volumen compartido. Se sigue pudiendo usar sola como arriba.
# OJO: esta imagen NO tiene ffmpeg; en compose lo ejecuta el otro
# contenedor (y usada sola, /image/* da 500 "ffmpeg no está instalado").
#
# Ejercicio 7: la imagen trae también los tests y lo necesario para
# ejecutarlos (pytest, pytest-cov, httpx2), para poder hacer:
#   docker compose run --rm api pytest
# (sustituye el CMD de uvicorn por "pytest"). Pesa unos MB más; lo
# revisamos en el ejercicio 9 (tamaño de la imagen).
#
# Fuentes:
#   - FastAPI en contenedores: https://fastapi.tiangolo.com/deployment/docker/
#   - Referencia del Dockerfile: https://docs.docker.com/reference/dockerfile/
#   - Caché de capas: https://docs.docker.com/build/cache/

# Imagen base oficial de Python, versión concreta (nunca "latest") y
# variante "slim" (Debian reducido: pesa mucho menos que la completa).
# 3.13 es la misma versión con la que se ha probado la API en local.
# Ejercicio 9 (AI_REVIEW.md, P1, R11): fijamos también la versión de
# Debian ("trixie", Debian 13). "3.13-slim" a secas cambió por debajo de
# bookworm a trixie sin que tocáramos nada; así no vuelve a pasar sin
# avisar, y seguimos recibiendo los parches de seguridad de trixie (por
# eso NO fijamos el digest @sha256, que congelaría la imagen para siempre).
# https://hub.docker.com/_/python
FROM python:3.13-slim-trixie

# Variables de entorno de Python:
#   PYTHONDONTWRITEBYTECODE=1 -> no genera archivos .pyc dentro del contenedor.
#   PYTHONUNBUFFERED=1        -> los print/logs salen al momento en
#                                "docker logs" en vez de quedarse en un buffer.
# https://docs.python.org/3/using/cmdline.html#environment-variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Directorio de trabajo dentro del contenedor. Se crea si no existe y todas
# las instrucciones siguientes (COPY, RUN, CMD) se ejecutan desde aquí.
WORKDIR /code

# 1) Copiamos SOLO los requirements e instalamos dependencias.
#    Así esta capa (la más lenta) queda en caché y solo se repite cuando
#    cambian los requirements, no cada vez que tocamos el código.
#    --no-cache-dir: pip no guarda los paquetes descargados (imagen más ligera).
#    Ejercicio 7: se instala requirements-test.txt, que incluye
#    requirements.txt (runtime) + pytest, pytest-cov y httpx2 (tests).
COPY requirements.txt requirements-test.txt ./
RUN pip install --no-cache-dir -r requirements-test.txt

# 2) Ahora sí, copiamos el código de la API (carpeta app/ -> /code/app).
#    Solo copiamos app/: los archivos del S1 y las imágenes no hacen falta
#    para que la API funcione.
COPY ./app ./app

# 3) Ejercicio 3: copiamos también services/ (la lógica del S1 migrada).
#    En el ejercicio 4 la API hará "from services... import ...", así que el
#    paquete tiene que estar dentro de la imagen, al lado de app/ (/code).
COPY ./services ./services

# 3b) Ejercicio 7: los tests y la configuración de pytest, para
#     "docker compose run --rm api pytest". pytest.ini ya activa la
#     cobertura (--cov) y falla si baja del 70 %.
#     - COVERAGE_FILE: coverage guarda sus datos en un archivo; por defecto
#       en /code, que es de root, y aquí corremos como 1000 -> lo mandamos
#       a /tmp, donde puede escribir cualquiera.
#     - PYTEST_ADDOPTS="-p no:cacheprovider": desactiva la caché de pytest
#       (.pytest_cache), que también intentaría escribir en /code.
#     https://coverage.readthedocs.io/en/latest/cmd.html#data-file
#     https://docs.pytest.org/en/stable/how-to/cache.html
COPY ./tests ./tests
COPY pytest.ini .
ENV COVERAGE_FILE=/tmp/.coverage \
    PYTEST_ADDOPTS="-p no:cacheprovider"

# 4) Ejercicio 5: usuario no root con UID/GID 1000 y la carpeta /data.
#    - useradd --uid 1000 --user-group -> usuario "api" con UID 1000 y su
#      grupo (GID 1000), los MISMOS números que el usuario del contenedor de
#      FFmpeg. En Linux los permisos van por número, no por nombre: así los
#      dos contenedores pueden leer y escribir los archivos del otro en el
#      volumen (las carpetas de mkdtemp son 0700, solo para su dueño).
#    - --no-create-home / --shell /usr/sbin/nologin: no es un usuario para
#      iniciar sesión, igual que en ffmpeg/Dockerfile.
#    - mkdir -p /data + chown 1000:1000 -> /data existe en la imagen y es
#      del UID 1000. Importante: cuando un volumen con nombre NUEVO (vacío)
#      se monta por primera vez, Docker le copia el contenido Y el dueño y
#      los permisos de esa carpeta de la imagen. Si esta imagen no tuviera
#      /data (o fuera de root) y la API montara el volumen antes que
#      FFmpeg, el volumen quedaría de root y el worker (UID 1000) no podría
#      escribir. Con /data de 1000 en LAS DOS imágenes da igual cuál llegue
#      primero.
#      https://docs.docker.com/engine/storage/volumes/#populate-a-volume-using-a-container
#    Se hace como root (todavía no hemos cambiado de usuario).
#    https://docs.docker.com/build/building/best-practices/#user
RUN useradd --uid 1000 --user-group --no-create-home \
        --shell /usr/sbin/nologin api \
    && mkdir -p /data \
    && chown 1000:1000 /data

# A partir de aquí (y al arrancar uvicorn) se corre como 1000:1000, no
# como root. Los archivos de /code son de root pero con permisos de
# lectura para todos, así que la API los puede leer (no necesita
# escribirlos: PYTHONDONTWRITEBYTECODE=1 evita los .pyc). En modo local,
# los temporales van a /tmp, donde puede escribir cualquiera.
# UID:GID numérico como en ffmpeg/Dockerfile (hadolint DL3066).
# https://docs.docker.com/reference/dockerfile/#user
USER 1000:1000

# Documenta que la app escucha en el puerto 8000 del contenedor.
# OJO: no abre el puerto hacia el Mac; eso lo hace "-p 8000:8000" en docker run.
EXPOSE 8000

# Comando que se ejecuta al arrancar el contenedor (forma "exec", en lista
# JSON, para que uvicorn reciba bien las señales de Ctrl+C / docker stop).
#   app.main:app  -> paquete app, módulo main.py, variable app.
#   --host 0.0.0.0 -> escucha en todas las interfaces de red del contenedor,
#                     no solo en su propio localhost (si no, desde fuera no
#                     se podría acceder).
#   --port 8000    -> el mismo puerto que EXPOSE y que el -p de docker run.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
