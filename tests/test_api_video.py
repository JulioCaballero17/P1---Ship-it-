"""Tests de POST /video/resize y de ``services/video_resize.py``.

Igual que en ``test_api_image.py``:

- **Con ffmpeg de verdad** (fixture ``ffmpeg_de_verdad``): ffmpeg local o,
  dentro de ``docker compose run api pytest``, el contenedor de FFmpeg. El
  vídeo de prueba se genera con ffmpeg (fuente ``testsrc`` de lavfi), y
  para comprobar la resolución de la salida se saca su primer fotograma a
  PNG (también con ffmpeg) y se abre con Pillow: así no hace falta ffprobe
  en la imagen de la API.
- **Con el servicio parcheado** (``monkeypatch``): errores de ffmpeg.

Fuentes:
    - Fuentes de lavfi (``testsrc``, ``sine``):
      https://ffmpeg.org/ffmpeg-filters.html#Video-Sources
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
"""

import pytest
from PIL import Image

from services.ffmpeg_runner import (FFmpegError, FFmpegTimeoutError,
                                    ffmpeg_work_dir, run_ffmpeg)
from services.video_resize import VideoInvalidoError, resize_video


def _generar(args_salida: list[str], nombre: str) -> bytes:
    """Genera un archivo con ffmpeg (fuentes lavfi) y devuelve sus bytes."""
    with ffmpeg_work_dir() as carpeta:
        salida = carpeta / nombre
        run_ffmpeg(["-y", *args_salida, str(salida)])
        return salida.read_bytes()


def _tamano_primer_fotograma(mp4: bytes) -> tuple[int, int]:
    """Resolución del vídeo: saca el primer fotograma a PNG con ffmpeg."""
    with ffmpeg_work_dir() as carpeta:
        entrada = carpeta / "video.mp4"
        entrada.write_bytes(mp4)
        png = carpeta / "frame.png"
        run_ffmpeg(["-y", "-i", str(entrada), "-frames:v", "1", str(png)])
        with Image.open(png) as img:
            return img.size


@pytest.fixture
def video_con_audio(ffmpeg_de_verdad) -> bytes:
    """MP4 de 1 s, 64x48, 10 fps, con un tono de audio."""
    return _generar(["-f", "lavfi", "-i", "testsrc=size=64x48:rate=10",
                     "-f", "lavfi", "-i", "sine=frequency=440",
                     "-t", "1", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                     "-c:a", "aac"], "entrada.mp4")


@pytest.fixture
def video_sin_audio(ffmpeg_de_verdad) -> bytes:
    """MKV de 1 s, 64x48, sin audio (otro contenedor y códec)."""
    return _generar(["-f", "lavfi", "-i", "testsrc=size=64x48:rate=10",
                     "-t", "1", "-c:v", "mpeg4"], "entrada.mkv")


def _post(client, contenido: bytes, width=32, height=24):
    return client.post("/video/resize",
                       files={"file": ("video.mp4", contenido, "video/mp4")},
                       data={"width": width, "height": height})


# --- Con ffmpeg de verdad --------------------------------------------------

@pytest.mark.parametrize("width, height", [(32, 24), (128, 96), (100, 20)])
def test_resize_video_devuelve_mp4_con_la_resolucion_pedida(
        client, video_con_audio, width, height):
    """Reducir, ampliar y cambiar la relación de aspecto."""
    r = _post(client, video_con_audio, width, height)
    assert r.status_code == 200
    assert r.headers["content-type"] == "video/mp4"
    # Un MP4 lleva la caja "ftyp" en los bytes 4..8.
    assert r.content[4:8] == b"ftyp"
    assert _tamano_primer_fotograma(r.content) == (width, height)


def test_resize_video_sin_audio_y_otro_formato(client, video_sin_audio):
    """MKV con MPEG-4 Part 2 y sin audio: el "-map 0:a:0?" es opcional."""
    r = _post(client, video_sin_audio, 32, 24)
    assert r.status_code == 200
    assert _tamano_primer_fotograma(r.content) == (32, 24)


@pytest.mark.parametrize("contenido", [b"esto no es un video",
                                       b"\x00" * 1000])
def test_resize_video_archivo_que_no_es_video_da_400(
        client, ffmpeg_de_verdad, contenido):
    r = _post(client, contenido)
    assert r.status_code == 400
    assert "no es un vídeo válido" in r.json()["detail"]


def test_resize_video_audio_sin_video_da_400(client, ffmpeg_de_verdad):
    """Un archivo solo de audio se lee, pero no tiene pista de vídeo."""
    audio = _generar(["-f", "lavfi", "-i", "sine=frequency=440", "-t", "1"],
                     "audio.wav")
    r = _post(client, audio)
    assert r.status_code == 400


