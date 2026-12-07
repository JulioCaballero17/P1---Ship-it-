# Dockerfile del contenedor de FFmpeg de practice1 – ejercicio 2.
#
# Un contenedor cuyo ÚNICO trabajo es ejecutar FFmpeg: el ENTRYPOINT es el
# propio binario "ffmpeg", así que el contenedor se usa como si fuera el
# comando (todo lo que pongas después del nombre de la imagen son argumentos
# de ffmpeg).
#
# Construir (desde la raíz del repo; el build context es la carpeta ffmpeg/):
#   docker build -t practice1-ffmpeg ffmpeg/
# Ejecutar:
#   docker run --rm practice1-ffmpeg                  -> ffmpeg -version (CMD)
#   docker run --rm practice1-ffmpeg -version         -> lo mismo, explícito
#   docker run --rm -v "$PWD":/data practice1-ffmpeg -i foto.jpeg salida.png
#
# Ejercicio 5: la imagen lleva también ffmpeg/worker.sh (el worker de la
# cola de trabajos). El ENTRYPOINT sigue siendo "ffmpeg", así que todo lo de
# arriba funciona igual; es el docker-compose.yml el que sobrescribe el
# entrypoint para lanzar el worker.
#
# Fuentes:
#   - Referencia del Dockerfile: https://docs.docker.com/reference/dockerfile/
#   - Buenas prácticas (apt-get, USER...):
#     https://docs.docker.com/build/building/best-practices/
#   - Imagen base oficial de Debian: https://hub.docker.com/_/debian
#   - Paquete ffmpeg en Debian 12 "bookworm":
#     https://packages.debian.org/bookworm/ffmpeg

# Imagen base OFICIAL de Debian (Docker Official Image), release concreta
# "bookworm" (Debian 12), nunca "latest". Variante "slim": Debian sin
# documentación ni locales extra, mucho más pequeña.
# No existe una imagen oficial de FFmpeg en Docker Hub, así que partimos de
# una base oficial y le instalamos el paquete ffmpeg de los repos de Debian.
FROM debian:bookworm-slim

# Instalamos FFmpeg y limpiamos la caché de apt, TODO en una sola capa:
#   apt-get update             -> descarga la lista de paquetes (la imagen
#                                 base viene sin ella).
#   apt-get install -y         -> instala sin preguntar "¿continuar? [Y/n]".
#   --no-install-recommends    -> solo las dependencias obligatorias, no las
#                                 "recomendadas" (imagen más pequeña).
#   ffmpeg                     -> paquete que trae los binarios ffmpeg y
#                                 ffprobe (en bookworm, FFmpeg 5.1.x).
#   rm -rf /var/lib/apt/lists/* -> borra la lista de paquetes descargada en
#                                 el update: no hace falta en tiempo de
#                                 ejecución y ocupa decenas de MB.
# Va en el MISMO RUN porque cada instrucción crea una capa: si borráramos
# en otro RUN, los archivos seguirían ocupando sitio en la capa anterior.
# (Los .deb descargados ya los borra sola la imagen oficial de Debian con
# su configuración "docker-clean" de apt.)
# No fijamos la versión exacta del paquete (ffmpeg=7:5.1.x-...): Debian
# retira de sus mirrors la versión vieja al sacar un parche de seguridad y
# el build dejaría de funcionar. La release "bookworm" ya fija la rama 5.1.
# Por eso desactivamos ese aviso del linter (hadolint, regla DL3008):
# https://github.com/hadolint/hadolint/wiki/DL3008
# hadolint ignore=DL3008
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Creamos un usuario normal (no root) para ejecutar ffmpeg y la carpeta de
# trabajo /data, que le pertenece:
#   useradd --uid 1000         -> UID fijo y conocido (el típico del primer
#                                 usuario en Linux), útil para los permisos
#                                 del volumen compartido en el ex5.
#   --user-group               -> crea también un grupo "ffmpeg" (GID 1000).
#   --no-create-home           -> no necesita carpeta personal.
#   --shell /usr/sbin/nologin  -> no es un usuario para iniciar sesión.
#   mkdir -p /data + chown     -> /data existe y es del usuario ffmpeg, así
#                                 puede escribir ahí los archivos de salida.
# https://docs.docker.com/build/building/best-practices/#user
RUN useradd --uid 1000 --user-group --no-create-home \
        --shell /usr/sbin/nologin ffmpeg \
    && mkdir -p /data \
    && chown ffmpeg:ffmpeg /data

# Ejercicio 5: copiamos el worker de la cola a /usr/local/bin (la carpeta
# estándar para programas instalados a mano, que ya está en el PATH).
#   --chmod=0755 -> rwxr-xr-x: cualquiera (también el UID 1000) lo puede
#                   leer y ejecutar, pero solo root lo puede modificar.
#                   Así no depende de que el bit de ejecución llegue bien
#                   desde el Mac (aunque en git también está puesto).
#                   Necesita BuildKit, que es el builder por defecto de
#                   Docker Desktop y de "docker compose build".
# El dueño queda root (COPY no usa el USER): el usuario ffmpeg puede
# ejecutarlo pero no cambiarlo.
# El origen "worker.sh" es relativo al build context (la carpeta ffmpeg/).
# https://docs.docker.com/reference/dockerfile/#copy---chmod
COPY --chmod=0755 worker.sh /usr/local/bin/worker.sh

# Carpeta de trabajo: los comandos se ejecutan desde /data, así que las
# rutas relativas de ffmpeg ("-i foto.jpeg", "salida.png") se refieren a
# /data. Ahí montaremos una carpeta del Mac (-v "$PWD":/data) y, en el ex5,
# el volumen compartido con la API.
WORKDIR /data

# A partir de aquí todo (incluido el ffmpeg del ENTRYPOINT) corre como el
# usuario ffmpeg y no como root: si alguien abusara de ffmpeg (p. ej. con un
# archivo de entrada malicioso) tendría menos permisos dentro del contenedor.
# Usamos el UID:GID numérico (1000:1000 = usuario ffmpeg) en vez del nombre:
# así Docker no depende de /etc/passwd y queda claro qué UID escribirá en
# los volúmenes (recomendación de hadolint, regla DL3066).
USER 1000:1000

# El contenedor ES ffmpeg: forma "exec" (lista JSON), sin shell de por
# medio, así ffmpeg es el proceso principal (PID 1) y recibe directamente
# las señales de Ctrl+C / docker stop. Lo que se escriba tras el nombre de
# la imagen en "docker run" se le pasa como argumentos.
ENTRYPOINT ["ffmpeg"]

# Argumentos por defecto si no se pasa ninguno: "docker run --rm imagen"
# ejecuta "ffmpeg -version" (que es justo lo que pide el entregable).
# Si se pasan argumentos, sustituyen a este CMD (el ENTRYPOINT se queda).
CMD ["-version"]
