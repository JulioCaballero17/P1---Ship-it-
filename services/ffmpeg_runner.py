"""Ejecutar ffmpeg desde la API: en local o a través del contenedor de FFmpeg.

Ejercicio 5 (docker-compose). Hasta el ex4, ``services/resize.py`` y
``services/chroma.py`` llamaban a ``subprocess.run`` directamente, así que
ffmpeg tenía que estar instalado donde corre la API. Ahora los dos llaman a
:func:`run_ffmpeg`, que elige CÓMO se ejecuta ffmpeg según la variable de
entorno ``FFMPEG_MODE``:

``local`` (por defecto)
    ``subprocess.run`` como antes. Es lo que se usa con ``uvicorn`` en el
    Mac (ffmpeg de Homebrew) y en los tests.

``volume``
    La API NO ejecuta ffmpeg: deja un "trabajo" en la carpeta de cola del
    volumen compartido y el worker del contenedor de FFmpeg
    (``ffmpeg/worker.sh``) lo ejecuta. El protocolo, con
    ``<cola> = $FFMPEG_SHARED_DIR/jobs``:

    1. La API escribe los argumentos de ffmpeg, UNO POR LÍNEA, en
       ``<cola>/<id>.job.tmp`` y lo renombra a ``<cola>/<id>.job`` con
       ``os.replace`` (atómico: el worker nunca ve un trabajo a medias).
    2. El worker reclama el trabajo con ``mv <id>.job <id>.running``
       (también atómico: un trabajo nunca se procesa dos veces).
    3. El worker ejecuta ``ffmpeg -nostdin <argumentos>`` y deja
       ``<id>.done`` (contenido: ``0``) o ``<id>.err`` (código de salida en
       la primera línea y después el final del stderr), escritos también
       con temporal + ``mv``.
    4. La API espera a que aparezca ``.done`` o ``.err`` (como mucho
       ``FFMPEG_TIMEOUT`` segundos) y borra todos sus archivos de la cola.

S2, ex4: ``ffprobe``. :func:`run_ffprobe` ejecuta ``ffprobe`` con el
mismo mecanismo y devuelve su **stdout** (p. ej. el JSON de
``-print_format json``). En ``volume`` el protocolo es el mismo con dos
cambios:

- El trabajo se llama ``<id>.probe`` (en vez de ``<id>.job``). La
  extensión es lo ÚNICO que elige el programa, y el worker solo conoce
  dos: ``.job`` -> ``ffmpeg``, ``.probe`` -> ``ffprobe`` (lista blanca;
  nada del contenido del archivo decide qué se ejecuta).
- Si ffprobe acaba bien, el worker deja el stdout en ``<id>.out``
  (temporal + ``mv``) ANTES de dejar ``<id>.done``. Así, cuando la API ve
  el ``.done``, el ``.out`` ya está completo. La API lo lee y lo borra
  con los demás archivos en la limpieza.

Decisión: la lista ``args`` NO lleva ``"ffmpeg"`` delante. Son solo los
argumentos; el programa lo pone quien ejecuta (``run_ffmpeg`` en local, el
worker en ``volume``). Así el archivo de trabajo no puede elegir qué
programa se ejecuta: el worker siempre ejecuta ``ffmpeg``.

Decisión: la configuración se lee de ``os.environ`` CADA VEZ que se llama
(funciones ``get_mode``, ``get_shared_dir`` y ``get_timeout``), no al
importar el módulo. Así un test puede cambiarla con
``monkeypatch.setenv`` sin recargar el módulo, y leer tres variables por
petición no cuesta nada comparado con ejecutar ffmpeg.

Fuentes:
    - ``subprocess.run``:
      https://docs.python.org/3/library/subprocess.html#subprocess.run
    - ``os.replace`` (el renombrado es atómico en POSIX si origen y destino
      están en el mismo sistema de archivos):
      https://docs.python.org/3/library/os.html#os.replace
    - ``rename(2)`` de POSIX (atomicidad del renombrado):
      https://pubs.opengroup.org/onlinepubs/9799919799/functions/rename.html
    - ``tempfile.mkdtemp`` y ``tempfile.TemporaryDirectory``:
      https://docs.python.org/3/library/tempfile.html#tempfile.mkdtemp
    - ``contextlib.contextmanager``:
      https://docs.python.org/3/library/contextlib.html#contextlib.contextmanager
    - ``os.environ``:
      https://docs.python.org/3/library/os.html#os.environ
    - ``uuid.uuid4``: https://docs.python.org/3/library/uuid.html#uuid.uuid4
"""

