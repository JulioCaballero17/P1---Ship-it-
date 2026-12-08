"""Tests de POST /image/resize y POST /image/chroma (ex7).

Dos tipos de tests:

- **Con ffmpeg de verdad** (fixture ``ffmpeg_de_verdad``): en local usan el
  ffmpeg instalado; dentro de ``docker compose run api pytest`` mandan el
  trabajo al contenedor de FFmpeg por el volumen compartido (ex5). Si no
  hay ninguno de los dos, hacen skip.
- **Con el servicio parcheado** (``monkeypatch``): para provocar los
  errores de ffmpeg (500) sin depender de él.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - Subir archivos con TestClient (``files=``, ``data=``):
      https://www.python-httpx.org/quickstart/#sending-multipart-file-uploads
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
"""

from io import BytesIO

import pytest
from PIL import Image

from services.ffmpeg_runner import FFmpegTimeoutError
from services.resize import FFmpegError


def _abrir_png(contenido: bytes) -> Image.Image:
    """Abre la respuesta como imagen (y comprueba que es un PNG)."""
    img = Image.open(BytesIO(contenido))
    assert img.format == "PNG"
    return img


# --- /image/resize ---------------------------------------------------------

@pytest.mark.parametrize("factor", [2, 4])
def test_resize_devuelve_png_mas_pequeno(client, png_color, ffmpeg_de_verdad,
                                         factor):
    """64x48 / factor -> PNG de (64/factor)x(48/factor)."""
    r = client.post("/image/resize",
                    files={"file": ("foto.png", png_color, "image/png")},
                    data={"factor": factor})
    assert r.status_code == 200
    assert r.headers["content-type"] == "image/png"
    assert _abrir_png(r.content).size == (64 // factor, 48 // factor)


@pytest.mark.parametrize("factor", [1, 17, "dos"])
def test_resize_factor_invalido_da_422(client, png_color, factor):
    """factor fuera de 2..16 o que no es un número -> 422 (lo hace
    FastAPI con el ``Form(ge=2, le=16)``, sin llamar a ffmpeg)."""
    r = client.post("/image/resize",
                    files={"file": ("foto.png", png_color, "image/png")},
                    data={"factor": factor})
    assert r.status_code == 422


def test_resize_sin_archivo_da_422(client):
    """Falta el campo obligatorio ``file`` -> 422."""
    r = client.post("/image/resize", data={"factor": 2})
    assert r.status_code == 422


@pytest.mark.parametrize("contenido", [b"", b"esto no es una imagen"])
def test_resize_archivo_que_no_es_imagen_da_400(client, contenido):
    """Vacío o texto -> 400 (culpa del cliente), antes de llamar a ffmpeg."""
    r = client.post("/image/resize",
                    files={"file": ("x.png", contenido, "image/png")},
                    data={"factor": 2})
    assert r.status_code == 400


def test_resize_imagen_mas_pequena_que_el_factor_da_400(client):
    """Una imagen de 3x3 reducida 4 veces saldría de 0 píxeles -> 400."""
    buffer = BytesIO()
    Image.new("RGB", (3, 3)).save(buffer, format="PNG")
    r = client.post("/image/resize",
                    files={"file": ("mini.png", buffer.getvalue(),
                                    "image/png")},
                    data={"factor": 4})
    assert r.status_code == 400
    assert "demasiado pequeña" in r.json()["detail"]


@pytest.mark.parametrize("error, texto", [
    (FFmpegError("falló"), "ffmpeg falló"),
    (FFmpegTimeoutError("timeout"), "no responde"),
    (FileNotFoundError("ffmpeg"), "no está instalado"),
])
def test_resize_errores_de_ffmpeg_dan_500(client, png_color, monkeypatch,
                                          error, texto):
    """Si ffmpeg falla, no responde (worker parado) o no está instalado,
    la API responde 500 con un mensaje claro."""
    def resize_que_falla(*args, **kwargs):
        raise error

    monkeypatch.setattr("app.routers.image.resize", resize_que_falla)
    r = client.post("/image/resize",
                    files={"file": ("foto.png", png_color, "image/png")},
                    data={"factor": 2})
    assert r.status_code == 500
    assert texto in r.json()["detail"]


# --- /image/chroma ---------------------------------------------------------

@pytest.mark.parametrize("modo", ["4:4:4", "4:2:2", "4:2:0"])
def test_chroma_devuelve_png_del_mismo_tamano(client, png_color,
                                              ffmpeg_de_verdad, modo):
    """El submuestreo no cambia el tamaño: sale un PNG RGB de 64x48."""
    r = client.post("/image/chroma",
                    files={"file": ("foto.png", png_color, "image/png")},
                    data={"mode": modo})
    assert r.status_code == 200
    img = _abrir_png(r.content)
    assert img.size == (64, 48)
    assert img.mode == "RGB"


def test_chroma_444_no_pierde_color(client, png_color, ffmpeg_de_verdad):
    """Con 4:4:4 no se submuestrea nada: la imagen sale igual que entra."""
    r = client.post("/image/chroma",
                    files={"file": ("foto.png", png_color, "image/png")},
                    data={"mode": "4:4:4"})
    original = Image.open(BytesIO(png_color)).convert("RGB")
    assert list(_abrir_png(r.content).getdata()) == list(original.getdata())


@pytest.mark.parametrize("modo", ["4:1:1", "420", ""])
def test_chroma_modo_invalido_da_422(client, png_color, modo):
    """Solo se aceptan los 3 valores del Enum ChromaMode -> si no, 422."""
    r = client.post("/image/chroma",
                    files={"file": ("foto.png", png_color, "image/png")},
                    data={"mode": modo})
    assert r.status_code == 422


def test_chroma_archivo_que_no_es_imagen_da_400(client):
    """Texto en vez de imagen -> 400."""
    r = client.post("/image/chroma",
                    files={"file": ("x.png", b"hola", "image/png")},
                    data={"mode": "4:2:0"})
    assert r.status_code == 400


def test_chroma_error_de_ffmpeg_da_500(client, png_color, monkeypatch):
    """Si ffmpeg falla -> 500."""
    def chroma_que_falla(*args, **kwargs):
        raise FFmpegError("falló")

    monkeypatch.setattr("app.routers.image.subsample_chroma",
                        chroma_que_falla)
    r = client.post("/image/chroma",
                    files={"file": ("foto.png", png_color, "image/png")},
                    data={"mode": "4:2:0"})
    assert r.status_code == 500
