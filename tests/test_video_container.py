"""Tests de services.video_container (S2, ex5: 1 vídeo + 3 audios en MP4).

- **Sin ffmpeg**: ``build_container_args`` es una función pura (se mira la
  lista exacta); ``make_bbb_container`` se prueba con ``probe`` parcheado
  (errores) y con ``subprocess.run`` parcheado (el comando que se lanza).
- **Con ffmpeg de verdad** (skip si no está): vídeo sintético (``testsrc``
  + ``sine``, que es MONO), nunca Big Buck Bunny.

Fuentes:
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - ``skipif`` + ``shutil.which``:
      https://docs.pytest.org/en/stable/how-to/skipping.html
"""

import shutil
import subprocess
from unittest import mock

import pytest

from services.ffmpeg_runner import FFmpegError, FFmpegTimeoutError
from services.video_container import (DURACION_S, InicioFueraDelVideoError,
                                      SinPistaDeAudioError,
                                      VideoIlegibleError,
                                      build_container_args,
                                      make_bbb_container)
from services.video_info import SinPistaDeVideoError, probe
from tests.helpers import generar_video

SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"
PROBE = "services.video_container.probe"

hay_ffmpeg = pytest.mark.skipif(
    shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
    reason="ffmpeg/ffprobe no está instalado")

# Lo mínimo del JSON de ffprobe que mira make_bbb_container.
PROBE_OK = {"streams": [{"codec_type": "video"}, {"codec_type": "audio"}],
            "format": {"duration": "60.0"}}


# --- build_container_args (sin ffmpeg) ---------------------------------------

def test_argumentos_exactos():
    """El comando completo, en orden."""
    args = build_container_args("ent", "sal.mp4", 0)
    assert args == [
        "-y", "-ss", "0.000", "-i", "ent", "-t", "20",
        "-map", "0:v:0", "-map", "0:a:0", "-map", "0:a:0", "-map", "0:a:0",
        "-c:v", "copy",
        "-c:a:0", "aac", "-ac:a:0", "1", "-b:a:0", "64k",
        "-metadata:s:a:0", "title=AAC mono",
        "-metadata:s:a:0", "language=eng",
        "-disposition:a:0", "default",
        "-c:a:1", "libmp3lame", "-ac:a:1", "2", "-b:a:1", "96k",
        "-metadata:s:a:1", "title=MP3 estéreo 96 kb/s",
        "-metadata:s:a:1", "language=eng",
        "-disposition:a:1", "0",
        "-c:a:2", "ac3", "-ac:a:2", "2", "-b:a:2", "192k",
        "-metadata:s:a:2", "title=AC3 estéreo 192 kb/s",
        "-metadata:s:a:2", "language=eng",
        "-disposition:a:2", "0",
        "sal.mp4",
    ]


def test_ss_antes_de_i_y_t_despues():
    """-ss antes de -i (salto rápido) y -t después (duración de salida)."""
    args = build_container_args("ent", "sal.mp4", 62.5)
    i = args.index("-i")
    assert args.index("-ss") < i < args.index("-t")
    assert args[args.index("-ss") + 1] == "62.500"
    assert args[args.index("-t") + 1] == str(DURACION_S) == "20"


def test_start_pequeno_sin_notacion_cientifica():
    """ffmpeg no entiende "1e-05": siempre con 3 decimales."""
    args = build_container_args("ent", "sal.mp4", 0.00001)
    assert args[args.index("-ss") + 1] == "0.000"


def test_video_sin_recodificar_y_tres_audios():
    """Un solo -c:v (copy) y tres -map del mismo audio."""
    args = build_container_args("ent", "sal.mp4")
    assert args.count("0:a:0") == 3
    assert args[args.index("-c:v") + 1] == "copy"
    assert "libx264" not in args


# --- make_bbb_container con probe parcheado ---------------------------------

@pytest.mark.parametrize("streams, error", [
    ([{"codec_type": "audio"}], SinPistaDeVideoError),
    ([{"codec_type": "video"}], SinPistaDeAudioError),
    ([], SinPistaDeVideoError),
])
def test_faltan_pistas(monkeypatch, tmp_path, streams, error):
    """Sin vídeo o sin audio no se llega a ejecutar ffmpeg."""
    monkeypatch.setattr(PROBE, lambda entrada: {"streams": streams,
                                                "format": {}})
    with mock.patch(SUBPROCESS_RUN) as run:
        with pytest.raises(error):
            make_bbb_container(tmp_path / "e", tmp_path / "s.mp4")
    run.assert_not_called()


