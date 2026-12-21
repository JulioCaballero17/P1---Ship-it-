#!/bin/sh
# worker.sh – worker de la cola de trabajos de ffmpeg (ejercicio 5).
#
# Corre dentro del contenedor de FFmpeg (servicio "ffmpeg" del
# docker-compose.yml, que sobrescribe el ENTRYPOINT de la imagen para
# lanzar este script). La API (services/ffmpeg_runner.py, modo "volume")
# deja trabajos en la carpeta de cola del volumen compartido y este script:
#
#   1. Cada ~0.5 s busca archivos <id>.job en la cola.
#   2. Reclama cada uno con "mv <id>.job <id>.running" (atómico).
#   3. Lee los argumentos de ffmpeg, UNO POR LÍNEA, sin eval ni sh -c.
#   4. Ejecuta "ffmpeg -nostdin <argumentos>".
#   5. Deja <id>.done (contenido "0") o <id>.err (código de salida + final
#      del stderr), escrito también de forma atómica (temporal + mv).
#   6. Escribe una línea de log por trabajo en stdout
#      (se ve con "docker compose logs ffmpeg").
#   7. Con SIGTERM/SIGINT (docker compose down, Ctrl+C) termina enseguida.
#
# S2, ex4 (ffprobe): además de <id>.job (ffmpeg) acepta <id>.probe, que se
# ejecuta con "ffprobe <argumentos>". Si ffprobe acaba bien, su stdout se
# deja en <id>.out (temporal + mv) ANTES del <id>.done, para que la API lo
# lea. La EXTENSIÓN es lo único que elige el programa y solo hay dos
# posibles (lista blanca en "procesar"): el contenido del archivo nunca
# decide qué se ejecuta.
#
# Está en POSIX sh (no bash): la imagen es debian:bookworm-slim, donde
# /bin/sh es dash. Es la única pieza del proyecto que no es Python porque
# la imagen de FFmpeg no tiene Python y meterlo solo para este bucle la
# haría bastante más grande.
#
# Configuración (variables de entorno):
#   FFMPEG_JOBS_DIR  carpeta de la cola (por defecto /data/jobs). Se puede
#                    cambiar para probar el worker en local contra una
#                    carpeta temporal.
#
# Fuentes:
#   - Lenguaje del shell POSIX (expansión de parámetros, "set --", "$@",
#     globs, funciones): https://pubs.opengroup.org/onlinepubs/9799919799/utilities/V3_chap02.html
#   - "read" de POSIX (IFS= y -r):
#     https://pubs.opengroup.org/onlinepubs/9799919799/utilities/read.html
#   - "trap" de POSIX (y "wait" interrumpido por una señal con trap):
#     https://pubs.opengroup.org/onlinepubs/9799919799/utilities/V3_chap02.html#trap
#     https://pubs.opengroup.org/onlinepubs/9799919799/utilities/wait.html
#   - "mv" usa rename(), que es atómico dentro del mismo sistema de
#     archivos: https://pubs.opengroup.org/onlinepubs/9799919799/utilities/mv.html
#     https://pubs.opengroup.org/onlinepubs/9799919799/functions/rename.html
#   - Opción -nostdin de ffmpeg: https://ffmpeg.org/ffmpeg.html#Main-options
#   - ShellCheck (linter de scripts de shell): https://www.shellcheck.net/

# -u: usar una variable que no existe es un error (evita erratas
# silenciosas). No usamos -e: queremos seguir aunque ffmpeg falle.
set -u

