"""Router de streaming (P2, ex5): sirve los streams HLS, el reproductor y
la web (ex6).

- ``GET /``: la web (``app/static/index.html``).
- ``GET /streams``: ids de los streams guardados.
- ``GET /streams/{id}/{ruta}``: playlists (``.m3u8``) y trozos (``.ts``).
- ``GET /player``: página con el reproductor (``app/static/player.html``).

Los streams se crean con ``POST /video/hls`` (``app/routers/video.py``).
Aquí no se limita la concurrencia: son archivos pequeños y un reproductor
pide uno cada par de segundos.

``?kbps=N`` envía el archivo a esa velocidad, para simular una conexión
lenta y ver cómo el reproductor cambia de calidad. Se hace en el servidor
porque así el reproductor ve una descarga lenta de verdad: retrasándola en
el navegador no se enteraba hasta el final, y se quedaba parado.

Fuentes:
    - ``FileResponse``:
      https://fastapi.tiangolo.com/advanced/custom-response/#fileresponse
    - ``StreamingResponse``:
      https://fastapi.tiangolo.com/advanced/custom-response/#streamingresponse
    - Tipos MIME de HLS: https://www.rfc-editor.org/rfc/rfc8216#section-4
"""

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse, Response, StreamingResponse

from services.video_hls import find_stream_file, list_streams

router = APIRouter(tags=["stream"])

ESTATICOS = Path(__file__).resolve().parent.parent / "static"
MIME = {".m3u8": "application/vnd.apple.mpegurl", ".ts": "video/mp2t"}
PASO = 0.1      # segundos entre envío y envío con ?kbps=


@router.get("/streams")
def streams_endpoint() -> dict[str, list[str]]:
    """Ids de los streams guardados, el más nuevo primero."""
    return {"streams": list_streams()}


async def _despacio(datos: bytes, kbps: int) -> AsyncIterator[bytes]:
    """Los ``datos`` a trozos, a ``kbps`` kilobits por segundo."""
    por_paso = max(1, round(kbps * 1000 / 8 * PASO))
    for inicio in range(0, len(datos), por_paso):
        yield datos[inicio:inicio + por_paso]
        await asyncio.sleep(PASO)


@router.get("/streams/{stream_id}/{ruta:path}", response_class=FileResponse)
def stream_file_endpoint(
    stream_id: str,
    ruta: str,
    kbps: Annotated[int | None, Query(ge=100, le=100_000,
                                      description="Simular una conexión de "
                                                  "esta velocidad.")] = None,
) -> Response:
    """Un archivo de un stream (playlist o trozo); 404 si no existe."""
    archivo = find_stream_file(stream_id, ruta)
    if archivo is None:
        raise HTTPException(status_code=404,
                            detail="Ese stream o ese archivo no existe.")
    mime = MIME[archivo.suffix]
    if kbps is None:
        return FileResponse(archivo, media_type=mime)
    datos = archivo.read_bytes()
    return StreamingResponse(_despacio(datos, kbps), media_type=mime,
                             headers={"Content-Length": str(len(datos))})


@router.get("/", response_class=FileResponse, include_in_schema=False)
def web_endpoint() -> FileResponse:
    """La web: subir un vídeo, convertirlo y verlo."""
    return FileResponse(ESTATICOS / "index.html", media_type="text/html")


@router.get("/player", response_class=FileResponse)
def player_endpoint() -> FileResponse:
    """El reproductor. ``/player?id=...`` abre un stream; sin ``id``, el
    más nuevo."""
    return FileResponse(ESTATICOS / "player.html", media_type="text/html")