import os
import re
import shutil
import subprocess
import tempfile
import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path

# Valores por defecto de la configuración (si la variable no existe).
MODO_POR_DEFECTO = "local"
CARPETA_COMPARTIDA_POR_DEFECTO = "/data"
TIMEOUT_POR_DEFECTO = 30.0
# P2, ex4: para los trabajos que se sabe que son largos (1080p, ladder).
TIMEOUT_LARGO_POR_DEFECTO = 300.0
# Modos que entiende run_ffmpeg.
MODOS = ("local", "volume")
# Subcarpetas dentro de FFMPEG_SHARED_DIR: la cola de trabajos (la misma
# que vigila el worker) y las carpetas de trabajo de cada petición.
SUBCARPETA_COLA = "jobs"
SUBCARPETA_TRABAJO = "work"
# Cada cuánto mira la API si ya está el resultado (segundos).
INTERVALO_ESPERA = 0.05
# Cuántas líneas del final del stderr se ponen en el mensaje de error.
LINEAS_STDERR = 5
# Programas que se pueden ejecutar y la extensión de su archivo de
# trabajo en la cola (la misma tabla está en ffmpeg/worker.sh).
EXTENSION_TRABAJO = {"ffmpeg": "job", "ffprobe": "probe"}


# P2, ex6: archivo donde ffmpeg va escribiendo por dónde va, o None. Es una
# ContextVar (y no un argumento) para no tener que pasarlo por todos los
# services: vale solo para el hilo que entra en ``seguir_progreso``.
# https://docs.python.org/3/library/contextvars.html
_progreso: ContextVar[Path | None] = ContextVar("progreso", default=None)


class FFmpegError(RuntimeError):
    """FFmpeg ha fallado (código de salida distinto de 0) o no ha respondido.

    Vivía en ``services/resize.py`` hasta el ex4; se movió aquí porque
    ahora es este módulo el que ejecuta ffmpeg. ``services/resize.py`` la
    re-exporta, así que ``from services.resize import FFmpegError`` sigue
    funcionando y es la MISMA clase.

    Hereda de ``RuntimeError``; tener un tipo propio permite capturar solo
    los fallos de ffmpeg (por ejemplo, para devolver un 500 desde la API).
    """


class FFmpegTimeoutError(FFmpegError):
    """En modo ``volume``, el worker no ha dejado resultado a tiempo.

    Es un ``FFmpegError`` (quien capture ``FFmpegError`` también la
    captura), pero con tipo propio para que el router pueda decir
    claramente "el worker no responde" en vez de "ffmpeg falló".
    """


def get_mode() -> str:
    """Devuelve el modo de ejecución (variable ``FFMPEG_MODE``).

    Returns:
        ``"local"`` (por defecto, si la variable no existe) o
        ``"volume"``. Se ignoran mayúsculas y espacios.

    Raises:
        ValueError: Si la variable tiene otro valor.
    """
    modo = os.environ.get("FFMPEG_MODE", MODO_POR_DEFECTO).strip().lower()
    if modo not in MODOS:
        raise ValueError(
            f"FFMPEG_MODE no válido: {modo!r} (usa uno de {', '.join(MODOS)})"
        )
    return modo


def get_shared_dir() -> Path:
    """Devuelve la carpeta del volumen compartido (``FFMPEG_SHARED_DIR``).

    Returns:
        La ruta (por defecto ``/data``, donde está montado el volumen en
        los dos contenedores).
    """
    return Path(os.environ.get("FFMPEG_SHARED_DIR",
                               CARPETA_COMPARTIDA_POR_DEFECTO))


