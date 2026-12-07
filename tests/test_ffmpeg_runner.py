"""Tests de services.ffmpeg_runner (ejecutar ffmpeg en local o vía worker).

- Modo ``local``: se mockea ``subprocess.run`` (no hace falta ffmpeg).
- Modo ``volume``: la "carpeta compartida" es un ``tmp_path`` y el worker
  del contenedor de FFmpeg se simula con un hilo de Python que hace lo
  mismo que ``ffmpeg/worker.sh`` (reclamar con un renombrado, leer un
  argumento por línea y dejar ``.done`` o ``.err``), sin ejecutar ffmpeg.

La configuración se cambia con ``monkeypatch.setenv``: funciona porque
``ffmpeg_runner`` lee las variables al llamar, no al importar. La fixture
``ffmpeg_en_modo_local`` de ``conftest.py`` las borra antes de cada test.

Fuentes:
    - ``monkeypatch``:
      https://docs.pytest.org/en/stable/how-to/monkeypatch.html
    - ``tmp_path``: https://docs.pytest.org/en/stable/how-to/tmp_path.html
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - ``threading.Thread`` y ``threading.Event``:
      https://docs.python.org/3/library/threading.html
"""

import os
import subprocess
import tempfile
import threading
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from unittest import mock

import pytest

from services import chroma, ffmpeg_runner, resize
from services.ffmpeg_runner import (
    FFmpegError,
    FFmpegTimeoutError,
    ffmpeg_work_dir,
    get_mode,
    get_shared_dir,
    get_timeout,
    run_ffmpeg,
)

SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"
# Argumentos de ejemplo (los mismos que monta resize con factor 2). Uno
# lleva espacios para comprobar que se mantiene como UN argumento.
ARGS = ["-y", "-i", "/data/work/req-1/mi entrada", "-vf",
        "scale=iw/2:ih/2", "/data/work/req-1/salida.png"]


def _proceso(returncode: int, stderr: str = "") -> subprocess.CompletedProcess:
    """Crea un resultado falso de subprocess.run con el código indicado."""
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout="", stderr=stderr)


# ---------------------------------------------------------------------------
# Configuración
# ---------------------------------------------------------------------------

def test_configuracion_por_defecto():
    """Sin variables: modo local, /data y 30 s."""
    assert get_mode() == "local"
    assert get_shared_dir() == Path("/data")
    assert get_timeout() == 30.0


def test_configuracion_se_lee_al_llamar(monkeypatch):
    """Cambiar las variables tiene efecto sin recargar el módulo."""
    monkeypatch.setenv("FFMPEG_MODE", " Volume ")
    monkeypatch.setenv("FFMPEG_SHARED_DIR", "/otra")
    monkeypatch.setenv("FFMPEG_TIMEOUT", "2.5")
    assert get_mode() == "volume"
    assert get_shared_dir() == Path("/otra")
    assert get_timeout() == 2.5


def test_modo_invalido(monkeypatch):
    """Un FFMPEG_MODE desconocido da un ValueError claro."""
    monkeypatch.setenv("FFMPEG_MODE", "http")
    with pytest.raises(ValueError, match="FFMPEG_MODE no válido"):
        run_ffmpeg(ARGS)


@pytest.mark.parametrize("valor", ["abc", "0", "-3", "nan", ""])
def test_timeout_invalido(monkeypatch, valor):
    """FFMPEG_TIMEOUT tiene que ser un número de segundos > 0."""
    monkeypatch.setenv("FFMPEG_TIMEOUT", valor)
    with pytest.raises(ValueError, match="FFMPEG_TIMEOUT no válido"):
        get_timeout()


# ---------------------------------------------------------------------------
# FFmpegError: vive aquí y se re-exporta en services.resize
# ---------------------------------------------------------------------------

def test_ffmpeg_error_reexportada_es_la_misma_clase():
    """``from services.resize import FFmpegError`` sigue funcionando y es
    EXACTAMENTE la misma clase (no una copia)."""
    from services.resize import FFmpegError as DesdeResize
    assert DesdeResize is FFmpegError
    assert resize.FFmpegError is ffmpeg_runner.FFmpegError
    assert issubclass(FFmpegError, RuntimeError)


