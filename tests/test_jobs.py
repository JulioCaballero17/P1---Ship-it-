"""Tests de services.jobs (P2, ex6: cola de trabajos con progreso)."""

import shutil
import threading
import time

import pytest

from services.ffmpeg_runner import leer_progreso, run_ffmpeg, seguir_progreso
from services.jobs import (MAX_GUARDADOS, MAX_PENDIENTES, Cola,
                           ColaLlenaError, Trabajo, TrabajoError)


def _esperar(trabajo: Trabajo, *estados: str) -> str:
    """Espera (5 s como mucho) a que el trabajo llegue a un estado."""
    limite = time.monotonic() + 5
    while trabajo.estado not in estados and time.monotonic() < limite:
        time.sleep(0.01)
    return trabajo.estado


def test_trabajo_que_sale_bien():
    """Acaba en done, con su resultado y al 100 %."""
    cola = Cola()
    trabajo = cola.crear(lambda t: {"id": t.id})
    assert _esperar(trabajo, "done", "error") == "done"
    assert trabajo.resultado == {"id": trabajo.id}
    assert trabajo.progreso == 100.0
    assert cola.buscar(trabajo.id) is trabajo
    assert cola.buscar("otro") is None


@pytest.mark.parametrize("error, mensaje", [
    (TrabajoError("No es un vídeo."), "No es un vídeo."),
    (ValueError("ruta /data/secreta"), "Error interno al hacer el trabajo."),
])
def test_trabajo_que_falla(error, mensaje):
    """TrabajoError enseña su mensaje; lo demás, uno genérico. Y la cola
    sigue funcionando."""
    def falla(trabajo):
        raise error

    cola = Cola()
    trabajo = cola.crear(falla)
    assert _esperar(trabajo, "done", "error") == "error"
    assert trabajo.error == mensaje
    assert _esperar(cola.crear(lambda t: {}), "done") == "done"


def test_de_uno_en_uno_y_con_limite():
    """El segundo espera al primero, y con la cola llena no entran más."""
    seguir = threading.Event()
    cola = Cola()
    trabajos = [cola.crear(lambda t: {} if seguir.wait(5) else {})
                for _ in range(MAX_PENDIENTES)]
    assert _esperar(trabajos[0], "running") == "running"
    assert trabajos[1].estado == "queued"
    assert trabajos[1].segundos == 0.0
    with pytest.raises(ColaLlenaError):
        cola.crear(lambda t: {})
    seguir.set()
    assert [_esperar(t, "done") for t in trabajos] == ["done"] * len(trabajos)


def test_olvida_los_acabados_mas_viejos():
    """La memoria no crece sin fin."""
    cola = Cola()
    trabajos = []
    for _ in range(MAX_GUARDADOS + 3):
        trabajos.append(cola.crear(lambda t: {}))
        _esperar(trabajos[-1], "done")
    assert cola.buscar(trabajos[0].id) is None
    assert cola.buscar(trabajos[-1].id) is not None


def test_progreso_segun_ffmpeg(tmp_path):
    """Vale el último out_time_us, y no pasa del 99 % hasta acabar."""
    archivo = tmp_path / "progreso.txt"
    trabajo = Trabajo(estado="running")
    assert trabajo.progreso == 0.0
    trabajo.seguir(archivo, 20.0)
    assert trabajo.progreso == 0.0              # ffmpeg aún no ha empezado
    archivo.write_text("frame=1\nout_time_us=N/A\nprogress=continue\n")
    assert trabajo.progreso == 0.0
    archivo.write_text("out_time_us=5000000\nprogress=continue\n"
                       "out_time_us=10000000\nprogress=continue\n")
    assert trabajo.progreso == 50.0
    archivo.write_text("out_time_us=20500000\nprogress=end\n")
    assert trabajo.progreso == 99.0
    trabajo.seguir(archivo, None)               # duración desconocida
    assert trabajo.progreso == 0.0


@pytest.mark.skipif(shutil.which("ffmpeg") is None,
                    reason="ffmpeg no está instalado")
def test_real_ffmpeg_escribe_el_progreso(tmp_path):
    """Solo los trabajos largos, y solo dentro del with."""
    args = ["-y", "-f", "lavfi", "-i", "testsrc=duration=2:rate=10",
            "-f", "null", "-"]
    dentro, corto = tmp_path / "dentro.txt", tmp_path / "corto.txt"
    with seguir_progreso(dentro):
        run_ffmpeg(args, largo=True)
    with seguir_progreso(corto):
        run_ffmpeg(args)
    run_ffmpeg(args, largo=True)
    assert leer_progreso(dentro) == pytest.approx(2.0, abs=0.2)
    assert not corto.exists()