def get_timeout(largo: bool = False) -> float:
    """Devuelve cuántos segundos se espera al worker.

    Args:
        largo: Si es ``True``, el límite de los trabajos largos
            (``FFMPEG_TIMEOUT_LARGO``, por defecto 300); si no, el normal
            (``FFMPEG_TIMEOUT``, por defecto 30).

    Returns:
        Los segundos. Acepta decimales, p. ej. ``"0.5"``.

    Raises:
        ValueError: Si no es un número mayor que 0.
    """
    if largo:
        variable, defecto = "FFMPEG_TIMEOUT_LARGO", TIMEOUT_LARGO_POR_DEFECTO
    else:
        variable, defecto = "FFMPEG_TIMEOUT", TIMEOUT_POR_DEFECTO
    texto = os.environ.get(variable, str(defecto))
    try:
        segundos = float(texto)
    except ValueError:
        segundos = 0.0    # cae en el error de abajo con el mismo mensaje
    # "not segundos > 0" también rechaza NaN (cualquier comparación con
    # NaN da False).
    if not segundos > 0:
        raise ValueError(
            f"{variable} no válido: {texto!r} (tiene que ser un número "
            f"de segundos mayor que 0)"
        )
    return segundos


def get_data_dir(nombre: str) -> Path:
    """Carpeta para guardar resultados entre peticiones: en el volumen
    compartido (modo ``volume``) o en la temporal del sistema."""
    if get_mode() == "volume":
        return get_shared_dir() / nombre
    return Path(tempfile.gettempdir()) / f"practice1-{nombre}"


@contextmanager
def seguir_progreso(archivo: Path) -> Iterator[None]:
    """Dentro del ``with``, los trabajos ``largo=True`` de este hilo dejan
    su progreso en ``archivo`` (tiene que estar en la carpeta de
    ``ffmpeg_work_dir``, que ven los dos contenedores)."""
    ficha = _progreso.set(archivo)
    try:
        yield
    finally:
        _progreso.reset(ficha)


def leer_progreso(archivo: Path) -> float:
    """Segundos de vídeo ya codificados según ``archivo`` (0 si aún no hay
    nada). ffmpeg añade un bloque ``clave=valor`` cada medio segundo; vale
    el último ``out_time_us``.
    Fuente: https://ffmpeg.org/ffmpeg.html#Generic-options (``-progress``)
    """
    try:
        texto = archivo.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return 0.0
    tiempos = re.findall(r"^out_time_us=(\d+)$", texto, re.MULTILINE)
    return int(tiempos[-1]) / 1e6 if tiempos else 0.0


def _ultimas_lineas(texto: str) -> str:
    """Devuelve las últimas líneas de un stderr (suelen decir el motivo)."""
    return "\n".join(texto.strip().splitlines()[-LINEAS_STDERR:])


def _mensaje_fallo(codigo: int, contexto: str, stderr: str,
                   programa: str = "ffmpeg") -> str:
    """Mensaje de error de ffmpeg (o ffprobe), igual en los dos modos.

    Con ``contexto`` queda igual que el que daban resize.py y chroma.py
    en el ex4, p. ej. ``ffmpeg falló (código 1) al redimensionar a -> b:``
    seguido del final del stderr.
    """
    donde = f" {contexto}" if contexto else ""
    return (f"{programa} falló (código {codigo}){donde}:\n"
            f"{_ultimas_lineas(stderr)}")


def _validar_argumentos(args: list[str]) -> None:
    """Comprueba que los argumentos se pueden escribir uno por línea.

    Se hace en los DOS modos (aunque en local ``subprocess`` aceptaría un
    salto de línea) para que el comportamiento no dependa del modo: un
    argumento que fallaría en Docker también falla en local y en los tests.

    Raises:
        TypeError: Si algún argumento no es ``str``.
        ValueError: Si alguno contiene un salto de línea (rompería el
            formato "uno por línea" del archivo de trabajo) o un carácter
            nulo (ni ``subprocess`` ni ``sh`` pueden pasarlo a un programa).
    """
    for arg in args:
        if not isinstance(arg, str):
            raise TypeError(
                f"los argumentos de ffmpeg tienen que ser str, no "
                f"{type(arg).__name__}: {arg!r}"
            )
        if "\n" in arg or "\x00" in arg:
            raise ValueError(
                f"argumento de ffmpeg no válido: {arg!r} (no puede contener "
                f"saltos de línea ni caracteres nulos, porque el archivo de "
                f"trabajo lleva un argumento por línea)"
            )