def test_timeout_error_es_un_ffmpeg_error():
    """Quien capture FFmpegError también captura el timeout."""
    assert issubclass(FFmpegTimeoutError, FFmpegError)


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(1, "Invalid data"))
def test_chroma_lanza_la_misma_ffmpeg_error(mock_run, tmp_path):
    """El fallo de chroma se captura con la clase importada de resize."""
    from services.resize import FFmpegError as DesdeResize
    with pytest.raises(DesdeResize):
        chroma.subsample_chroma("x", tmp_path / "s.png", "4:2:0")


# ---------------------------------------------------------------------------
# Validación de argumentos (los dos modos, antes de hacer nada)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("malo", ["salida\n.png", "a\nb", "nulo\x00"])
@mock.patch(SUBPROCESS_RUN)
def test_rechaza_saltos_de_linea_en_local(mock_run, malo):
    """Un argumento con "\\n" (o nulo) se rechaza y ffmpeg ni se llama."""
    with pytest.raises(ValueError, match="no puede contener saltos"):
        run_ffmpeg(["-i", malo])
    mock_run.assert_not_called()


def test_rechaza_saltos_de_linea_en_volume(monkeypatch, tmp_path):
    """En modo volume se rechaza ANTES de escribir nada en la cola."""
    monkeypatch.setenv("FFMPEG_MODE", "volume")
    monkeypatch.setenv("FFMPEG_SHARED_DIR", str(tmp_path))
    with pytest.raises(ValueError, match="no puede contener saltos"):
        run_ffmpeg(["-i", "entrada\n-f\nnull"])
    # Ni siquiera se ha creado la carpeta de la cola.
    assert list(tmp_path.iterdir()) == []


@mock.patch(SUBPROCESS_RUN)
def test_rechaza_argumentos_que_no_son_str(mock_run):
    """Un argumento que no es str (p. ej. un Path) da TypeError."""
    with pytest.raises(TypeError, match="tienen que ser str"):
        run_ffmpeg(["-i", Path("entrada")])
    mock_run.assert_not_called()


# ---------------------------------------------------------------------------
# Modo local
# ---------------------------------------------------------------------------

@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_local_ejecuta_ffmpeg_con_los_argumentos(mock_run):
    """Ejecuta ["ffmpeg", *args] sin shell y capturando la salida."""
    run_ffmpeg(ARGS)
    mock_run.assert_called_once()
    assert mock_run.call_args.args[0] == ["ffmpeg", *ARGS]
    assert mock_run.call_args.kwargs == {"capture_output": True,
                                         "text": True}


@mock.patch(SUBPROCESS_RUN,
            return_value=_proceso(1, "línea 1\nlínea 2\nNo such file"))
def test_local_error_lanza_ffmpeg_error(mock_run):
    """Código != 0 -> FFmpegError con el código, el contexto y el stderr."""
    with pytest.raises(FFmpegError) as info:
        run_ffmpeg(ARGS, context="al probar a -> b")
    mensaje = str(info.value)
    assert mensaje.startswith("ffmpeg falló (código 1) al probar a -> b:\n")
    assert "No such file" in mensaje
    # No es un timeout.
    assert not isinstance(info.value, FFmpegTimeoutError)


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(1, "\n".join(
    f"línea {i}" for i in range(10))))
def test_local_error_solo_ultimas_lineas(mock_run):
    """El mensaje lleva solo las últimas 5 líneas del stderr."""
    with pytest.raises(FFmpegError) as info:
        run_ffmpeg(ARGS)
    assert "línea 9" in str(info.value)
    assert "línea 4" not in str(info.value)


