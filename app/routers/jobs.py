"""Router de trabajos (P2, ex6): lo que usa la web para convertir vídeos y
ver el progreso.

- ``POST /video/jobs``: crea un trabajo y contesta al momento (202).
- ``GET /video/jobs/{id}``: cómo va.
- ``GET /video/jobs/{id}/file``: el vídeo convertido.

No codifica nada nuevo: usa los services de ``/video/convert`` (ex2) y
``/video/hls`` (ex5), y el mismo flujo (``con_datos``) que esos endpoints.
Las rutas cuelgan de ``/video/`` para tener su límite de 100 MB.

Se guardan los ``MAX_RESULTADOS`` últimos vídeos convertidos.

Fuentes:
    - 202 Accepted: https://www.rfc-editor.org/rfc/rfc9110#section-15.3.3
    - ``FileResponse`` (con ``Range``, para avanzar por el vídeo):
      https://fastapi.tiangolo.com/advanced/custom-response/#fileresponse
"""

import shutil
from pathlib import Path
from typing import Annotated, Any

from fastapi import (APIRouter, Depends, File, Form, HTTPException,
                     UploadFile)
from fastapi.responses import FileResponse

from app.limites import limitar_concurrencia
from app.routers.video import (BITRATE_MAX, BITRATE_MIN, BITRATE_POR_DEFECTO,
                               con_datos)
from app.schemas import JobOut, JobOutput
from services.ffmpeg_runner import get_data_dir
from services.jobs import Cola, ColaLlenaError, Trabajo, TrabajoError
from services.video_convert import CODECS, convert_video
from services.video_hls import MASTER, make_stream
from services.video_info import get_video_info

router = APIRouter(prefix="/video/jobs", tags=["jobs"])

MAX_RESULTADOS = 5
cola = Cola()


def _guardar(trabajo: Trabajo, video: Path) -> Path:
    """Mueve el vídeo a la carpeta de resultados y borra los más viejos."""
    carpeta = get_data_dir("results")
    carpeta.mkdir(parents=True, exist_ok=True)
    destino = carpeta / f"{trabajo.id}{video.suffix}"
    shutil.move(video, destino)
    guardados = sorted(carpeta.iterdir(), key=lambda p: p.stat().st_mtime_ns)
    for viejo in guardados[:-MAX_RESULTADOS]:
        viejo.unlink(missing_ok=True)
    return destino


def _convertir(trabajo: Trabajo, entrada: Path, codec: str,
               bitrate: int) -> dict[str, Any]:
    """Un códec: devuelve el resultado con la forma de ``JobResultOut``."""
    salida = entrada.with_name(f"salida.{CODECS[codec].extension}")
    convert_video(entrada, salida, codec, bitrate)
    guardado = _guardar(trabajo, salida)
    return {"url": f"/video/jobs/{trabajo.id}/file",
            "media_type": CODECS[codec].media_type,
            "size_bytes": guardado.stat().st_size}


def _hacer_stream(entrada: Path) -> dict[str, Any]:
    """La ladder en HLS, con la forma de ``JobResultOut``."""
    stream = make_stream(entrada)
    return {"url": f"/streams/{stream['id']}/{MASTER}",
            "media_type": "application/vnd.apple.mpegurl",
            "size_bytes": sum(v["size_bytes"] for v in stream["renditions"]),
            "stream_id": stream["id"], "renditions": stream["renditions"]}


def _estado(trabajo: Trabajo) -> dict[str, Any]:
    """El trabajo con la forma de ``JobOut``."""
    return {"id": trabajo.id, "status": trabajo.estado,
            "progress": trabajo.progreso, "elapsed_s": trabajo.segundos,
            "error": trabajo.error, "result": trabajo.resultado}


def _buscar(job_id: str) -> Trabajo:
    trabajo = cola.buscar(job_id)
    if trabajo is None:
        raise HTTPException(status_code=404, detail="Ese trabajo no existe.")
    return trabajo


@router.post("", status_code=202, response_model=JobOut,
             dependencies=[Depends(limitar_concurrencia)])
def create_job_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo original.")],
    output: Annotated[JobOutput, Form(description="Códec de salida, o "
                                                  "ladder.")],
    bitrate: Annotated[int, Form(ge=BITRATE_MIN, le=BITRATE_MAX,
                                 description="Bitrate en kb/s (50..8000). "
                                             "Con ladder no se usa.")
                       ] = BITRATE_POR_DEFECTO,
) -> dict[str, Any]:
    """Pone el vídeo en la cola y contesta al momento.

    Raises:
        HTTPException: 400 si el archivo está vacío; 503 si hay demasiados
            trabajos pendientes. Si no es un vídeo o ffmpeg falla, se sabe
            después, en el estado del trabajo.
    """
    datos = file.file.read()
    if not datos:
        raise HTTPException(status_code=400, detail="El archivo está vacío.")

    def hacer(trabajo: Trabajo) -> dict[str, Any]:
        def usar(entrada: Path) -> dict[str, Any]:
            duracion = get_video_info(entrada)["container"]["duration_s"]
            with trabajo.seguir(entrada.with_name("progreso.txt"), duracion):
                if output is JobOutput.LADDER:
                    return _hacer_stream(entrada)
                return _convertir(trabajo, entrada, output.value, bitrate)

        try:
            return con_datos(datos, usar, "convertir el vídeo")
        except HTTPException as error:
            raise TrabajoError(error.detail) from error

    try:
        return _estado(cola.crear(hacer))
    except ColaLlenaError:
        raise HTTPException(
            status_code=503, headers={"Retry-After": "30"},
            detail="Hay demasiados vídeos en la cola. Prueba en un momento.")


@router.get("/{job_id}", response_model=JobOut)
def job_endpoint(job_id: str) -> dict[str, Any]:
    """Cómo va un trabajo; 404 si no existe."""
    return _estado(_buscar(job_id))


@router.get("/{job_id}/file", response_class=FileResponse)
def job_file_endpoint(job_id: str) -> FileResponse:
    """El vídeo convertido; 404 si no está (no ha acabado, era una ladder o
    ya se ha borrado)."""
    trabajo = _buscar(job_id)
    encontrados = list(get_data_dir("results").glob(f"{trabajo.id}.*"))
    if trabajo.estado != "done" or not encontrados:
        raise HTTPException(status_code=404,
                            detail="Ese trabajo no tiene un vídeo guardado.")
    return FileResponse(encontrados[0],
                        media_type=trabajo.resultado["media_type"])