def run_ffmpeg(args: list[str], *, context: str = "",
               largo: bool = False) -> None:
    """Ejecuta ``ffmpeg`` con ``args`` en local o a través del worker.

    El modo lo decide ``FFMPEG_MODE`` (ver el docstring del módulo).

    Args:
        args: Argumentos de ffmpeg SIN el ``"ffmpeg"`` delante, por ejemplo
            ``["-y", "-i", "entrada", "-vf", "scale=iw/2:ih/2",
            "salida.png"]``.
        context: Texto opcional que se añade al mensaje de error para saber
            qué se estaba haciendo (p. ej. ``"al redimensionar a -> b"``).
        largo: Si es ``True``, en modo ``volume`` se espera al worker
            ``FFMPEG_TIMEOUT_LARGO`` segundos en vez de
            ``FFMPEG_TIMEOUT``. En modo ``local`` no cambia nada.

    Raises:
        TypeError, ValueError: Si un argumento no es ``str`` o contiene un
            salto de línea (se comprueba antes de ejecutar o escribir nada);
            o si la configuración (``FFMPEG_MODE``/``FFMPEG_TIMEOUT``) no
            es válida.
        FFmpegError: Si ffmpeg termina con un código distinto de 0. El
            mensaje incluye el código y el final del stderr.
        FFmpegTimeoutError: (modo ``volume``) si el worker no deja
            resultado en ``FFMPEG_TIMEOUT`` segundos.
        FileNotFoundError: (modo ``local``) si el ejecutable ``ffmpeg`` no
            está instalado (lo lanza ``subprocess.run`` y se deja pasar;
            el router lo convierte en un 500).
    """
    _ejecutar("ffmpeg", args, context, largo)


def run_ffprobe(args: list[str], *, context: str = "",
                largo: bool = False) -> str:
    """Ejecuta ``ffprobe`` con ``args`` y devuelve lo que escribe en stdout.

    Igual que :func:`run_ffmpeg` (mismas validaciones, mismos modos y
    mismos errores), pero el programa es ``ffprobe`` y se devuelve su
    salida estándar. En modo ``volume`` el trabajo va como ``<id>.probe``
    y el worker deja el stdout en ``<id>.out`` (ver el docstring del
    módulo).

    Args:
        args: Argumentos de ffprobe SIN el ``"ffprobe"`` delante, por
            ejemplo ``["-v", "error", "-print_format", "json",
            "-show_format", "-show_streams", "entrada"]``.
        context: Texto opcional para el mensaje de error.
        largo: Como en :func:`run_ffmpeg`.

    Returns:
        El stdout de ffprobe como ``str`` (UTF-8).

    Raises:
        TypeError, ValueError: Como en :func:`run_ffmpeg`.
        FFmpegError: Si ffprobe termina con un código distinto de 0 (por
            ejemplo, un archivo que no es multimedia). El mensaje empieza
            por ``ffprobe falló (código N)``.
        FFmpegTimeoutError: (modo ``volume``) si el worker no responde.
        FileNotFoundError: (modo ``local``) si ``ffprobe`` no está
            instalado.
    """
    return _ejecutar("ffprobe", args, context, largo)


def _ejecutar(programa: str, args: list[str], contexto: str,
              largo: bool = False) -> str:
    """Valida los argumentos y ejecuta ``programa`` en el modo que toque.

    Returns:
        El stdout del programa ("" para ffmpeg en modo ``volume``: el
        worker lo tira porque nadie lo usa).
    """
    args = list(args)
    archivo = _progreso.get()
    if programa == "ffmpeg" and largo and archivo is not None:
        args = ["-progress", str(archivo), *args]
    _validar_argumentos(args)
    if get_mode() == "volume":
        return _run_volume(args, contexto, programa, largo)
    return _run_local(args, contexto, programa)


