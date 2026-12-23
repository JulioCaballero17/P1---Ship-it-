"""Trabajos en segundo plano, con cola y progreso. P2, ex6.

Codificar puede tardar minutos. En vez de tener al navegador esperando la
respuesta, se crea un trabajo, se contesta al momento con su id y el
navegador va preguntando cómo va.

Hay UN hilo que hace los trabajos de uno en uno, porque el worker de FFmpeg
también los hace de uno en uno: con dos a la vez, el segundo gastaría su
tiempo de espera haciendo cola. Todo está en memoria: si la API se
reinicia, los trabajos se pierden.

El progreso es de verdad: los segundos de vídeo que ffmpeg dice que lleva
(``leer_progreso``) entre los que dura el vídeo.

Este módulo no sabe nada de HTTP ni de códecs: recibe una función y la
ejecuta.

Fuente: https://docs.python.org/3/library/concurrent.futures.html
"""

import logging
import threading
import time
import uuid
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from services.ffmpeg_runner import leer_progreso, seguir_progreso

MAX_PENDIENTES = 3      # en cola o en marcha; cada uno guarda su vídeo
MAX_GUARDADOS = 20      # trabajos acabados que se recuerdan

log = logging.getLogger(__name__)


class ColaLlenaError(RuntimeError):
    """Ya hay ``MAX_PENDIENTES`` trabajos sin acabar."""


class TrabajoError(RuntimeError):
    """El trabajo ha fallado por un motivo que se le puede contar al
    usuario (el mensaje de la excepción)."""


@dataclass
class Trabajo:
    """Un trabajo y cómo va."""

    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    estado: str = "queued"              # queued, running, done, error
    resultado: dict[str, Any] | None = None
    error: str | None = None
    _inicio: float | None = None
    _fin: float | None = None
    _archivo: Path | None = None
    _duracion: float = 0.0

    def seguir(self, archivo: Path, duracion: float | None):
        """Para el ``with`` que envuelve la codificación: el progreso sale
        de ``archivo``, sobre ``duracion`` segundos de vídeo."""
        self._archivo, self._duracion = archivo, duracion or 0.0
        return seguir_progreso(archivo)

    @property
    def progreso(self) -> float:
        """De 0 a 100. No llega a 100 hasta que el trabajo acaba: después
        de codificar aún queda empaquetar y guardar."""
        if self.estado == "done":
            return 100.0
        if self._archivo is None or not self._duracion:
            return 0.0
        hecho = leer_progreso(self._archivo) / self._duracion
        return round(min(hecho * 100, 99.0), 1)

    @property
    def segundos(self) -> float:
        """Tiempo trabajando, sin contar la cola."""
        if self._inicio is None:
            return 0.0
        return round((self._fin or time.monotonic()) - self._inicio, 1)


class Cola:
    """Hace los trabajos de uno en uno, en orden de llegada."""

    def __init__(self) -> None:
        self._hilo = ThreadPoolExecutor(max_workers=1,
                                        thread_name_prefix="trabajos")
        self._cerrojo = threading.Lock()
        self._trabajos: dict[str, Trabajo] = {}

    def crear(self, hacer: Callable[[Trabajo], dict[str, Any]]) -> Trabajo:
        """Pone un trabajo en la cola.

        Args:
            hacer: Recibe el trabajo y devuelve el resultado. Si lanza
                :class:`TrabajoError`, su mensaje es el del error.

        Raises:
            ColaLlenaError: Si ya hay ``MAX_PENDIENTES`` sin acabar.
        """
        with self._cerrojo:
            acabados = [i for i, t in self._trabajos.items()
                        if t.estado in ("done", "error")]
            if len(self._trabajos) - len(acabados) >= MAX_PENDIENTES:
                raise ColaLlenaError
            for viejo in acabados[:-MAX_GUARDADOS]:
                del self._trabajos[viejo]
            trabajo = Trabajo()
            self._trabajos[trabajo.id] = trabajo
        self._hilo.submit(self._ejecutar, trabajo, hacer)
        return trabajo

    def buscar(self, trabajo_id: str) -> Trabajo | None:
        """El trabajo con ese id, o ``None``."""
        return self._trabajos.get(trabajo_id)

    @staticmethod
    def _ejecutar(trabajo: Trabajo,
                  hacer: Callable[[Trabajo], dict[str, Any]]) -> None:
        trabajo._inicio = time.monotonic()
        trabajo.estado = "running"
        try:
            trabajo.resultado = hacer(trabajo)
            final = "done"
        except TrabajoError as error:
            trabajo.error, final = str(error), "error"
        except Exception:
            # Un fallo nuestro: el detalle, al log; no al navegador.
            log.exception("El trabajo %s ha fallado", trabajo.id)
            trabajo.error = "Error interno al hacer el trabajo."
            final = "error"
        trabajo._fin = time.monotonic()
        # El estado, lo último: quien vea "done" ya tiene el resultado.
        trabajo.estado = final