# Carpeta de la cola: la de la variable o /data/jobs si no está puesta.
# ${VAR:-defecto} = valor de VAR, o "defecto" si no existe o está vacía.
JOBS_DIR="${FFMPEG_JOBS_DIR:-/data/jobs}"
# Carpeta para el stderr temporal de cada ffmpeg (fuera del volumen, para
# no ensuciar la cola). En el contenedor es /tmp.
TMP_DIR="${TMPDIR:-/tmp}"
# Cada cuántos segundos se mira la cola. "sleep 0.5" (con decimales) no es
# POSIX estricto, pero lo aceptan el sleep de Debian (coreutils), el de
# macOS y el de busybox.
INTERVALO=0.5
# Líneas del final del stderr que se guardan en el .err (las mismas que
# pone la API en el mensaje de error).
LINEAS_STDERR=5

# parar=1 cuando llega SIGTERM/SIGINT; el bucle principal lo mira.
parar=0
# PID del "sleep" en segundo plano mientras esperamos (vacío si no hay).
pid_espera=""

# log MENSAJE...: una línea con la hora (UTC) en stdout.
log() {
    printf '%s [worker] %s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" "$*"
}

# Manejador de SIGTERM/SIGINT. Solo marca "parar" y corta la espera
# actual: si está a mitad de un ffmpeg, ese trabajo se termina (es una
# imagen, tarda poco) y después el bucle sale.
# (ShellCheck no ve que la llama el "trap" de abajo y avisa de que "nunca
# se usa"; desactivamos ese aviso solo aquí:
# https://www.shellcheck.net/wiki/SC2329)
# shellcheck disable=SC2329
al_recibir_senal() {
    parar=1
    if [ -n "$pid_espera" ]; then
        kill "$pid_espera" 2>/dev/null
    fi
}
# Un sh que es PID 1 en un contenedor IGNORA SIGTERM si no tiene trap (el
# kernel no aplica la acción por defecto de "terminar" al PID 1). Sin
# esto, "docker compose down" esperaría 10 s y lo mataría con SIGKILL.
trap al_recibir_senal TERM INT