def test_servicio_resize_video_entrada_invalida(ffmpeg_de_verdad):
    """El servicio lanza VideoInvalidoError (que es un FFmpegError).
    Carpeta de ffmpeg_work_dir: en modo volume el worker tiene que verla."""
    with ffmpeg_work_dir() as carpeta:
        entrada = carpeta / "x.mp4"
        entrada.write_bytes(b"basura")
        with pytest.raises(VideoInvalidoError):
            resize_video(entrada, carpeta / "y.mp4", 32, 24)


# --- Validación (sin llamar a ffmpeg) --------------------------------------

def _no_llamar(*args, **kwargs):
    raise AssertionError("no debería llamar a ffmpeg")


@pytest.mark.parametrize("width, height", [(0, 24), (32, 1), (4098, 24),
                                           ("ancho", 24)])
def test_resize_video_dimensiones_fuera_de_rango_dan_422(
        client, monkeypatch, width, height):
    monkeypatch.setattr("app.routers.video.resize_video", _no_llamar)
    r = _post(client, b"video", width, height)
    assert r.status_code == 422


@pytest.mark.parametrize("width, height", [(33, 24), (32, 25)])
def test_resize_video_dimensiones_impares_dan_400(client, monkeypatch,
                                                  width, height):
    monkeypatch.setattr("app.routers.video.resize_video", _no_llamar)
    r = _post(client, b"video", width, height)
    assert r.status_code == 400
    assert "pares" in r.json()["detail"]


def test_resize_video_demasiados_pixeles_da_400(client, monkeypatch):
    monkeypatch.setattr("app.limites.MAX_PIXELES", 32 * 24)
    monkeypatch.setattr("app.routers.video.resize_video", _no_llamar)
    r = _post(client, b"video", 34, 24)
    assert r.status_code == 400
    assert "píxeles" in r.json()["detail"]


def test_resize_video_vacio_da_400(client, monkeypatch):
    monkeypatch.setattr("app.routers.video.resize_video", _no_llamar)
    r = _post(client, b"")
    assert r.status_code == 400
    assert "vacío" in r.json()["detail"]


def test_resize_video_sin_campos_da_422(client):
    assert client.post("/video/resize",
                       data={"width": 32, "height": 24}).status_code == 422
    r = client.post("/video/resize",
                    files={"file": ("v.mp4", b"video", "video/mp4")},
                    data={"width": 32})
    assert r.status_code == 422


# --- Errores de ffmpeg (servicio parcheado) ---------------------------------

@pytest.mark.parametrize("error, codigo, texto", [
    (VideoInvalidoError("Invalid data"), 400, "no es un vídeo válido"),
    (FFmpegError("falló"), 500, "ffmpeg falló"),
    (FFmpegTimeoutError("timeout"), 500, "no responde"),
    (FileNotFoundError("ffmpeg"), 500, "no está instalado"),
])
def test_resize_video_errores_de_ffmpeg(client, monkeypatch, error, codigo,
                                        texto):
    def que_falla(*args, **kwargs):
        raise error

    monkeypatch.setattr("app.routers.video.resize_video", que_falla)
    r = _post(client, b"video")
    assert r.status_code == codigo
    assert texto in r.json()["detail"]


def test_servicio_resize_video_argumentos(monkeypatch, tmp_path):
    """El servicio manda a ffmpeg el filtro scale=W:H y salida H.264."""
    llamadas = []
    monkeypatch.setattr("services.video_resize.run_ffmpeg",
                        lambda args, **kw: llamadas.append(args))
    salida = resize_video(tmp_path / "a", tmp_path / "b.mp4", 640, 360)
    assert salida == tmp_path / "b.mp4"
    args = llamadas[0]
    assert args[args.index("-vf") + 1] == "scale=640:360"
    assert args[args.index("-c:v") + 1] == "libx264"
    assert args[-1] == str(tmp_path / "b.mp4")


def test_servicio_resize_video_otros_errores_no_son_de_entrada(monkeypatch,
                                                               tmp_path):
    """Un fallo de ffmpeg que no es por la entrada sigue siendo
    FFmpegError a secas (-> 500 en el router)."""
    def falla(args, **kw):
        raise FFmpegError("ffmpeg falló (código 1):\nUnknown encoder")

    monkeypatch.setattr("services.video_resize.run_ffmpeg", falla)
    with pytest.raises(FFmpegError) as info:
        resize_video(tmp_path / "a", tmp_path / "b.mp4", 64, 48)
    assert not isinstance(info.value, VideoInvalidoError)