@mock.patch(SUBPROCESS_RUN, side_effect=FileNotFoundError("ffmpeg"))
def test_local_sin_ffmpeg_propaga_file_not_found(mock_run):
    """Si no hay ffmpeg, el FileNotFoundError se deja pasar (el router lo
    convierte en un 500 "ffmpeg no está instalado...")."""
    with pytest.raises(FileNotFoundError):
        run_ffmpeg(ARGS)


# ---------------------------------------------------------------------------
# Modo volume: worker simulado con un hilo
# ---------------------------------------------------------------------------

# Lo que hace el worker falso con cada trabajo: recibe la lista de
# argumentos leída del archivo y devuelve (código, stderr), o None para
# "reclamarlo y no contestar nunca".
Respuesta = Callable[[list[str]], tuple[int, str] | None]


@pytest.fixture
def modo_volume(monkeypatch, tmp_path) -> Path:
    """Pone el modo volume con ``tmp_path`` como carpeta compartida y un
    timeout corto. Devuelve la carpeta de la cola (``<tmp_path>/jobs``)."""
    monkeypatch.setenv("FFMPEG_MODE", "volume")
    monkeypatch.setenv("FFMPEG_SHARED_DIR", str(tmp_path))
    monkeypatch.setenv("FFMPEG_TIMEOUT", "5")
    return tmp_path / "jobs"


@pytest.fixture
def worker_falso(modo_volume) -> Iterator[Callable[[Respuesta], dict]]:
    """Arranca un hilo que hace de ``ffmpeg/worker.sh``.

    Uso: ``visto = worker_falso(respuesta)``. ``visto`` es un dict donde
    el hilo guarda el contenido crudo del último trabajo (``"crudo"``) y
    los argumentos leídos (``"args"``), para comprobarlos en el test.
    """
    parar = threading.Event()
    hilos: list[threading.Thread] = []

    def arrancar(respuesta: Respuesta) -> dict:
        visto: dict = {}

        def bucle() -> None:
            while not parar.is_set():
                for trabajo in sorted(modo_volume.glob("*.job")):
                    id_trabajo = trabajo.name.removesuffix(".job")
                    en_curso = modo_volume / f"{id_trabajo}.running"
                    # Reclamar con un renombrado (como "mv" en worker.sh).
                    try:
                        os.replace(trabajo, en_curso)
                    except FileNotFoundError:
                        continue
                    crudo = en_curso.read_text(encoding="utf-8")
                    visto["crudo"] = crudo
                    # Un argumento por línea (como "while read" en sh).
                    visto["args"] = crudo.splitlines()
                    resultado = respuesta(visto["args"])
                    if resultado is None:
                        continue    # lo reclama y no contesta nunca
                    codigo, stderr = resultado
                    # Resultado escrito de forma atómica (temporal + mv).
                    tmp = modo_volume / f"{id_trabajo}.result.tmp"
                    if codigo == 0:
                        tmp.write_text("0\n", encoding="utf-8")
                        final = modo_volume / f"{id_trabajo}.done"
                    else:
                        tmp.write_text(f"{codigo}\n{stderr}\n",
                                       encoding="utf-8")
                        final = modo_volume / f"{id_trabajo}.err"
                    os.replace(tmp, final)
                    en_curso.unlink(missing_ok=True)
                time.sleep(0.01)

        hilo = threading.Thread(target=bucle, daemon=True)
        hilo.start()
        hilos.append(hilo)
        return visto

    yield arrancar
    parar.set()
    for hilo in hilos:
        hilo.join(timeout=2)


def test_volume_bien(modo_volume, worker_falso):
    """El worker recibe un argumento por línea y la llamada vuelve sin
    error cuando aparece el ``.done``; la cola queda vacía."""
    visto = worker_falso(lambda args: (0, ""))
    run_ffmpeg(ARGS)
    # Un argumento por línea, terminando en "\n" (también la última).
    assert visto["crudo"] == "\n".join(ARGS) + "\n"
    # El argumento con espacios sigue siendo UN argumento.
    assert visto["args"] == ARGS
    # Limpieza: no queda nada en la cola (ni .job, ni .tmp, ni .done...).
    assert list(modo_volume.iterdir()) == []