# procesar RUTA_TRABAJO: reclama y ejecuta UN trabajo (.job o .probe).
procesar() {
    trabajo=$1
    # Lista blanca: la extensión decide el programa y solo hay dos. El
    # basename quita la carpeta y el sufijo: /data/jobs/abc.job -> abc
    case $trabajo in
        *.job)   programa=ffmpeg;  id=$(basename "$trabajo" .job) ;;
        *.probe) programa=ffprobe; id=$(basename "$trabajo" .probe) ;;
        *)       return 0 ;;
    esac
    en_curso="$JOBS_DIR/$id.running"

    # 2) Reclamo atómico: mv es un rename(). Si otro proceso ya lo ha
    #    movido (o la API lo ha borrado por timeout), el mv falla y lo
    #    dejamos estar. Así nunca se procesa dos veces, y la API escribe
    #    el .job de forma atómica, así que aquí ya está completo.
    if ! mv "$trabajo" "$en_curso" 2>/dev/null; then
        return 0
    fi

    # 3) Leer los argumentos, uno por línea, como parámetros posicionales.
    #    "set --" vacía los parámetros de ESTA función ($1, $2...).
    #    IFS=  -> read no quita espacios del principio/final de la línea.
    #    -r    -> read no interpreta las barras invertidas "\".
    #    "|| [ -n "$linea" ]" -> lee también una última línea sin "\n".
    #    set -- "$@" "$linea" -> añade la línea como UN argumento más,
    #    con espacios, comillas o ";" tal cual. NUNCA eval ni sh -c: el
    #    contenido del trabajo no se interpreta como código de shell.
    set --
    while IFS= read -r linea || [ -n "$linea" ]; do
        set -- "$@" "$linea"
    done < "$en_curso"

    # Trabajo vacío (no debería pasar; la API nunca lo manda): fuera.
    if [ "$#" -eq 0 ]; then
        log "$id vacío: descartado"
        rm -f "$en_curso"
        return 0
    fi

    # 4) Ejecutar el programa. El stderr se guarda para el .err.
    #    - ffmpeg: -nostdin, no lee de la entrada estándar (si no, podría
    #      quedarse esperando teclas como "q"). La salida normal se tira.
    #    - ffprobe: no tiene -nostdin; se le da /dev/null como entrada. Su
    #      stdout (el JSON) va a un temporal EN LA COLA (mismo sistema de
    #      archivos, para que el mv de después sea atómico).
    log "$id empieza $programa ($# argumentos)"
    stderr_tmp="$TMP_DIR/worker-$id.stderr"
    salida_tmp="$JOBS_DIR/$id.out.tmp"
    if [ "$programa" = ffmpeg ]; then
        ffmpeg -nostdin "$@" >/dev/null 2>"$stderr_tmp"
        codigo=$?
    else
        ffprobe "$@" </dev/null >"$salida_tmp" 2>"$stderr_tmp"
        codigo=$?
    fi

    # Si la API se cansó de esperar (timeout), ha borrado el .running:
    # nadie va a leer el resultado, así que no lo escribimos (no se queda
    # basura en la cola).
    if [ ! -e "$en_curso" ]; then
        log "$id termina código=$codigo (la API ya no espera: descartado)"
        rm -f "$stderr_tmp" "$salida_tmp"
        return 0
    fi

    # 5) Resultado escrito de forma atómica: primero a un temporal en la
    #    MISMA carpeta y luego mv. La API nunca lee un .err a medias.
    resultado_tmp="$JOBS_DIR/$id.result.tmp"
    if [ "$codigo" -eq 0 ]; then
        # ffprobe: primero el .out (completo) y DESPUÉS el .done. Cuando
        # la API ve el .done, el .out ya está entero.
        if [ "$programa" = ffprobe ]; then
            mv "$salida_tmp" "$JOBS_DIR/$id.out"
        fi
        printf '0\n' > "$resultado_tmp"
        final="$JOBS_DIR/$id.done"
    else
        # Primera línea: código de salida; después, el final del stderr.
        {
            printf '%s\n' "$codigo"
            tail -n "$LINEAS_STDERR" "$stderr_tmp"
        } > "$resultado_tmp"
        final="$JOBS_DIR/$id.err"
    fi
    mv "$resultado_tmp" "$final"
    # El temporal del stdout ya no existe si se ha movido al .out; si
    # ffprobe falló (o era ffmpeg) se borra aquí.
    rm -f "$en_curso" "$stderr_tmp" "$salida_tmp"

    # 6) Una línea de log por trabajo terminado.
    log "$id termina código=$codigo"
}

# Crear la cola si no existe (volumen recién creado). Si no se puede
# (permisos), no tiene sentido seguir: salimos con error y se verá en
# "docker compose logs ffmpeg".
if ! mkdir -p "$JOBS_DIR"; then
    log "no puedo crear $JOBS_DIR (¿permisos del volumen?)"
    exit 1
fi
log "arrancado, vigilando $JOBS_DIR"

# 1) Bucle principal: mientras no llegue SIGTERM/SIGINT.
while [ "$parar" -eq 0 ]; do
    # El glob se ordena alfabéticamente. Si no hay ningún .job, el patrón
    # se queda tal cual ("/data/jobs/*.job"), por eso el [ -e ]. Primero
    # los .job (ffmpeg) y luego los .probe (ffprobe).
    for trabajo in "$JOBS_DIR"/*.job "$JOBS_DIR"/*.probe; do
        [ -e "$trabajo" ] || continue
        procesar "$trabajo"
        # Si llegó SIGTERM durante el trabajo, no empezamos otro.
        [ "$parar" -eq 0 ] || break
    done
    [ "$parar" -eq 0 ] || break
    # Esperar INTERVALO segundos. El sleep va en segundo plano y "wait"
    # espera por él: "wait" se interrumpe EN CUANTO llega una señal con
    # trap (un sleep en primer plano no, habría que esperar a que acabe).
    sleep "$INTERVALO" &
    pid_espera=$!
    wait "$pid_espera"
    pid_espera=""
done

log "señal recibida, saliendo"
exit 0