def _run_local(args: list[str], contexto: str,
               programa: str = "ffmpeg") -> str:
    """Modo ``local``: ejecuta el programa aquí mismo con
    ``subprocess.run`` y devuelve su stdout."""
    # Comando como lista (sin shell): cada elemento es un argumento, así no
    # hay problemas con espacios en las rutas ni inyección de comandos.
    cmd = [programa, *args]
    # capture_output=True guarda stdout/stderr en vez de llenar la terminal,
    # y text=True los devuelve como str (para el mensaje de error y, con
    # ffprobe, para devolver el JSON). encoding fijo: ffmpeg y ffprobe
    # escriben en UTF-8, pero sin él Python usa la codificación del
    # sistema (cp1252 en Windows) y rompe las tildes. errors="replace":
    # un byte raro en los metadatos no tira la petición (igual que en el
    # modo volume).
    # https://docs.python.org/3/library/subprocess.html#frequently-used-arguments
    resultado = subprocess.run(cmd, capture_output=True, text=True,
                               encoding="utf-8", errors="replace")
    # 0 = todo bien; cualquier otro código es un fallo del programa.
    if resultado.returncode != 0:
        raise FFmpegError(_mensaje_fallo(resultado.returncode, contexto,
                                         resultado.stderr, programa))
    return resultado.stdout


def _mensaje_timeout(sin_recoger: bool, timeout: float,
                     contexto: str) -> str:
    """Mensaje para cuando el worker no contesta a tiempo.

    Args:
        sin_recoger: Si el ``.job`` sigue en la cola. Entonces nadie lo
            recogió (worker parado); si no, lo cogió pero no terminó.
    """
    motivo = ("nadie ha recogido el trabajo (¿está arrancado el "
              "contenedor/worker de ffmpeg?)" if sin_recoger else
              "lo ha recogido pero no ha terminado a tiempo")
    donde = f" {contexto}" if contexto else ""
    return (f"el worker de ffmpeg no responde: sin resultado tras "
            f"{timeout:g} s{donde}; {motivo}")


def _run_volume(args: list[str], contexto: str,
                programa: str = "ffmpeg", largo: bool = False) -> str:
    """Modo ``volume``: deja el trabajo en la cola y espera al worker.

    Returns:
        Con ``ffprobe``, el contenido de ``<id>.out`` (su stdout); con
        ``ffmpeg``, ``""``.
    """
    timeout = get_timeout(largo)
    cola = get_shared_dir() / SUBCARPETA_COLA
    # La cola puede no existir aún (volumen recién creado): la creamos.
    # El worker hace lo mismo con "mkdir -p"; da igual quién llegue antes.
    cola.mkdir(parents=True, exist_ok=True)

    # Id único por trabajo (32 caracteres hexadecimales, sin "/" ni
    # espacios): dos peticiones a la vez nunca chocan.
    id_trabajo = uuid.uuid4().hex
    # .job (ffmpeg) o .probe (ffprobe): es lo que elige el programa.
    ext = EXTENSION_TRABAJO[programa]
    temporal = cola / f"{id_trabajo}.{ext}.tmp"  # el worker lo ignora
    trabajo = cola / f"{id_trabajo}.{ext}"       # el worker lo busca
    en_curso = cola / f"{id_trabajo}.running"    # lo crea el worker (mv)
    hecho = cola / f"{id_trabajo}.done"          # resultado: bien
    fallo = cola / f"{id_trabajo}.err"           # resultado: mal
    salida = cola / f"{id_trabajo}.out"          # stdout de ffprobe

    # Un argumento por línea, y la última línea también acaba en "\n"
    # (así el "read" del worker la lee como cualquier otra).
    contenido = "".join(arg + "\n" for arg in args)
    try:
        # 1) Escritura atómica: primero a un temporal EN LA MISMA CARPETA
        #    y luego os.replace. El worker solo ve el archivo cuando ya
        #    tiene "<id>.job", y para entonces está completo.
        temporal.write_text(contenido, encoding="utf-8")
        os.replace(temporal, trabajo)
        # 2) Esperar el resultado.
        resultado = _esperar_resultado(hecho, fallo, timeout)
        if resultado is None:
            raise FFmpegTimeoutError(
                _mensaje_timeout(trabajo.exists(), timeout, contexto))
        codigo, stderr = resultado
        if codigo != 0:
            raise FFmpegError(_mensaje_fallo(codigo, contexto, stderr,
                                             programa))
        if programa != "ffprobe":
            return ""
        # El worker deja el .out ANTES del .done, así que si hay .done
        # el .out ya está completo. Si faltara (no debería pasar), es un
        # fallo del worker, no del archivo del cliente.
        try:
            return salida.read_text(encoding="utf-8", errors="replace")
        except FileNotFoundError:
            raise FFmpegError(
                f"el worker no ha dejado la salida de ffprobe "
                f"({salida.name}){' ' + contexto if contexto else ''}"
            ) from None
    finally:
        # 3) Limpieza SIEMPRE (bien, mal o timeout): la cola queda vacía.
        #    - .job: si nadie lo reclamó, así el worker ya no lo procesa.
        #    - .running: si hubo timeout, el worker verá que ya no existe
        #      al acabar y tirará el resultado en vez de dejarlo huérfano.
        #    missing_ok=True: no pasa nada si el archivo ya no está.
        #    - .out: la salida de ffprobe, ya leída (o sin leer si falló).
        for ruta in (temporal, trabajo, en_curso, hecho, fallo, salida):
            ruta.unlink(missing_ok=True)