def test_volume_error(modo_volume, worker_falso):
    """Con ``.err`` se lanza FFmpegError con el código y el stderr."""
    worker_falso(lambda args: (183, "bla\nentrada: Invalid data found"))
    with pytest.raises(FFmpegError) as info:
        run_ffmpeg(ARGS, context="al probar a -> b")
    mensaje = str(info.value)
    assert mensaje.startswith("ffmpeg falló (código 183) al probar a -> b")
    assert "Invalid data found" in mensaje
    assert not isinstance(info.value, FFmpegTimeoutError)
    assert list(modo_volume.iterdir()) == []


def test_volume_resize_y_chroma_mandan_sus_argumentos(
        modo_volume, worker_falso):
    """resize y chroma mandan al worker los MISMOS argumentos que en el ex4
    (sin "ffmpeg" delante: lo pone el worker)."""
    visto = worker_falso(lambda args: (0, ""))
    resize.resize("/data/e", "/data/s.png", 4)
    assert visto["args"] == ["-y", "-i", "/data/e", "-vf",
                             "scale=iw/4:ih/4", "/data/s.png"]
    chroma.subsample_chroma("/data/e", "/data/s.png", "4:2:0")
    assert visto["args"] == ["-y", "-i", "/data/e", "-vf",
                             "format=yuv420p,format=rgb24", "/data/s.png"]


def test_volume_timeout_nadie_recoge(monkeypatch, modo_volume):
    """Sin worker: timeout -> FFmpegTimeoutError que dice "no responde" y
    que nadie recogió el trabajo; el .job se borra (la cola queda vacía,
    así un worker que arranque después no lo procesa)."""
    monkeypatch.setenv("FFMPEG_TIMEOUT", "0.3")
    inicio = time.monotonic()
    with pytest.raises(FFmpegTimeoutError,
                       match="no responde.*nadie ha recogido"):
        run_ffmpeg(ARGS)
    # Ha esperado el timeout (y no mucho más).
    assert 0.3 <= time.monotonic() - inicio < 2
    assert list(modo_volume.iterdir()) == []


def test_volume_timeout_recogido_sin_terminar(monkeypatch, modo_volume,
                                              worker_falso):
    """Worker que reclama el trabajo y no contesta: timeout con el motivo
    "no ha terminado a tiempo" y el .running también se borra."""
    monkeypatch.setenv("FFMPEG_TIMEOUT", "0.3")
    worker_falso(lambda args: None)
    with pytest.raises(FFmpegTimeoutError, match="no ha terminado"):
        run_ffmpeg(ARGS)
    assert list(modo_volume.iterdir()) == []


# ---------------------------------------------------------------------------
# ffmpeg_work_dir: dónde va la carpeta de cada petición
# ---------------------------------------------------------------------------

def test_work_dir_local_en_tmp_del_sistema():
    """Modo local: carpeta en el temporal del sistema, borrada al salir."""
    with ffmpeg_work_dir() as carpeta:
        assert carpeta.is_dir()
        assert carpeta.parent == Path(tempfile.gettempdir())
        (carpeta / "entrada").write_bytes(b"x")
    assert not carpeta.exists()


def test_work_dir_volume_dentro_de_la_carpeta_compartida(modo_volume,
                                                         tmp_path):
    """Modo volume: carpeta única dentro de <compartida>/work, borrada al
    salir aunque haya una excepción."""
    with pytest.raises(RuntimeError):
        with ffmpeg_work_dir() as carpeta:
            assert carpeta.parent == tmp_path / "work"
            assert carpeta.name.startswith("req-")
            (carpeta / "salida.png").write_bytes(b"x")
            raise RuntimeError("falla a mitad")
    assert not carpeta.exists()
    assert list((tmp_path / "work").iterdir()) == []


def test_work_dir_volume_carpetas_distintas(modo_volume):
    """Dos peticiones a la vez tienen carpetas distintas."""
    with ffmpeg_work_dir() as una, ffmpeg_work_dir() as otra:
        assert una != otra