@pytest.mark.parametrize("start", [60, 61.5, 1e9])
def test_start_fuera_del_video(monkeypatch, tmp_path, start):
    """start >= duración (60 s) -> InicioFueraDelVideoError."""
    monkeypatch.setattr(PROBE, lambda entrada: PROBE_OK)
    with pytest.raises(InicioFueraDelVideoError, match="60.000"):
        make_bbb_container(tmp_path / "e", tmp_path / "s.mp4", start)


def test_ffprobe_no_lo_lee(monkeypatch, tmp_path):
    """ffprobe falla -> VideoIlegibleError (el router da 400)."""
    def falla(entrada):
        raise FFmpegError("ffprobe falló (código 1)")

    monkeypatch.setattr(PROBE, falla)
    with pytest.raises(VideoIlegibleError):
        make_bbb_container(tmp_path / "e", tmp_path / "s.mp4")


def test_timeout_del_worker_no_es_culpa_del_archivo(monkeypatch, tmp_path):
    """Si el worker no responde, sigue siendo FFmpegTimeoutError (500)."""
    def falla(entrada):
        raise FFmpegTimeoutError("timeout")

    monkeypatch.setattr(PROBE, falla)
    with pytest.raises(FFmpegTimeoutError):
        make_bbb_container(tmp_path / "e", tmp_path / "s.mp4")


def test_lanza_el_comando(monkeypatch, tmp_path):
    """Con un vídeo correcto, ejecuta ffmpeg con build_container_args."""
    monkeypatch.setattr(PROBE, lambda entrada: PROBE_OK)
    salida = tmp_path / "s.mp4"
    with mock.patch(SUBPROCESS_RUN) as run:
        run.return_value = subprocess.CompletedProcess([], 0, "", "")
        assert make_bbb_container(tmp_path / "e", salida, 30) == salida
    comando = run.call_args.args[0]
    assert comando[0] == "ffmpeg"
    assert comando[1:] == build_container_args(tmp_path / "e", salida, 30)


def test_sin_duracion_no_se_comprueba_start(monkeypatch, tmp_path):
    """Si ffprobe no sabe la duración, se intenta igualmente."""
    monkeypatch.setattr(PROBE, lambda entrada: {
        "streams": PROBE_OK["streams"], "format": {"duration": "N/A"}})
    with mock.patch(SUBPROCESS_RUN) as run:
        run.return_value = subprocess.CompletedProcess([], 0, "", "")
        make_bbb_container(tmp_path / "e", tmp_path / "s.mp4", 999)
    run.assert_called_once()


# --- Con ffmpeg de verdad ----------------------------------------------------

@hay_ffmpeg
def test_mp4_con_cuatro_pistas(tmp_path):
    """Vídeo sintético con audio -> MP4 con h264 + aac(1) + mp3(2) +
    ac3(2), títulos, idioma y solo el AAC como pista por defecto."""
    entrada = tmp_path / "entrada"
    salida = tmp_path / "salida.mp4"
    entrada.write_bytes(generar_video(64, 48, segundos=2, audio=True))
    make_bbb_container(entrada, salida)

    streams = probe(salida)["streams"]
    resumen = [(s["codec_type"], s["codec_name"], s.get("channels"))
               for s in streams]
    assert resumen == [("video", "h264", None), ("audio", "aac", 1),
                       ("audio", "mp3", 2), ("audio", "ac3", 2)]
    audios = streams[1:]
    assert [s["tags"]["language"] for s in audios] == ["eng"] * 3
    # En MP4, ffmpeg guarda el "title" en la caja "name" de la pista.
    assert audios[0]["tags"].get("name") == "AAC mono"
    assert [s["disposition"]["default"] for s in audios] == [1, 0, 0]


@hay_ffmpeg
def test_el_video_no_se_recodifica(tmp_path):
    """Con -c:v copy el H.264 sale idéntico: mismo perfil y mismo número
    de fotogramas."""
    entrada = tmp_path / "entrada"
    salida = tmp_path / "salida.mp4"
    entrada.write_bytes(generar_video(64, 48, segundos=1, audio=True))
    make_bbb_container(entrada, salida)
    original = probe(entrada)["streams"][0]
    copiado = probe(salida)["streams"][0]
    for campo in ("codec_name", "profile", "width", "height", "nb_frames"):
        assert copiado[campo] == original[campo]


@hay_ffmpeg
def test_video_real_sin_audio(tmp_path):
    """Un vídeo sin audio de verdad -> SinPistaDeAudioError."""
    entrada = tmp_path / "entrada"
    entrada.write_bytes(generar_video(64, 48, segundos=1, audio=False))
    with pytest.raises(SinPistaDeAudioError):
        make_bbb_container(entrada, tmp_path / "salida.mp4")