def _esperar_resultado(hecho: Path, fallo: Path,
                       timeout: float) -> tuple[int, str] | None:
    """Espera a que el worker deje ``.done`` o ``.err``.

    Returns:
        ``(código, final del stderr)``, o ``None`` si pasa el timeout.
    """
    # time.monotonic() no salta si cambia la hora del sistema.
    limite = time.monotonic() + timeout
    while True:
        if hecho.exists():
            return 0, ""
        if fallo.exists():
            return _leer_error(fallo)
        if time.monotonic() >= limite:
            return None
        time.sleep(INTERVALO_ESPERA)


def _leer_error(fallo: Path) -> tuple[int, str]:
    """Lee un ``.err``: primera línea = código, el resto = stderr."""
    lineas = fallo.read_text(encoding="utf-8", errors="replace").splitlines()
    try:
        codigo = int(lineas[0])
    except (IndexError, ValueError):
        # Archivo raro (no debería pasar): lo damos por fallo genérico.
        codigo = 1
    return codigo, "\n".join(lineas[1:])


@contextmanager
def ffmpeg_work_dir() -> Iterator[Path]:
    """Carpeta temporal para la entrada y la salida de ffmpeg de UNA
    petición; se borra al salir del ``with``, aunque haya excepción.

    - Modo ``local``: ``tempfile.TemporaryDirectory()`` del sistema (como
      en el ex4).
    - Modo ``volume``: una carpeta nueva dentro de
      ``$FFMPEG_SHARED_DIR/work/`` (con ``tempfile.mkdtemp``), porque el
      contenedor de FFmpeg solo ve lo que está en el volumen. Como el
      volumen está montado en la MISMA ruta en los dos contenedores, la
      ruta que escribe la API vale tal cual para el worker.

    Está aquí (y no en el router) porque depende del modo de ejecución de
    ffmpeg, que es cosa de este módulo; el router solo pide "una carpeta".

    Yields:
        La ruta de la carpeta (``Path``).
    """
    if get_mode() == "volume":
        base = get_shared_dir() / SUBCARPETA_TRABAJO
        base.mkdir(parents=True, exist_ok=True)
        # mkdtemp crea la carpeta con un nombre único (no choca con otras
        # peticiones) y permisos 0700: solo su dueño (UID 1000) puede
        # entrar. El worker también es UID 1000, así que puede leer la
        # entrada y escribir la salida.
        carpeta = Path(tempfile.mkdtemp(prefix="req-", dir=base))
        try:
            yield carpeta
        finally:
            # A diferencia de TemporaryDirectory, mkdtemp no borra nada
            # solo: lo hacemos nosotros. ignore_errors=True para que un
            # fallo al borrar no tape la excepción original (si la hay).
            shutil.rmtree(carpeta, ignore_errors=True)
    else:
        with tempfile.TemporaryDirectory() as carpeta:
            yield Path(carpeta)
