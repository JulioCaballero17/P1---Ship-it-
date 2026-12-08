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
#   - Imagen base oficial de Alpine: https://hub.docker.com/_/alpine
#   - Paquete ffmpeg de Alpine 3.24:
#     https://pkgs.alpinelinux.org/packages?name=ffmpeg&branch=v3.24
#   - apk add --no-cache:
#     https://wiki.alpinelinux.org/wiki/Alpine_Package_Keeper
#
# Ejercicio 9 (AI_REVIEW.md, P1, R13): antes la base era debian:bookworm-slim
# y "apt-get install ffmpeg" ocupaba 471 MB (Debian empaqueta ffmpeg con
# soporte para casi todo y arrastra muchísimas librerías). Ahora la base es
# Alpine, una distribución mínima pensada para contenedores (musl + busybox),
# y su paquete de ffmpeg es mucho más ligero. worker.sh es sh POSIX, así que
# funciona igual con el sh de busybox.

# Imagen base OFICIAL de Alpine, versión concreta (3.24), nunca "latest".
# No existe una imagen oficial de FFmpeg en Docker Hub, así que partimos de
# una base oficial y le instalamos el paquete ffmpeg de sus repos.
FROM alpine:3.24

# Instalamos FFmpeg:
#   apk add      -> el gestor de paquetes de Alpine (como apt-get).
#   --no-cache   -> descarga el índice de paquetes al vuelo y NO lo guarda
#                   en la imagen (equivale al "apt-get update" + "rm -rf
#                   /var/lib/apt/lists/*" que hacíamos en Debian).
# No fijamos la versión exacta del paquete por lo mismo que en Debian: el
# repo de Alpine 3.24 retira la versión vieja cuando sale un parche y el
# build dejaría de funcionar. La release 3.24 ya fija la rama de ffmpeg.
# https://github.com/hadolint/hadolint/wiki/DL3018
# hadolint ignore=DL3018
RUN apk add --no-cache ffmpeg

# Usuario normal (no root) con UID/GID 1000 y la carpeta /data, igual que
# antes (en Alpine los comandos son los de busybox, no useradd):
#   addgroup -g 1000 ffmpeg            -> grupo "ffmpeg" con GID 1000.
#   adduser -D -H -u 1000 -G ffmpeg    -> usuario "ffmpeg" con UID 1000 en
#                                         ese grupo, sin contraseña (-D) y
#                                         sin carpeta personal (-H).
#   -s /sbin/nologin                   -> no es un usuario para iniciar
#                                         sesión.
#   mkdir -p /data + chown             -> /data existe y es del UID 1000,
#                                         como en la imagen de la API (ver
#                                         el comentario del Dockerfile de
#                                         la raíz sobre el volumen).
# https://docs.docker.com/build/building/best-practices/#user
RUN addgroup -g 1000 ffmpeg \
    && adduser -D -H -u 1000 -G ffmpeg -s /sbin/nologin ffmpeg \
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
