# S2 – Ejercicio 5: El contenedor de BBB (trabajador)

---

## ❯ Mensaje del orquestador

~~~~markdown
# S2 "MPEG-4 Lab" – instrucciones comunes (léelas antes del ejercicio)

Estás trabajando en el repo de Julio (P1 + S2). Lee primero `CLAUDE.md` y síguelo en todo (arquitectura, `run_ffmpeg` + `ffmpeg_work_dir`, convenciones, tests, git, registro). Fíjate también en cómo están hechos los ejercicios 1 y 2 del S2 (`app/routers/video.py`, `services/video_resize.py`, sus tests y sus secciones de `PROMPTS.md`) y sigue el mismo estilo.

**Modo no interactivo.** Te ha lanzado otro agente (el orquestador) con `claude -p`: **no puedes hacer preguntas** y nadie va a contestar. Si algo no está claro, elige la opción más simple que cumpla el enunciado, sigue adelante y apunta la decisión en la sección *Decisiones* de `PROMPTS.md` (ver abajo). Si algo es imposible (por ejemplo, a FFmpeg le falta un códec), no lo escondas: hazlo lo mejor posible y explícalo.

**Reglas fijas:**

- Rama `Julio-Caballero`. **No hagas push, no cambies de rama, no toques `main`** ni las ramas `ex1-*`.
- Vídeos: `media/bbb.mp4` (Big Buck Bunny completo, 320x180, 24 fps, H.264 Constrained Baseline + AAC estéreo, 62 MB, ~10 min) y `media/bbb_20s.mp4` (sus 20 primeros segundos, 2 MB). **Nunca se suben**; todo lo que generes para probar va en `media/` (está ignorada). Los tests usan vídeos sintéticos (`testsrc`, `sine`), nunca BBB.
- Límites actuales: 20 MB por petición (`MAX_UPLOAD_BYTES`), 30 s de espera al worker (`FFMPEG_TIMEOUT`), worker con 1 CPU. No los cambies salvo que el ejercicio lo diga.
- No adelantes otros ejercicios ni toques la P1 salvo lo que pida el ejercicio.
- Commits pequeños con el formato de `CLAUDE.md`, añadiendo los archivos por su nombre (nunca `git add -A`, nunca `.coverage`).

**Verificación obligatoria** (pon los comandos y su output real en *Cómo lo he verificado*):

1. `python -m pytest -v` (resumen) y `flake8 app services tests`.
2. En local: `uvicorn app.main:app --port 8000` en segundo plano, `curl` reales con `media/bbb_20s.mp4` (o lo que pida el ejercicio) y al menos un caso de error. **Para uvicorn al acabar** (Docker usa el mismo puerto).
3. En Docker (Docker Desktop está abierto): `docker compose up --build -d`, los mismos `curl`, `docker compose logs ffmpeg | tail` para ver que lo ha hecho el worker, y `docker compose down`.
4. Si el resultado es un vídeo o una imagen, **míralo tú**: extrae uno o varios fotogramas a PNG con ffmpeg (en `media/`) y ábrelos con la herramienta Read para comprobar que se ve lo que tiene que verse.

**Documentación:**

- `S2_RESULTS.md` (en la raíz; créalo si no existe, con un título `# S2 – MPEG-4 Lab: resultados`): añade una sección `## Ejercicio N – <nombre>` con lo que pide el *Deliver* del enunciado (tablas, JSON de ejemplo, salidas de ffprobe, rutas de capturas…).
- Capturas o fotogramas que sirvan de prueba: `screenshots/s2/exN_<nombre>.png` (PNG pequeños, sí se suben).
- `PROMPTS.md`: al final, `## Ejercicio N – <nombre>` con estas subsecciones, en este orden:
  - `### Prompt` → escribe **solo** la línea `<!-- PROMPT_EXN -->` (con el número del ejercicio). El orquestador la sustituye por el prompt literal.
  - `### Log del agente` → enlace a `agent_logs/exN_<nombre>.md` (lo genera el orquestador; usa el nombre que te indica el ejercicio).
  - `### Qué hizo la IA` → resumen corto tuyo.
  - `### Decisiones` → las que has tomado tú sin poder preguntar, con el porqué.
  - `### Qué tuve que arreglar a mano` → **vacío** (lo escribe Julio).
  - `### Cómo lo he verificado` → comandos con su output real.

**Al terminar**, tu último mensaje tiene que tener: (1) resumen de lo hecho y de los commits, (2) problemas o dudas que quedan, y (3) **EXPLÍCAMELO TODO**: explicación como profe de los conceptos del ejercicio (qué es, cada argumento de FFmpeg, por qué), enlazada con la teoría de codificación de vídeo, y 2-3 preguntas que le podría hacer el profe a Julio, con respuesta. Julio la estudiará desde el log.

---
# Ejercicio 5 – El contenedor de BBB (1 vídeo + 3 audios)

> **The BBB container.** Cut BBB into a 20 seconds video. Export its audio as AAC mono, as MP3 stereo with a lower bitrate, and as AC3. Package the video + the 3 audio tracks in a single .mp4 with FFmpeg.
> Deliver: endpoint + ffprobe output of the final MP4 showing 4 tracks

## Qué quiero

- `POST /video/bbb-container` en `app/routers/video.py`, service `services/video_container.py`. Entrada: el vídeo (BBB completo) y, opcional, `start` en segundos (por defecto 0; duración fija de 20 s). Salida: un MP4 con **4 pistas**:
  1. vídeo: el mismo H.264, **sin recodificar** (`-c:v copy`), recortado a 20 s;
  2. audio AAC **mono**;
  3. audio MP3 **estéreo** con bitrate más bajo que el original (p. ej. 96 kb/s; el original es AAC ~160 kb/s);
  4. audio AC3.
  Mejor en **un solo comando** de ffmpeg (varios `-map` del mismo audio, y `-c:a:N`/`-b:a:N`/`-ac:a:N` por pista). Pon un título a cada pista de audio con `-metadata:s:a:N title=...` y `language`. Vídeo sin audio → 400.
- **Límite de subida (decidido):** BBB completo pesa 62 MB y el límite es 20 MB. Añade en `app/limites.py` un límite propio para las rutas `/video/` (`MAX_VIDEO_UPLOAD_BYTES`, por defecto 100 MB, configurable por variable de entorno igual que el otro) sin cambiar el de imágenes. Tests de los dos límites. Explica en el docstring y en `CLAUDE.md` (sección de límites) por qué.
- Comprueba que el ffmpeg de Alpine tiene `libmp3lame` y `ac3` (`ffmpeg -encoders`). Si faltara algo, dilo y busca la solución más simple.
- `S2_RESULTS.md`, Ejercicio 5: el comando final, y el output de `ffprobe -hide_banner media/bbb_container.mp4` (y uno más corto con `-show_entries stream=index,codec_type,codec_name,channels,bit_rate` en JSON) mostrando las 4 pistas. Explica por qué MP4 puede llevar varias pistas de audio (contenedor ≠ códec).
- Tests con un vídeo sintético con audio.

Log: `agent_logs/ex5_container.md`.
~~~~

*Sesión `e42c4255-ed3a-4c94-85b6-304c995f429d` · modelo `claude-opus-5-5` · permisos `auto`*

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && ls && cat app/limites.py app/routers/video.py && ls services tests && cat app/main.py
```

<details><summary>resultado</summary>

```text
AI_ATTACKS.md
AI_REVIEW.md
CLAUDE.md
Dockerfile
EX1_COMPARISON.md
EX5_JUSTIFICATION.md
PROMPTS.md
README.md
S2_RESULTS.md
agent_logs
app
ataques
docker-compose.yml
ffmpeg
media
pytest.ini
requirements-dev.txt
requirements-test.txt
requirements.txt
s1
screenshots
services
tests
"""Límites de la API contra abusos (ejercicio 10: "AI as attacker").

En el ejercicio 10 atacamos la API (ver AI_ATTACKS.md) y funcionaron tres
ataques. Aquí están las defensas, en un solo sitio:

1. **Tamaño máximo del cuerpo de la petición** (``LimiteCuerpo``): un
   archivo de 300 MB se cargaba entero en memoria aunque luego diera 400.
… (660 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat services/video_resize.py services/video_info.py && cat tests/test_limites.py | head -80 && cat tests/conftest.py tests/helpers.py
```

<details><summary>resultado</summary>

```text
"""Cambiar la resolución de un vídeo con FFmpeg vía ``run_ffmpeg``. S2, ex2.

La salida es SIEMPRE un MP4 de exactamente ``width`` x ``height`` píxeles,
con vídeo H.264 (``libx264``, ``yuv420p``) y, si la entrada tiene audio, el
primer audio recodificado a AAC.

Relación de aspecto: el filtro ``scale=W:H`` estira el vídeo a ese tamaño
EXACTO, sin recortar ni añadir bandas negras. Si la proporción pedida no es
la del original (por ejemplo 640x640 a partir de un 16:9), la imagen se
**deforma**: es lo que pide el ejercicio y está bien así. Para que esa
deformación se vea de verdad se añade ``setsar=1``: sin él, ``scale``
pondría un SAR (forma de cada píxel) no cuadrado para que el reproductor
lo volviera a mostrar con la proporción original, y el vídeo no se vería
del tamaño pedido.

Por qué hay que recodificar: con ``-c copy`` ffmpeg copia los paquetes
comprimidos tal cual, sin decodificarlos; los filtros (``-vf``) trabajan
sobre fotogramas decodificados, así que un cambio de resolución obliga a
decodificar, escalar y volver a codificar.

Por qué ancho y alto pares: en ``yuv420p`` el croma (U y V) tiene la mitad
de ancho y la mitad de alto que la luma (4:2:0, un valor de color para cada
bloque de 2x2 píxeles). Con un tamaño impar, ``libx264`` se niega a
codificar ("width not divisible by 2"). La API ya lo garantiza con
``multiple_of=2`` (422 si no).

Este módulo no comprueba nada de HTTP: lo hace ``app/routers/video.py``.

Fuentes:
    - Filtro ``scale``: https://ffmpeg.org/ffmpeg-filters.html#scale-1
… (666 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat tests/test_api_video_info.py | head -80 && cat tests/test_video_resize.py | head -60 && tail -150 PROMPTS.md && cat S2_RESULTS.md | head -40 && grep -n "##" S2_RESULTS.md && ls agent_logs screenshots/s2 && cat docker-compose.yml ffmpeg/Dockerfile
```

<details><summary>resultado</summary>

```text
<persisted-output>
Output too large (31.9KB). Full output saved to: /Users/juliocaballerocarrion/.claude/projects/-Users-juliocaballerocarrion-Desktop-Uni-Audio-Coding-P1-Ship-it-P1---Ship-it-/e42c4255-ed3a-4c94-85b6-304c995f429d/tool-results/bb9bz97sn.txt

Preview (first 2KB):
"""Tests de POST /video/info (S2, ex4).

- **Con ffmpeg/ffprobe de verdad** (fixture ``ffmpeg_de_verdad``): en
  local, los del Mac; dentro de ``docker compose run api pytest``, el
  worker por el volumen (trabajo ``.probe``).
- **Con el service parcheado** (``monkeypatch``): para los errores 500.

Los vídeos son sintéticos (``testsrc`` + ``sine``), nunca Big Buck Bunny.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - Subir archivos con TestClient (``files=``):
      https://www.python-httpx.org/quickstart/#sending-multipart-file-uploads
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
"""

import pytest

from services.ffmpeg_runner import FFmpegError, FFmpegTimeoutError
from services.video_info import SinPistaDeVideoError
from tests.helpers import generar_video

URL = "/video/info"


def _subir(client, contenido: bytes, nombre: str = "video.mp4"):
… (27 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 80,200p tests/test_api_video_info.py; head -70 tests/test_video_info.py
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && grep -n "^#" PROMPTS.md | tail -30; grep -n "^#" S2_RESULTS.md; ls agent_logs screenshots/s2; cat docker-compose.yml ffmpeg/Dockerfile; grep -n -i "límite\|limite" CLAUDE.md
```

<details><summary>resultado</summary>

```text
    assert client.post(URL).status_code == 422


def test_sin_pista_de_video_da_400(client, monkeypatch):
    """Un archivo sin vídeo (p. ej. un WAV) -> 400."""
    def sin_video(entrada):
        raise SinPistaDeVideoError("sin vídeo")

    monkeypatch.setattr("app.routers.video.get_video_info", sin_video)
    r = _subir(client, b"wav")
    assert r.status_code == 400
    assert "ninguna pista de vídeo" in r.json()["detail"]


@pytest.mark.parametrize("error, codigo, texto", [
    (FFmpegError("ffprobe falló"), 400, "no es un vídeo"),
    (FFmpegTimeoutError("timeout"), 500, "no responde"),
    (FileNotFoundError("ffprobe"), 500, "no está instalado"),
])
def test_errores_de_ffprobe(client, monkeypatch, error, codigo, texto):
    """ffprobe falla con el archivo -> 400; el worker no responde o no
    hay ffprobe -> 500."""
    def falla(entrada):
        raise error

    monkeypatch.setattr("app.routers.video.get_video_info", falla)
    r = _subir(client, b"video")
    assert r.status_code == codigo
    assert texto in r.json()["detail"]

… (102 líneas más)
```

</details>

<details><summary>resultado</summary>

```text
2499:## Ejercicio 3 – Chroma subsampling
2501:### Prompt
2504:# S2 "MPEG-4 Lab" – instrucciones comunes (léelas antes del ejercicio)
2540:# Ejercicio 3 – Chroma subsampling de un vídeo
2545:## Qué quiero
2560:### Log del agente
2564:### Qué hizo la IA
2587:### Decisiones
2616:### Revisión del orquestador
2638:### Qué tuve que arreglar a mano
2640:### Cómo lo he verificado
2650:# --- En local (uvicorn, ffmpeg del Mac) ---
2691:# --- En Docker (docker compose up --build -d) ---
2722:## Ejercicio 4 – Información de un vídeo
2724:### Prompt
2727:# S2 "MPEG-4 Lab" – instrucciones comunes (léelas antes del ejercicio)
2763:# Ejercicio 4 – Información de un vídeo (y resolver ffprobe)
2768:## Primero: el punto abierto de `ffprobe` (decidido)
2778:## Después: el endpoint
2789:### Log del agente
2793:### Qué hizo la IA
2823:### Decisiones
2856:### Revisión del orquestador
2876:### Qué tuve que arreglar a mano
2878:### Cómo lo he verificado
2888:# Worker real en el Mac contra una cola temporal (FFMPEG_JOBS_DIR=$T/jobs
2889:# sh ffmpeg/worker.sh) y run_ffprobe/run_ffmpeg con FFMPEG_MODE=volume:
2911:# --- En local (uvicorn, ffmpeg/ffprobe del Mac) ---
2931:# --- En Docker (docker compose up --build -d) ---
2955:# ffmpeg sigue funcionando con el worker nuevo:
… (331 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 2722,2730p PROMPTS.md; sed -n 2786,2990p PROMPTS.md
```

<details><summary>resultado</summary>

```text
## Ejercicio 4 – Información de un vídeo

### Prompt

~~~~markdown
# S2 "MPEG-4 Lab" – instrucciones comunes (léelas antes del ejercicio)

Estás trabajando en el repo de Julio (P1 + S2). Lee primero `CLAUDE.md` y síguelo en todo (arquitectura, `run_ffmpeg` + `ffmpeg_work_dir`, convenciones, tests, git, registro). Fíjate también en cómo están hechos los ejercicios 1 y 2 del S2 (`app/routers/video.py`, `services/video_resize.py`, sus tests y sus secciones de `PROMPTS.md`) y sigue el mismo estilo.

Log: `agent_logs/ex4_info.md`.
~~~~

### Log del agente

[agent_logs/ex4_info.md](agent_logs/ex4_info.md)

### Qué hizo la IA

- **`run_ffprobe`** en `services/ffmpeg_runner.py`: ejecuta `ffprobe` y
  devuelve su stdout, con las mismas validaciones y errores que
  `run_ffmpeg` (el mensaje dice `ffprobe falló`). `run_ffmpeg` y
  `run_ffprobe` comparten ahora `_ejecutar` / `_run_local` / `_run_volume`
  con el programa como parámetro. En `volume` el trabajo se llama
  `<id>.probe` y la API lee `<id>.out` (y lo borra en la limpieza).
- **`ffmpeg/worker.sh`**: acepta `*.job` (ffmpeg) y `*.probe` (ffprobe),
  con un `case` como lista blanca. Para `.probe` el stdout va a
  `<id>.out.tmp` en la cola y se mueve a `<id>.out` **antes** del `.done`.
  El log dice qué programa ejecuta (`empieza ffprobe (7 argumentos)`).
- **Dockerfile de FFmpeg**: sin cambios; el paquete `ffmpeg` de Alpine ya
  trae `/usr/bin/ffprobe` (`ffmpeg-8.1.4-r0`).
… (163 líneas más)
```

</details>

⏺ Reviewing the repo is done; now checking that FFmpeg has the encoders (local and Alpine).

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && ffmpeg -hide_banner -encoders 2>/dev/null | grep -E " (aac|libmp3lame|ac3|ac3_fixed) " ; docker compose build ffmpeg -q 2>&1 | tail -2; docker compose run --rm --entrypoint ffmpeg ffmpeg -hide_banner -encoders 2>/dev/null | grep -E " (aac|libmp3lame|ac3|ac3_fixed) "
```

<details><summary>resultado</summary>

```text
 A....D aac                  AAC (Advanced Audio Coding)
 A..... aac_at               aac (AudioToolbox) (codec aac)
 A....D ac3                  ATSC A/52A (AC-3)
 A....D ac3_fixed            ATSC A/52A (AC-3) (codec ac3)
 A....D libmp3lame           libmp3lame MP3 (MPEG audio layer 3) (codec mp3)
 Image practice1-ffmpeg Building 
 Image practice1-ffmpeg Built 
 A....D aac                  AAC (Advanced Audio Coding)
 A....D ac3                  ATSC A/52A (AC-3)
 A....D ac3_fixed            ATSC A/52A (AC-3) (codec ac3)
 A....D libmp3lame           libmp3lame MP3 (MPEG audio layer 3) (codec mp3)
```

</details>

⏺ Both local FFmpeg and Alpine's have `aac`, `libmp3lame` and `ac3`. Next I'll try the command by hand on BBB.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && ffprobe -v error -show_entries stream=index,codec_type,codec_name,bit_rate,channels:stream_tags=language,handler_name:stream_disposition=default -of compact media/bbb.mp4; time ffmpeg -v error -y -ss 0 -t 20 -i media/bbb.mp4 -map 0:v:0 -map 0:a:0 -map 0:a:0 -map 0:a:0 -c:v copy -c:a:0 aac -ac:a:0 1 -b:a:0 64k -c:a:1 libmp3lame -ac:a:1 2 -b:a:1 96k -c:a:2 ac3 -b:a:2 192k -metadata:s:a:0 title="AAC mono" -metadata:s:a:0 language=eng -metadata:s:a:1 title="MP3 stereo 96k" -metadata:s:a:1 language=eng -metadata:s:a:2 title="AC3 stereo" -metadata:s:a:2 language=eng media/try.mp4 && ffprobe -hide_banner media/try.mp4
```

<details><summary>resultado</summary>

```text
stream|index=0|codec_name=h264|codec_type=video|bit_rate=702655|disposition:default=1|tag:language=und|tag:handler_name=\fVideoHandler
stream|index=1|codec_name=aac|codec_type=audio|channels=2|bit_rate=159997|disposition:default=1|tag:language=und|tag:handler_name=\fSoundHandler
ffmpeg -v error -y -ss 0 -t 20 -i media/bbb.mp4 -map 0:v:0 -map 0:a:0 -map     0.29s user 0.04s system 190% cpu 0.174 total
[mov,mp4,m4a,3gp,3g2,mj2 @ 0x76f1038000] UDTA parsing failed retrying raw
    Last message repeated 2 times
Input #0, mov,mp4,m4a,3gp,3g2,mj2, from 'media/try.mp4':
  Metadata:
    major_brand     : isom
    minor_version   : 512
    compatible_brands: isomdby1iso2avc1mp41
    title           : Big Buck Bunny
    artist          : Blender Foundation
    composer        : Blender Foundation
    date            : 2008
    encoder         : Lavf63.16.100
  Duration: 00:00:20.02, start: 0.000000, bitrate: 1015 kb/s
  Stream #0:0[0x1](und): Video: h264 (Constrained Baseline) (avc1 / 0x31637661), yuv420p(progressive), 320x180 [SAR 1:1 DAR 16:9], 656 kb/s, 24 fps, 24 tbr, 12288 tbn (default)
    Metadata:
      handler_name    : VideoHandler
  Stream #0:1[0x2](eng): Audio: aac (LC) (mp4a / 0x6134706D), 48000 Hz, mono, fltp, 64 kb/s (default)
    Metadata:
      handler_name    : SoundHandler
      name            : AAC mono
  Stream #0:2[0x3](eng): Audio: mp3 (mp3float) (mp4a / 0x6134706D), 48000 Hz, stereo, fltp, 96 kb/s (default)
    Metadata:
      handler_name    : SoundHandler
      name            : MP3 stereo 96k
  Stream #0:3[0x4](eng): Audio: ac3 (ac-3 / 0x332D6361), 48000 Hz, stereo, fltp, 192 kb/s, start 0.016000 (default)
    Metadata:
      handler_name    : SoundHandler
… (3 líneas más)
```

</details>

⏺ Works in 0.17 s. Two things to clean up: the `UDTA parsing failed` warning and all 3 audios being `default`. Checking where the warning comes from:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && B="-v error -y -t 20 -i bbb.mp4 -map 0:v:0 -map 0:a:0 -map 0:a:0 -map 0:a:0 -c:v copy -c:a:0 aac -ac:a:0 1 -b:a:0 64k -c:a:1 libmp3lame -ac:a:1 2 -b:a:1 96k -c:a:2 ac3 -b:a:2 192k"; ffmpeg $B t1.mp4; ffprobe -hide_banner t1.mp4 2>&1 | grep -i udta; echo ---; ffmpeg $B -map_metadata -1 -metadata:s:a:0 title=X t2.mp4; ffprobe -hide_banner t2.mp4 2>&1 | grep -iE "udta|name|title"; echo ---; ffmpeg $B -metadata:s:a:0 title=X t3.mp4; ffprobe -hide_banner t3.mp4 2>&1 | grep -iE "udta|name  |title"; ffprobe -v error -show_entries format_tags -of compact bbb.mp4
```

<details><summary>resultado</summary>

```text
ffmpeg version 9.1 Copyright (c) 2000-2026 the FFmpeg developers
  built with Apple clang version 21.0.0 (clang-2100.4.1.1)
  configuration: --prefix=/opt/homebrew/Cellar/ffmpeg/9.1 --enable-shared --enable-pthreads --enable-version3 --cc=clang --host-cflags= --host-ldflags= --enable-ffplay --enable-gpl --enable-libsvtav1 --enable-libopus --enable-libx264 --enable-libmp3lame --enable-libdav1d --enable-libvmaf --enable-libvpx --enable-libx265 --enable-openssl --enable-videotoolbox --enable-audiotoolbox --disable-libxcb --disable-xlib --enable-neon
  libavutil      61. 19.100 / 61. 19.100
  libavcodec     63. 24.100 / 63. 24.100
  libavformat    63. 16.100 / 63. 16.100
  libavdevice    63.  5.100 / 63.  5.100
  libavfilter    12.  8.100 / 12.  8.100
  libswscale     10.  5.100 / 10.  5.100
  libswresample   7.  6.100 /  7.  6.100
Unrecognized option 'v error -y -t 20 -i bbb.mp4 -map 0:v:0 -map 0:a:0 -map 0:a:0 -map 0:a:0 -c:v copy -c:a:0 aac -ac:a:0 1 -b:a:0 64k -c:a:1 libmp3lame -ac:a:1 2 -b:a:1 96k -c:a:2 ac3 -b:a:2 192k'.
Error splitting the argument list: Option not found
---
ffmpeg version 9.1 Copyright (c) 2000-2026 the FFmpeg developers
  built with Apple clang version 21.0.0 (clang-2100.4.1.1)
  configuration: --prefix=/opt/homebrew/Cellar/ffmpeg/9.1 --enable-shared --enable-pthreads --enable-version3 --cc=clang --host-cflags= --host-ldflags= --enable-ffplay --enable-gpl --enable-libsvtav1 --enable-libopus --enable-libx264 --enable-libmp3lame --enable-libdav1d --enable-libvmaf --enable-libvpx --enable-libx265 --enable-openssl --enable-videotoolbox --enable-audiotoolbox --disable-libxcb --disable-xlib --enable-neon
  libavutil      61. 19.100 / 61. 19.100
  libavcodec     63. 24.100 / 63. 24.100
  libavformat    63. 16.100 / 63. 16.100
  libavdevice    63.  5.100 / 63.  5.100
  libavfilter    12.  8.100 / 12.  8.100
  libswscale     10.  5.100 / 10.  5.100
  libswresample   7.  6.100 /  7.  6.100
Unrecognized option 'v error -y -t 20 -i bbb.mp4 -map 0:v:0 -map 0:a:0 -map 0:a:0 -map 0:a:0 -c:v copy -c:a:0 aac -ac:a:0 1 -b:a:0 64k -c:a:1 libmp3lame -ac:a:1 2 -b:a:1 96k -c:a:2 ac3 -b:a:2 192k'.
Error splitting the argument list: Option not found
---
ffmpeg version 9.1 Copyright (c) 2000-2026 the FFmpeg developers
  built with Apple clang version 21.0.0 (clang-2100.4.1.1)
  configuration: --prefix=/opt/homebrew/Cellar/ffmpeg/9.1 --enable-shared --enable-pthreads --enable-version3 --cc=clang --host-cflags= --host-ldflags= --enable-ffplay --enable-gpl --enable-libsvtav1 --enable-libopus --enable-libx264 --enable-libmp3lame --enable-libdav1d --enable-libvmaf --enable-libvpx --enable-libx265 --enable-openssl --enable-videotoolbox --enable-audiotoolbox --disable-libxcb --disable-xlib --enable-neon
  libavutil      61. 19.100 / 61. 19.100
… (9 líneas más)
```

</details>

⏺ zsh doesn't word-split variables; retrying with bash.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && bash -c '
B="-v error -y -t 20 -i bbb.mp4 -map 0:v:0 -map 0:a:0 -map 0:a:0 -map 0:a:0 -c:v copy -c:a:0 aac -ac:a:0 1 -b:a:0 64k -c:a:1 libmp3lame -ac:a:1 2 -b:a:1 96k -c:a:2 ac3 -b:a:2 192k"
ffmpeg $B t1.mp4; ffprobe -hide_banner t1.mp4 2>&1 | grep -i udta; echo ---
ffmpeg $B -metadata:s:a:0 title=X t3.mp4; ffprobe -hide_banner t3.mp4 2>&1 | grep -iE "udta|title|name  "; echo ---
ffmpeg $B -map_metadata -1 -metadata:s:a:0 title=X t2.mp4; ffprobe -hide_banner t2.mp4 2>&1 | grep -iE "udta|title|name  "; echo ---
ffmpeg $B -metadata:s:a:0 title=X t4.mov; ffprobe -hide_banner t4.mov 2>&1 | grep -iE "udta|title|name  "; echo ---
ffmpeg $B -metadata:s:a:0 handler_name=X t5.mp4; ffprobe -hide_banner t5.mp4 2>&1 | grep -iE "udta|title|handler"'
```

<details><summary>resultado</summary>

```text
---
    title           : Big Buck Bunny
      handler_name    : VideoHandler
      handler_name    : SoundHandler
      name            : X
      handler_name    : SoundHandler
      handler_name    : SoundHandler
---
      handler_name    : VideoHandler
      handler_name    : SoundHandler
      name            : X
      handler_name    : SoundHandler
      handler_name    : SoundHandler
---
    title           : Big Buck Bunny
      handler_name    : VideoHandler
      handler_name    : SoundHandler
      name            : X
      handler_name    : SoundHandler
      handler_name    : SoundHandler
---
    title           : Big Buck Bunny
      handler_name    : VideoHandler
      handler_name    : X
      handler_name    : SoundHandler
      handler_name    : SoundHandler
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && bash -c '
B="-v error -y -t 20 -i bbb.mp4 -map 0:v:0 -map 0:a:0 -map 0:a:0 -map 0:a:0 -c:v copy -c:a:0 aac -ac:a:0 1 -b:a:0 64k -c:a:1 libmp3lame -ac:a:1 2 -b:a:1 96k -c:a:2 ac3 -b:a:2 192k"
ffmpeg $B -metadata:s:a:0 "title=AAC mono" t6.mp4; ffprobe -v warning t6.mp4; echo "--- t6 done"
ffmpeg $B -metadata:s:a:0 language=eng t7.mp4; ffprobe -v warning t7.mp4; echo "--- t7 done"
ffmpeg $B -metadata:s:a:0 title=X -metadata:s:a:0 language=eng t8.mp4; ffprobe -v warning t8.mp4; echo "--- t8 done"'
```

<details><summary>resultado</summary>

```text
[mov,mp4,m4a,3gp,3g2,mj2 @ 0x7843018000] UDTA parsing failed retrying raw
--- t6 done
--- t7 done
--- t8 done
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && for t in "AACmono" "AAC mono" "AB" "ABC" "ABCD" "ABCDEFGH" "AAC-mono"; do ffmpeg -v error -y -t 2 -i bbb_20s.mp4 -map 0:a:0 -c:a aac -metadata:s:a:0 "title=$t" tt.mp4; printf "%s => " "$t"; ffprobe -v warning tt.mp4 2>&1 | head -1; echo; done
```

<details><summary>resultado</summary>

```text
AACmono => [mov,mp4,m4a,3gp,3g2,mj2 @ 0x7a29018000] UDTA parsing failed retrying raw

AAC mono => [mov,mp4,m4a,3gp,3g2,mj2 @ 0x748301c000] UDTA parsing failed retrying raw

AB => 
ABC => 
ABCD => 
ABCDEFGH => [mov,mp4,m4a,3gp,3g2,mj2 @ 0x748b03c000] UDTA parsing failed retrying raw

AAC-mono => [mov,mp4,m4a,3gp,3g2,mj2 @ 0x770b03c000] UDTA parsing failed retrying raw
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && ffmpeg -v error -y -ss 60 -i bbb.mp4 -t 20 -map 0:v:0 -map 0:a:0 -map 0:a:0 -map 0:a:0 -c:v copy -c:a:0 aac -ac:a:0 1 -b:a:0 64k -c:a:1 libmp3lame -ac:a:1 2 -b:a:1 96k -c:a:2 ac3 -b:a:2 192k -disposition:a:0 default -disposition:a:1 0 -disposition:a:2 0 t60.mp4 && ffprobe -v error -show_entries format=duration:stream=index,codec_name,start_time,duration,nb_frames:stream_disposition=default -of compact t60.mp4; ffprobe -v error -select_streams v -skip_frame nokey -show_entries frame=pts_time -of csv bbb.mp4 -read_intervals 50%+30 | head
```

<details><summary>resultado</summary>

```text
stream|index=0|codec_name=h264|start_time=0.000000|duration=20.000000|nb_frames=480|disposition:default=1
stream|index=1|codec_name=aac|start_time=0.000000|duration=20.000000|nb_frames=939|disposition:default=1
stream|index=2|codec_name=mp3|start_time=0.000000|duration=20.000000|nb_frames=835|disposition:default=0
stream|index=3|codec_name=ac3|start_time=0.000000|duration=20.000000|nb_frames=626|disposition:default=0
format|duration=20.000000
frame,50.000000
frame,50.500000
frame,51.000000
frame,51.500000
frame,52.000000
frame,52.500000
frame,53.000000
frame,53.500000
frame,54.000000
frame,54.500000
```

</details>

⏺ BBB has a keyframe every 0.5 s, so cuts at whole seconds are exact even with `-c:v copy`. Writing the service now.

**🔧 Write**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/services/video_container.py

"""El contenedor de BBB: 1 vídeo + 3 audios en un solo MP4. S2, ex5.

Recorta el vídeo a 20 s (a partir de ``start``) y empaqueta en UN MP4:

====  =======  ================================================  =========
pista tipo     códec                                             bitrate
====  =======  ================================================  =========
0     vídeo    el H.264 original, **sin recodificar** (copia)    el mismo
1     audio    AAC, **mono** (``-ac 1``)                         64 kb/s
2     audio    MP3 (``libmp3lame``), **estéreo**                 96 kb/s
3     audio    AC-3 (Dolby Digital), estéreo                     192 kb/s
====  =======  ================================================  =========

Todo con **un solo comando** de ffmpeg::

    ffmpeg -y -ss <start> -i <entrada> -t 20
        -map 0:v:0 -map 0:a:0 -map 0:a:0 -map 0:a:0
        -c:v copy
        -c:a:0 aac        -ac:a:0 1 -b:a:0 64k
        -c:a:1 libmp3lame -ac:a:1 2 -b:a:1 96k
        -c:a:2 ac3        -ac:a:2 2 -b:a:2 192k
        -metadata:s:a:0 title=AAC mono -metadata:s:a:0 language=eng
        -metadata:s:a:1 title=MP3 estéreo 96 kb/s ...
        -metadata:s:a:2 title=AC3 estéreo 192 kb/s ...
        -disposition:a:0 default -disposition:a:1 0 -disposition:a:2 0
        <salida.mp4>

Cómo funciona:

- **Varios ``-map`` del mismo audio.** Cada ``-map`` crea UNA pista de
  salida. Mapear ``0:a:0`` tres veces crea tres pistas de audio a partir
  del mismo audio de entrada; ffmpeg lo decodifica una vez y lo manda a
  tres encoders distintos.
- **Opciones por pista** (``-c:a:N``, ``-b:a:N``, ``-ac:a:N``): el
  "stream specifier" ``a:N`` es "la N-ésima pista de audio DE SALIDA" (la
  1 es ``a:0``, porque la de vídeo no cuenta). ``-ac`` cambia el número
  de canales (2 -> 1 mezcla izquierda y derecha en mono).
- **``-c:v copy``**: los paquetes H.264 pasan tal cual, sin decodificar
  ni volver a codificar (cero pérdidas y casi instantáneo). Por eso el
  corte solo puede empezar en un fotograma clave (I): con ``-ss`` antes de
… (164 líneas más)
```

<details><summary>resultado</summary>

```text
File created successfully at: /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/services/video_container.py (file state is current in your context — no need to Read it back)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && grep -n "encoding\|write_text\|\\\\n" services/ffmpeg_runner.py | head; grep -n "read\|while" ffmpeg/worker.sh | head -20
```

<details><summary>resultado</summary>

```text
179:    return "\n".join(texto.strip().splitlines()[-LINEAS_STDERR:])
191:    return (f"{programa} falló (código {codigo}){donde}:\n"
214:        if "\n" in arg or "\x00" in arg:
338:    # Un argumento por línea, y la última línea también acaba en "\n"
340:    contenido = "".join(arg + "\n" for arg in args)
345:        temporal.write_text(contenido, encoding="utf-8")
372:            return salida.read_text(encoding="utf-8", errors="replace")
410:    lineas = fallo.read_text(encoding="utf-8", errors="replace").splitlines()
416:    return codigo, "\n".join(lineas[1:])
39:#   - "read" de POSIX (IFS= y -r):
40:#     https://pubs.opengroup.org/onlinepubs/9799919799/utilities/read.html
118:    #    IFS=  -> read no quita espacios del principio/final de la línea.
119:    #    -r    -> read no interpreta las barras invertidas "\".
125:    while IFS= read -r linea || [ -n "$linea" ]; do
190:# Crear la cola si no existe (volumen recién creado). Si no se puede
200:while [ "$parar" -eq 0 ]; do
```

</details>

⏺ UTF-8 passes through the worker unchanged; I'll confirm in Docker. Now the video upload limit in `app/limites.py`:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python - <<'EOF'
from pathlib import Path
p = Path("app/limites.py")
s = p.read_text()

s = s.replace('''Los tres valores se pueden cambiar con variables de entorno (se leen al
arrancar la API).
''', '''Los valores se pueden cambiar con variables de entorno (se leen al
arrancar la API).

**S2, ex5: límite propio para los vídeos.** Los 20 MB están pensados para
imágenes, pero el ex5 pide recortar Big Buck Bunny COMPLETO
(``media/bbb.mp4``, 62 MB): con 20 MB daría 413. Las rutas que empiezan
por ``/video/`` tienen su propio límite, ``MAX_VIDEO_BYTES`` (100 MB por
defecto, variable ``MAX_VIDEO_UPLOAD_BYTES``); el resto de la API sigue
con 20 MB. Por qué así y no subiendo el límite general:

- Las imágenes no necesitan más: un PNG de 100 MB solo serviría para
  atacar (``comprobar_pixeles`` mira los píxeles, pero el archivo ya se
  habría recibido y guardado entero).
- 100 MB da margen sobre los 62 MB de BBB sin abrir la puerta a vídeos
  enormes. Coste en memoria de la API: el cuerpo se guarda en un temporal
  (``/tmp``, que en Docker es memoria), luego se lee entero y se escribe
  en el volumen; unos 2-3 veces el archivo por petición. Con
  ``MAX_PESADAS`` = 4 a la vez, ~1,2 GB en el peor caso, dentro de los
  2,5 GB del contenedor de la API.
- Se decide por la RUTA (``scope["path"]``), que se conoce antes de leer
  el cuerpo: así se sigue cortando con 413 sin leer ni un byte de más.
''')

s = s.replace('''MAX_BYTES = int(os.environ.get("MAX_UPLOAD_BYTES", 20 * 1024 * 1024))
''', '''MAX_BYTES = int(os.environ.get("MAX_UPLOAD_BYTES", 20 * 1024 * 1024))

# S2, ex5: 100 MB por petición en las rutas /video/ (ver arriba). BBB
# completo (320x180, ~10 min) pesa 62 MB.
MAX_VIDEO_BYTES = int(os.environ.get("MAX_VIDEO_UPLOAD_BYTES",
                                     100 * 1024 * 1024))

# Prefijo de las rutas que usan MAX_VIDEO_BYTES (el del router de vídeo).
PREFIJO_VIDEO = "/video/"
''')

s = s.replace('''class LimiteCuerpo:
    """Middleware ASGI que corta las peticiones de más de ``max_bytes``.
''', '''class LimiteCuerpo:
    """Middleware ASGI que corta las peticiones de más de ``max_bytes``
    (o de ``max_bytes_video`` si la ruta empieza por ``/video/``).
''')

s = s.replace('''    def __init__(self, app: Any, max_bytes: int = MAX_BYTES) -> None:
        self.app = app
        self.max_bytes = max_bytes
''', '''    def __init__(self, app: Any, max_bytes: int = MAX_BYTES,
                 max_bytes_video: int = MAX_VIDEO_BYTES) -> None:
        self.app = app
        self.max_bytes = max_bytes
        self.max_bytes_video = max_bytes_video

    def limite_para(self, ruta: str) -> int:
        """Bytes máximos para una ruta: el de vídeo (S2, ex5) o el normal.

        Args:
            ruta: La ruta de la petición (``scope["path"]``).

        Returns:
            ``max_bytes_video`` si empieza por ``/video/``; si no,
            ``max_bytes``.
        """
        if ruta.startswith(PREFIJO_VIDEO):
            return self.max_bytes_video
        return self.max_bytes
''')

s = s.replace('''        cabeceras = dict(scope.get("headers", []))
        declarado = cabeceras.get(b"content-length", b"")
        if declarado.isdigit() and int(declarado) > self.max_bytes:
            await _responder_413(send, self.max_bytes)
            return
''', '''        limite = self.limite_para(scope.get("path", ""))
        cabeceras = dict(scope.get("headers", []))
        declarado = cabeceras.get(b"content-length", b"")
        if declarado.isdigit() and int(declarado) > limite:
            await _responder_413(send, limite)
            return
''')
s = s.replace('''                if recibidos > self.max_bytes:''', '''                if recibidos > limite:''')
s = s.replace('''        if excedido and not respuesta_empezada:
            await _responder_413(send, self.max_bytes)''', '''        if excedido and not respuesta_empezada:
            await _responder_413(send, limite)''')
p.write_text(s)
EOF
grep -n "self.max_bytes\b\|limite" app/limites.py | head -20
```

<details><summary>resultado</summary>

```text
102:                         limite: int) -> None:
107:                  f"{limite // (1024 * 1024)} MB)."
134:        self.max_bytes = max_bytes
137:    def limite_para(self, ruta: str) -> int:
149:        return self.max_bytes
157:        limite = self.limite_para(scope.get("path", ""))
160:        if declarado.isdigit() and int(declarado) > limite:
161:            await _responder_413(send, limite)
168:        async def receive_con_limite() -> dict:
173:                if recibidos > limite:
191:            await self.app(scope, receive_con_limite, send_vigilado)
195:            await _responder_413(send, limite)
```

</details>

⏺ Now the endpoint in `app/routers/video.py`:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python - <<'EOF'
from pathlib import Path
p = Path("app/routers/video.py")
s = p.read_text()

def rep(a, b):
    global s
    assert a in s, a
    s = s.replace(a, b, 1)

rep('''"""Router de vídeo (S2 – MPEG-4 Lab): ``POST /video/resize`` (ex2),
``POST /video/chroma`` (ex3) y ``POST /video/info`` (ex4).''',
'''"""Router de vídeo (S2 – MPEG-4 Lab): ``POST /video/resize`` (ex2),
``POST /video/chroma`` (ex3), ``POST /video/info`` (ex4) y
``POST /video/bbb-container`` (ex5).''')

rep('''al worker.

Límites''', '''al worker.

``/video/bbb-container`` (ex5) devuelve un MP4 con 4 pistas (vídeo copiado
+ AAC mono + MP3 estéreo + AC3) de 20 s (``services/video_container.py``).
Tampoco usa ``check_video``: el service ya mira con ffprobe que haya vídeo
y audio y que ``start`` caiga dentro del vídeo.

Límites''')

rep('''Límites (punto abierto de ``CLAUDE.md``, decidido en el ex2: NO se
cambian). Se mantienen los de las imágenes de la P1:

- **20 MB por petición** (``MAX_UPLOAD_BYTES``, middleware ``LimiteCuerpo``
  de ``app/limites.py``): un vídeo más grande recibe 413 antes de llegar
  aquí. Big Buck Bunny entero (``media/bbb.mp4``, ~62 MB) NO cabe; para
  probar se usa un recorte de 20 s (``media/bbb_20s.mp4``, ~2 MB), que es
  también el vídeo con el que trabaja el resto del S2.''',
'''Límites (punto abierto de ``CLAUDE.md``; en el ex2 se mantuvieron los de
las imágenes y en el ex5 se añadió uno propio para el tamaño):

- **100 MB por petición** en ``/video/*`` (``MAX_VIDEO_UPLOAD_BYTES``,
  desde el ex5; el resto de la API sigue con 20 MB): middleware
  ``LimiteCuerpo`` de ``app/limites.py``, 413 antes de llegar aquí. Así
  cabe Big Buck Bunny entero (``media/bbb.mp4``, ~62 MB), que es la
  entrada del ex5. Hasta el ex4 el límite era 20 MB y se probaba con un
  recorte de 20 s (``media/bbb_20s.mp4``, ~2 MB).''')

rep('''from app.schemas import ChromaMode, VideoInfoOut
from services.ffmpeg_runner import (FFmpegError, FFmpegTimeoutError,
                                    ffmpeg_work_dir)
from services.video_chroma import change_video_chroma
''', '''from app.schemas import ChromaMode, VideoInfoOut
from services.ffmpeg_runner import (FFmpegError, FFmpegTimeoutError,
                                    ffmpeg_work_dir)
from services.video_chroma import change_video_chroma
from services.video_container import (DURACION_S, InicioFueraDelVideoError,
                                      SinPistaDeAudioError,
                                      make_bbb_container)
''')

rep('''# Límites de ancho y alto.''', '''RESPUESTA_MP4_CONTENEDOR = {
    200: {
        "content": {"video/mp4": {}},
        "description": "MP4 de 20 s con 4 pistas: el vídeo original "
                       "copiado (sin recodificar) + audio AAC mono + MP3 "
                       "estéreo 96 kb/s + AC3 estéreo 192 kb/s.",
    },
}

# Límites de ancho y alto.''')

s += '''

@router.post("/bbb-container", response_class=Response,
             responses=RESPUESTA_MP4_CONTENEDOR)
def bbb_container_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo con audio (p. ej. "
                                                 "Big Buck Bunny completo, "
                                                 "como mucho 100 MB).")],
    start: Annotated[float, Form(ge=0, description="Segundo donde empieza "
                                                   "el recorte de 20 s.")] = 0,
) -> Response:
    """Recorta el vídeo a 20 s y lo empaqueta en un MP4 con 4 pistas.

    1. Vídeo: el original **sin recodificar** (``-c:v copy``). El corte
       empieza en el fotograma clave anterior a ``start``.
    2. Audio AAC **mono** (64 kb/s).
    3. Audio MP3 **estéreo** (96 kb/s, menos que el AAC original).
    4. Audio AC3 (Dolby Digital) estéreo (192 kb/s).

    Las tres pistas de audio salen del mismo audio original (el primero) y
    llevan título e idioma; la AAC es la de por defecto. Todo en un solo
    comando de ffmpeg (``services/video_container.py``).

    Args:
        file: Vídeo subido (como mucho 100 MB).
        start: Segundo de inicio (>= 0; por defecto 0). Si quedan menos
            de 20 s, el MP4 sale más corto.

    Returns:
        Response: El MP4 (``video/mp4``).

    Raises:
        HTTPException: 400 si el archivo está vacío, no es un vídeo, no
            tiene audio o ``start`` está fuera del vídeo; 500 si ffmpeg
            falla, no está instalado o el worker no responde.
    """
    datos = file.file.read()
    if not datos:
        raise HTTPException(status_code=400, detail="El archivo está vacío.")

    with ffmpeg_work_dir() as carpeta:
        # Nombres fijos, nunca el del cliente.
        entrada = carpeta / "entrada"
        salida = carpeta / "salida.mp4"
        entrada.write_bytes(datos)
        try:
            make_bbb_container(entrada, salida, start)
        except (FFmpegTimeoutError, FileNotFoundError) as error:
            # Culpa nuestra (worker parado o ffmpeg sin instalar) -> 500.
            # FFmpegTimeoutError va ANTES porque es un FFmpegError.
            raise _error_500(error, "crear el contenedor MP4")
        except SinPistaDeVideoError:
            raise HTTPException(
                status_code=400,
                detail="El archivo no tiene ninguna pista de vídeo.",
            )
        except SinPistaDeAudioError:
            raise HTTPException(
                status_code=400,
                detail="El vídeo no tiene audio: no hay nada que exportar "
                       "a AAC, MP3 y AC3.",
            )
        except InicioFueraDelVideoError as error:
            raise HTTPException(
                status_code=400,
                detail=f"start está fuera del vídeo: {error}.",
            )
        except FFmpegError as error:
            # Si falla ffprobe, el archivo no es un vídeo -> 400. Si falla
            # el ffmpeg del final (el archivo sí era un vídeo) -> 500.
            if str(error).startswith("ffprobe"):
                raise HTTPException(
                    status_code=400,
                    detail="El archivo no es un vídeo válido o está "
                           "corrupto.",
                )
            raise _error_500(error, f"crear el contenedor MP4 de "
                                    f"{DURACION_S} s")

        # Leer DENTRO del "with": al salir, la carpeta se borra.
        mp4 = salida.read_bytes()
    return Response(content=mp4, media_type="video/mp4")
'''
p.write_text(s)
EOF
sed -i '' 's/# Ejercicio 10 (AI_ATTACKS.md): ningún cuerpo de petición de más de 20 MB./# Ejercicio 10 (AI_ATTACKS.md): ningún cuerpo de petición de más de 20 MB\n# (100 MB en \/video\/, desde el ex5 del S2: ver app\/limites.py)./' app/main.py; sed -n 70,76p app/main.py; grep -n "SinPistaDeVideoError" app/routers/video.py | head -2; flake8 app services
```

<details><summary>resultado</summary>

```text
    Returns:
        dict[str, str]: Siempre ``{"status": "ok"}``. FastAPI convierte
        el diccionario a JSON automáticamente.
    """
    return {"status": "ok"}

79:from services.video_info import SinPistaDeVideoError, get_video_info
324:        except SinPistaDeVideoError:
```

</details>

⏺ The `startswith("ffprobe")` check is fragile. I'll have the service raise its own exception when ffprobe can't read the file.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && grep -n "100 MB en" app/main.py && python - <<'EOF'
from pathlib import Path
p = Path("services/video_container.py")
s = p.read_text()
def rep(a, b):
    global s
    assert a in s, a
    s = s.replace(a, b, 1)
rep('''from services.ffmpeg_runner import run_ffmpeg
''', '''from services.ffmpeg_runner import (FFmpegError, FFmpegTimeoutError,
                                    run_ffmpeg)
''')
rep('''class SinPistaDeAudioError(ValueError):''', '''class VideoIlegibleError(ValueError):
    """ffprobe no ha podido leer el archivo: no es un vídeo o está
    corrupto. El router lo convierte en un 400 (en cambio, si falla el
    ffmpeg del final, el archivo sí era un vídeo: 500)."""


class SinPistaDeAudioError(ValueError):''')
rep('''    datos = probe(input_path)
''', '''    try:
        datos = probe(input_path)
    except FFmpegTimeoutError:
        raise                       # el worker no responde: no es culpa
    except FFmpegError as error:    # del archivo
        raise VideoIlegibleError("ffprobe no puede leer el archivo") \\
            from error
''')
rep('''    Raises:
        FFmpegError: Si ffprobe no puede leer el archivo (no es un vídeo)
            o si ffmpeg falla al crear el MP4.''', '''    Raises:
        VideoIlegibleError: Si ffprobe no puede leer el archivo (no es un
            vídeo o está corrupto).
        FFmpegError: Si ffmpeg falla al crear el MP4.''')
p.write_text(s)

p = Path("app/routers/video.py")
s = p.read_text()
rep('''from services.video_container import (DURACION_S, InicioFueraDelVideoError,
                                      SinPistaDeAudioError,
                                      make_bbb_container)''', '''from services.video_container import (InicioFueraDelVideoError,
                                      SinPistaDeAudioError,
                                      VideoIlegibleError, make_bbb_container)''')
rep('''        except (FFmpegTimeoutError, FileNotFoundError) as error:
            # Culpa nuestra (worker parado o ffmpeg sin instalar) -> 500.
            # FFmpegTimeoutError va ANTES porque es un FFmpegError.
            raise _error_500(error, "crear el contenedor MP4")
        except SinPistaDeVideoError:''', '''        except VideoIlegibleError:
            # ffprobe no puede leer el archivo -> culpa del archivo.
            raise HTTPException(
                status_code=400,
                detail="El archivo no es un vídeo válido o está corrupto.",
            )
        except SinPistaDeVideoError:''')
rep('''        except FFmpegError as error:
            # Si falla ffprobe, el archivo no es un vídeo -> 400. Si falla
            # el ffmpeg del final (el archivo sí era un vídeo) -> 500.
            if str(error).startswith("ffprobe"):
                raise HTTPException(
                    status_code=400,
                    detail="El archivo no es un vídeo válido o está "
                           "corrupto.",
                )
            raise _error_500(error, f"crear el contenedor MP4 de "
                                    f"{DURACION_S} s")
''', '''        except (FFmpegError, FileNotFoundError) as error:
            # Worker parado, ffmpeg sin instalar o ffmpeg falla al crear
            # el MP4 (el archivo sí era un vídeo) -> 500.
            raise _error_500(error, "crear el contenedor MP4")
''')
p.write_text(s)
EOF
flake8 app services
```

<details><summary>resultado</summary>

```text
46:# (100 MB en /video/, desde el ex5 del S2: ver app/limites.py).
```

</details>

⏺ Quick smoke test of the service against full BBB:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && python -c "
from services.video_container import make_bbb_container
import time; t=time.time(); make_bbb_container('media/bbb.mp4','media/bbb_container.mp4',0); print(time.time()-t)" && ffprobe -v error -show_entries stream=index,codec_type,codec_name,channels,bit_rate:stream_tags=title,language:stream_disposition=default -of compact media/bbb_container.mp4; rm -f media/t*.mp4 media/t4.mov media/try.mp4 media/tt.mp4
```

<details><summary>resultado</summary>

```text
0.22000408172607422
stream|index=0|codec_name=h264|codec_type=video|bit_rate=656143|disposition:default=1|tag:language=und
stream|index=1|codec_name=aac|codec_type=audio|channels=1|bit_rate=64059|disposition:default=1|tag:language=eng
stream|index=2|codec_name=mp3|codec_type=audio|channels=2|bit_rate=96000|disposition:default=0|tag:language=eng
stream|index=3|codec_name=ac3|codec_type=audio|channels=2|bit_rate=192000|disposition:default=0|tag:language=eng
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && ls media; grep -rhoE "media/t[A-Za-z0-9_]*\.mp4" PROMPTS.md S2_RESULTS.md agent_logs | sort -u
```

<details><summary>resultado</summary>

```text
agent_raw
bbb.mp4
bbb_20s.mp4
bbb_20s_160x90.mp4
bbb_20s_640x360.mp4
bbb_20s_960x540.mp4
bbb_20s_chroma_420.mp4
bbb_20s_chroma_422.mp4
bbb_20s_chroma_444.mp4
bbb_container.mp4
docker_chroma_420.mp4
docker_chroma_422.mp4
docker_chroma_444.mp4
ex4_info_docker.json
ex4_info_local.json
ex4_resize_check.mp4
exp_def_yuv420p.mp4
exp_def_yuv422p.mp4
exp_def_yuv444p.mp4
exp_eq_yuv444p.mp4
exp_off_yuv420p.mp4
exp_off_yuv422p.mp4
exp_off_yuv444p.mp4
frame_original_10s.png
no_video.txt
orq_bad.txt
orq_ex3_420.mp4
orq_ex3_444.mp4
orq_ex3_444.png
orq_ex4.json
… (8 líneas más)
```

</details>

⏺ My `rm media/t*.mp4` glob was too broad. Checking whether the `tmp_yuv*.mp4` files mentioned in the docs were still around before I ran it:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && grep -rn "tmp_yuv" PROMPTS.md S2_RESULTS.md agent_logs | head -5
```

<details><summary>resultado</summary>

```text
agent_logs/ex3_chroma.md:924:stat: media/tmp_yuv444p.mp4: stat: No such file or directory
agent_logs/ex3_chroma.md:927:stat: media/tmp_yuv422p.mp4: stat: No such file or directory
agent_logs/ex3_chroma.md:930:stat: media/tmp_yuv420p.mp4: stat: No such file or directory
```

</details>

⏺ Those files never existed (the ex3 log shows `No such file`), so nothing was lost. Now the tests:

**🔧 Write**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_video_container.py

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
… (162 líneas más)
```

**🔧 Write**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_api_video_container.py

"""Tests de POST /video/bbb-container (S2, ex5).

- **Con ffmpeg/ffprobe de verdad** (fixture ``ffmpeg_de_verdad``): en
  local, los del Mac; dentro de ``docker compose run api pytest``, el
  worker por el volumen.
- **Con el service parcheado** (``monkeypatch``): errores 400/500.

Los vídeos son sintéticos (``testsrc`` + ``sine``), nunca Big Buck Bunny.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
"""

import pytest

from services.ffmpeg_runner import (FFmpegError, FFmpegTimeoutError,
                                    ffmpeg_work_dir)
from services.video_container import (InicioFueraDelVideoError,
                                      SinPistaDeAudioError,
                                      VideoIlegibleError)
from services.video_info import SinPistaDeVideoError, probe
from tests.helpers import generar_video

URL = "/video/bbb-container"
SERVICE = "app.routers.video.make_bbb_container"


def _subir(client, contenido: bytes, nombre: str = "video.mp4", **campos):
    """POST /video/bbb-container con un archivo (y start, si se pasa)."""
    return client.post(URL, files={"file": (nombre, contenido, "video/mp4")},
                       data={k: str(v) for k, v in campos.items()})


def _pistas(mp4: bytes) -> list[tuple]:
    """(tipo, códec, canales) de cada pista, con ffprobe (vía
    run_ffprobe: vale también con el worker de Docker)."""
    with ffmpeg_work_dir() as carpeta:
        ruta = carpeta / "video.mp4"
        ruta.write_bytes(mp4)
… (114 líneas más)
```

<details><summary>resultado</summary>

```text
File created successfully at: /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_video_container.py (file state is current in your context — no need to Read it back)
```

</details>

<details><summary>resultado</summary>

```text
File created successfully at: /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_api_video_container.py (file state is current in your context — no need to Read it back)
```

</details>

⏺ Now the limit tests in `tests/test_limites.py`:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 80,95p tests/test_limites.py && grep -n "^def \|^async def\|^@" tests/test_limites.py
```

<details><summary>resultado</summary>

```text
    assert r.status_code == 413


# --- A2 / A3: bombas de descompresión -------------------------------------

@pytest.fixture
def bomba() -> bytes:
    """PNG de 300x300 todo negro: pesa muy poco pero tiene 90 000 píxeles
    (con el límite bajado a 64x64 en los tests, es una "bomba")."""
    return imagen_a_bytes(Image.new("L", (300, 300), 0))


@pytest.mark.parametrize("ruta, datos", [
    ("/jpeg/encode", {"q": "50"}),
    ("/battle", {"target_bytes": "1000"}),
    ("/image/resize", {"factor": "2"}),
36:@pytest.fixture
37:def mini_app() -> TestClient:
50:def test_cuerpo_pequeno_pasa(mini_app):
57:def test_content_length_grande_da_413(mini_app):
64:def test_chunked_grande_da_413(mini_app):
76:def test_la_api_real_tiene_el_limite(client):
85:@pytest.fixture
86:def bomba() -> bytes:
92:@pytest.mark.parametrize("ruta, datos", [
98:def test_imagen_con_demasiados_pixeles_da_413(client, bomba, monkeypatch,
109:def test_justo_en_el_limite_pasa(client, monkeypatch):
119:def test_bomba_que_pillow_ni_abre_da_413(client, monkeypatch):
131:def test_comprobar_pixeles_no_decodifica(monkeypatch):
147:def test_comprobar_pixeles_ignora_lo_que_no_es_imagen():
… (4 líneas más)
```

</details>

**🔧 Edit**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_limites.py
--- antes
    assert r.status_code == 413


# --- A2 / A3: bombas de descompresión -------------------------------------
+++ después
    assert r.status_code == 413


# --- S2, ex5: límite propio para /video/ -----------------------------------

@pytest.fixture
def mini_app_video() -> TestClient:
    """App mínima con 100 bytes de límite normal y 1000 para /video/."""
    app = FastAPI()

    @app.post("/eco")
    async def eco(request: Request) -> dict[str, int]:
        return {"bytes": len(await request.body())}

    @app.post("/video/eco")
    async def eco_video(request: Request) -> dict[str, int]:
        return {"bytes": len(await request.body())}

    app.add_middleware(limites.LimiteCuerpo, max_bytes=100,
                       max_bytes_video=1000)
    return TestClient(app)


def test_video_tiene_su_propio_limite(mini_app_video):
    """500 bytes: 413 en /eco, pero pasan en /video/eco."""
… (80 líneas más)
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && python -m pytest tests/test_limites.py tests/test_video_container.py tests/test_api_video_container.py --no-cov -q 2>&1 | tail -25; flake8 app services tests
```

<details><summary>resultado</summary>

```text
The file /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_limites.py has been updated successfully.

You may not have seen this part of the file. Its first lines and the lines around your edit:
1	"""Tests de las defensas del ejercicio 10 (app/limites.py, AI_ATTACKS.md).
2	
3	Cada test reproduce, en pequeño, uno de los ataques que funcionaron y
...
80	    assert r.status_code == 413
81	
82	
[your edit]
184	# --- A2 / A3: bombas de descompresión -------------------------------------
185	
186	@pytest.fixture
```

</details>

<details><summary>resultado</summary>

```text
Exit code 1
.............................................................            [100%]
61 passed in 0.78s
tests/test_api_video_container.py:93:80: E501 line too long (80 > 79 characters)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 93p tests/test_api_video_container.py && python - <<'EOF'
from pathlib import Path
p = Path("tests/test_api_video_container.py")
s = p.read_text()
s = s.replace('''@pytest.mark.parametrize("start", ["-1", "abc", "nan"])
def test_start_invalido_da_422(client, start):''', '''@pytest.mark.parametrize("start", ["-1", "abc", "nan"])
def test_start_invalido_da_422(client, start):''')
p.write_text(s)
p = Path("tests/test_limites.py")
s = p.read_text()
s = s.replace('''- A12: demasiadas peticiones pesadas a la vez -> 503 y /health sigue vivo.
''', '''- A12: demasiadas peticiones pesadas a la vez -> 503 y /health sigue vivo.
- S2, ex5: las rutas ``/video/`` tienen su propio límite (100 MB) y el
  resto sigue con 20 MB.
''')
p.write_text(s)
EOF
grep -n "A12: demasiadas" -A2 tests/test_limites.py | head -4
```

<details><summary>resultado</summary>

```text
# --- Sin ffmpeg ---------------------------------------------------------------
8:- A12: demasiadas peticiones pesadas a la vez -> 503 y /health sigue vivo.
9-- S2, ex5: las rutas ``/video/`` tienen su propio límite (100 MB) y el
10-  resto sigue con 20 MB.
```

</details>

⏺ You've hit your 5-hour limit · resets 6:50pm (Europe/Madrid)

*Fin del turno · 266 s · 28 pasos · success*

---

## ❯ Mensaje del orquestador

~~~~markdown
Te cortó el límite de uso a mitad del ejercicio 5; ya se ha renovado. En el repo están tus cambios sin commitear (app/limites.py, app/main.py, app/routers/video.py, tests/test_limites.py, services/video_container.py, tests/test_api_video_container.py, tests/test_video_container.py). Revisa en qué punto estabas y termina el ejercicio 5 completo según el prompt original: commits pequeños, verificación en local y en Docker con media/bbb.mp4 (guarda media/bbb_container.mp4), S2_RESULTS.md, PROMPTS.md y tu mensaje final con las tres partes.
~~~~

*Sesión `e42c4255-ed3a-4c94-85b6-304c995f429d` · modelo `claude-opus-5-5` · permisos `auto`*

⏺ Picking up where I stopped: there's still a line over 79 characters in `tests/test_api_video_container.py`. Checking the current state:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && git status --short && sed -i '' 's/^# --- Sin ffmpeg -*$/# --- Sin ffmpeg ------------------------------------------------------------/' tests/test_api_video_container.py && source .venv/bin/activate && flake8 app services tests && git diff --stat && head -12 tests/test_limites.py
```

<details><summary>resultado</summary>

```text
 M app/limites.py
 M app/main.py
 M app/routers/video.py
 M tests/test_limites.py
?? .coverage
?? services/video_container.py
?? tests/test_api_video_container.py
?? tests/test_video_container.py
 app/limites.py        |  59 ++++++++++++++++++++++----
 app/main.py           |   3 +-
 app/routers/video.py  | 112 ++++++++++++++++++++++++++++++++++++++++++++++----
 tests/test_limites.py | 103 ++++++++++++++++++++++++++++++++++++++++++++++
 4 files changed, 261 insertions(+), 16 deletions(-)
"""Tests de las defensas del ejercicio 10 (app/limites.py, AI_ATTACKS.md).

Cada test reproduce, en pequeño, uno de los ataques que funcionaron y
comprueba que ahora la API responde lo que tiene que responder:

- A1/A10: cuerpo demasiado grande -> 413 (con y sin Content-Length).
- A2/A3: bombas de descompresión -> 413, sin decodificar la imagen.
- A12: demasiadas peticiones pesadas a la vez -> 503 y /health sigue vivo.
- S2, ex5: las rutas ``/video/`` tienen su propio límite (100 MB) y el
  resto sigue con 20 MB.

Para que vayan rápido, los límites se bajan con monkeypatch (o se usa un
[This command modified 1 file you've previously read: tests/test_api_video_container.py. Call Read before editing.]
```

</details>

⏺ flake8 is clean. Running the full test suite:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && python -m pytest -q 2>&1 | grep -E "video_container|limites|TOTAL|passed|failed|Required"
```

<details><summary>resultado</summary>

```text
app/limites.py                   83      3    96%   154-155, 185
services/video_container.py      35      0   100%
TOTAL                           938      5    99%
Required test coverage of 70% reached. Total coverage: 99.47%
481 passed, 1 skipped in 9.56s
```

</details>

⏺ 481 passed, coverage 99.47%. Now the commits, one per logical change:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && T="

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git add app/limites.py app/main.py && git commit -qm "feat(api): add a 100 MB upload limit for /video/ routes$T" && git add tests/test_limites.py && git commit -qm "test: cover the per-route video upload limit$T" && git add services/video_container.py && git commit -qm "feat(services): add BBB container service (video copy + 3 audio tracks)$T" && git add tests/test_video_container.py && git commit -qm "test: add tests for the BBB container service$T" && git add app/routers/video.py && git commit -qm "feat(api): add POST /video/bbb-container$T" && git add tests/test_api_video_container.py && git commit -qm "test: add tests for POST /video/bbb-container$T" && git log --oneline -6; grep -n "video/info" README.md
```

<details><summary>resultado</summary>

```text
e306806 test: add tests for POST /video/bbb-container
f9f33d1 feat(api): add POST /video/bbb-container
8c104fe test: add tests for the BBB container service
ef8444d feat(services): add BBB container service (video copy + 3 audio tracks)
fdb442c test: cover the per-route video upload limit
bc40bc6 feat(api): add a 100 MB upload limit for /video/ routes
24:| `POST /video/info` | Lee un vídeo con ffprobe y devuelve sus datos principales: contenedor, duración, tamaño, bitrate; codec, profile, level, tamaño, fps, `pix_fmt` y fotogramas del vídeo; codec, frecuencia, canales y bitrate del audio (lo que ffprobe no dé sale `null`) | vídeo (máx. 20 MB) | JSON |
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 15,40p README.md; grep -n "20 MB" README.md
```

<details><summary>resultado</summary>

```text
|---|---|---|---|
| `GET /health` | Comprueba que la API está viva | nada | `{"status": "ok"}` |
| `POST /color/rgb-to-yuv` | Convierte un color RGB a YUV (YCbCr de JPEG) | JSON `r`, `g`, `b` (0..255) | JSON `y`, `u`, `v` |
| `POST /image/resize` | Hace la imagen N veces más pequeña (con ffmpeg) | imagen + `factor` (2..16) | PNG |
| `POST /image/chroma` | Pasa la imagen por 4:4:4, 4:2:2 o 4:2:0 (con ffmpeg) | imagen + `mode` | PNG |
| `POST /jpeg/encode` | Nuestro mini-JPEG del S1 (en gris): tamaño estimado y PSNR | imagen + `q` (1..100, por defecto 50) | JSON |
| `POST /battle` | JPEG vs JPEG 2000 con un tamaño máximo: PSNR y SSIM de cada uno | imagen + `target_bytes` (500..20 000 000) | JSON |
| `POST /video/resize` | Cambia la resolución de un vídeo a `width`x`height` exactos (con ffmpeg; si la proporción cambia, se deforma) | vídeo (máx. 20 MB) + `width` (16..960, par) + `height` (16..540, par) | MP4 (H.264 + AAC) |
| `POST /video/chroma` | Recodifica un vídeo en H.264 con el submuestreo de croma elegido (mismos ajustes en los tres modos; 4:4:4 y 4:2:2 no se ven en muchos navegadores) | vídeo (máx. 20 MB) + `mode` (`4:4:4`, `4:2:2` o `4:2:0`) | MP4 (H.264 `yuv444p`/`yuv422p`/`yuv420p` + AAC) |
| `POST /video/info` | Lee un vídeo con ffprobe y devuelve sus datos principales: contenedor, duración, tamaño, bitrate; codec, profile, level, tamaño, fps, `pix_fmt` y fotogramas del vídeo; codec, frecuencia, canales y bitrate del audio (lo que ffprobe no dé sale `null`) | vídeo (máx. 20 MB) | JSON |

La documentación interactiva (Swagger) está en **http://localhost:8000/docs**: desde ahí se puede probar todo sin escribir ningún comando.

## Arquitectura

```mermaid
flowchart LR
    cliente["Cliente<br/>curl · navegador · /docs"] -->|"HTTP :8000"| main

    subgraph api["Contenedor api · FastAPI · UID 1000"]
        main["app/main.py<br/>GET /health"] --> rcolor["routers/color.py<br/>POST /color/rgb-to-yuv"]
        main --> rimage["routers/image.py<br/>POST /image/resize<br/>POST /image/chroma"]
        main --> rjpeg["routers/jpeg.py<br/>POST /jpeg/encode"]
        main --> rbattle["routers/battle.py<br/>POST /battle"]

        rcolor --> scolor["services/color.py"]
22:| `POST /video/resize` | Cambia la resolución de un vídeo a `width`x`height` exactos (con ffmpeg; si la proporción cambia, se deforma) | vídeo (máx. 20 MB) + `width` (16..960, par) + `height` (16..540, par) | MP4 (H.264 + AAC) |
23:| `POST /video/chroma` | Recodifica un vídeo en H.264 con el submuestreo de croma elegido (mismos ajustes en los tres modos; 4:4:4 y 4:2:2 no se ven en muchos navegadores) | vídeo (máx. 20 MB) + `mode` (`4:4:4`, `4:2:2` o `4:2:0`) | MP4 (H.264 `yuv444p`/`yuv422p`/`yuv420p` + AAC) |
24:| `POST /video/info` | Lee un vídeo con ffprobe y devuelve sus datos principales: contenedor, duración, tamaño, bitrate; codec, profile, level, tamaño, fps, `pix_fmt` y fotogramas del vídeo; codec, frecuencia, canales y bitrate del audio (lo que ffprobe no dé sale `null`) | vídeo (máx. 20 MB) | JSON |
236:| 413 | El archivo pesa más de 20 MB o la imagen tiene más de 4 megapíxeles (2048x2048) |
… (1 líneas más)
```

</details>

⏺ Updating the README (the `/video/*` limit is now 100 MB, plus the new row and env var) and the limits section of `CLAUDE.md`:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python - <<'EOF'
from pathlib import Path
p = Path("README.md")
s = p.read_text()
s = s.replace("| vídeo (máx. 20 MB)", "| vídeo (máx. 100 MB)")
fila = "| `POST /video/info` |"
i = s.index(fila); j = s.index("\n", i)
s = s[:j+1] + "| `POST /video/bbb-container` | Recorta el vídeo a 20 s y lo empaqueta en un MP4 con 4 pistas: el vídeo original sin recodificar + audio AAC mono + MP3 estéreo 96 kb/s + AC3 192 kb/s (un solo comando de ffmpeg; el vídeo tiene que tener audio) | vídeo (máx. 100 MB) + `start` (segundos, >= 0, por defecto 0) | MP4 (4 pistas) |\n" + s[j+1:]
a = "| 413 | El archivo pesa más de 20 MB o la imagen tiene más de 4 megapíxeles (2048x2048) |"
assert a in s
s = s.replace(a, "| 413 | El archivo pesa más de 20 MB (100 MB en `/video/*`) o la imagen tiene más de 4 megapíxeles (2048x2048) |")
a = "| `MAX_UPLOAD_BYTES` | `20971520` (20 MB) | Tamaño máximo de una petición (si no, 413) |"
assert a in s
s = s.replace(a, a + "\n| `MAX_VIDEO_UPLOAD_BYTES` | `104857600` (100 MB) | Tamaño máximo de una petición a `/video/*` (si no, 413). S2 ex5: para que quepa Big Buck Bunny completo (62 MB) |")
p.write_text(s)

p = Path("CLAUDE.md")
s = p.read_text()
a = "- Los límites están pensados para imágenes: cuerpo máximo de 20 MB (`MAX_UPLOAD_BYTES`), 30 s de espera al worker (`FFMPEG_TIMEOUT`), un trabajo a la vez en el worker, y 512 MB y 1 CPU para el contenedor de FFmpeg."
assert a in s
s = s.replace(a, "- Los límites están pensados para imágenes: 30 s de espera al worker (`FFMPEG_TIMEOUT`), un trabajo a la vez en el worker, y 512 MB y 1 CPU para el contenedor de FFmpeg.\n- **Tamaño de subida (resuelto en el ex5 del S2):** 20 MB para todo (`MAX_UPLOAD_BYTES`) salvo las rutas `/video/`, que tienen 100 MB (`MAX_VIDEO_UPLOAD_BYTES`), ambos en `app/limites.py`. Por qué: el ex5 recorta Big Buck Bunny completo (62 MB); las imágenes no necesitan más y subir el límite general solo abriría la puerta a abusos. El middleware elige el límite por la ruta (`scope[\"path\"]`), que se sabe antes de leer el cuerpo, así que sigue cortando con 413 sin leer de más. Coste: la API guarda el vídeo 2-3 veces en memoria por petición (~1,2 GB con 4 a la vez, dentro de los 2,5 GB del contenedor).")
p.write_text(s)
EOF
git diff --stat; T="

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; git add README.md && git commit -qm "docs: document /video/bbb-container and the video upload limit in README$T" && git add CLAUDE.md && git commit -qm "docs: document the video upload limit in CLAUDE.md$T" && git log --oneline -2
```

<details><summary>resultado</summary>

```text
 CLAUDE.md |  3 ++-
 README.md | 10 ++++++----
 2 files changed, 8 insertions(+), 5 deletions(-)
7a20756 docs: document the video upload limit in CLAUDE.md
13f8826 docs: document /video/bbb-container and the video upload limit in README
```

</details>

⏺ Now local verification with uvicorn and `media/bbb.mp4`:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && (uvicorn app.main:app --port 8000 > /tmp/uvicorn_ex5.log 2>&1 & echo $! > /tmp/uvicorn_ex5.pid) && sleep 3 && rm -f media/bbb_container.mp4 && 
echo '$ curl -s -o media/bbb_container.mp4 -F "file=@media/bbb.mp4" http://localhost:8000/video/bbb-container'; curl -s -o media/bbb_container.mp4 -w "HTTP %{http_code}, %{size_download} bytes, %{time_total} s\n" -F "file=@media/bbb.mp4" http://localhost:8000/video/bbb-container
echo '$ ... -F start=60'; curl -s -o media/bbb_container_60s.mp4 -w "HTTP %{http_code}, %{size_download} bytes, %{time_total} s\n" -F "file=@media/bbb.mp4" -F start=60 http://localhost:8000/video/bbb-container
ffmpeg -v error -y -f lavfi -i testsrc=size=64x48:rate=10:duration=1 -c:v libx264 media/sin_audio.mp4
for c in "file=@media/sin_audio.mp4" "file=@media/no_video.txt" "file=@media/vacio.mp4"; do echo "\$ curl -F $c"; curl -s -w "\nHTTP %{http_code}\n" -F "$c" http://localhost:8000/video/bbb-container; done
echo '$ curl -F file=@media/bbb.mp4 -F start=9999'; curl -s -w "\nHTTP %{http_code}\n" -F "file=@media/bbb.mp4" -F start=9999 http://localhost:8000/video/bbb-container
echo '$ curl -F file=@media/bbb.mp4 -F start=-1'; curl -s -w "\nHTTP %{http_code}\n" -F "file=@media/bbb.mp4" -F start=-1 http://localhost:8000/video/bbb-container | tail -c 120
echo '$ curl -F file=@media/bbb.mp4 /image/resize (sigue en 20 MB)'; curl -s -w "\nHTTP %{http_code}\n" -F "file=@media/bbb.mp4" -F factor=2 http://localhost:8000/image/resize
kill $(cat /tmp/uvicorn_ex5.pid)
```

<details><summary>resultado</summary>

```text
$ curl -s -o media/bbb_container.mp4 -F "file=@media/bbb.mp4" http://localhost:8000/video/bbb-container
HTTP 200, 2541520 bytes, 0.272313 s
$ ... -F start=60
HTTP 200, 2707053 bytes, 0.269074 s
$ curl -F file=@media/sin_audio.mp4
{"detail":"El vídeo no tiene audio: no hay nada que exportar a AAC, MP3 y AC3."}
HTTP 400
$ curl -F file=@media/no_video.txt
{"detail":"El archivo no es un vídeo válido o está corrupto."}
HTTP 400
$ curl -F file=@media/vacio.mp4
{"detail":"El archivo está vacío."}
HTTP 400
$ curl -F file=@media/bbb.mp4 -F start=9999
{"detail":"start está fuera del vídeo: start=9999.0 s está fuera del vídeo (dura 596.458 s)."}
HTTP 400
$ curl -F file=@media/bbb.mp4 -F start=-1
al","loc":["body","start"],"msg":"Input should be greater than or equal to 0","input":"-1","ctx":{"ge":0.0}}]}
HTTP 422
$ curl -F file=@media/bbb.mp4 /image/resize (sigue en 20 MB)
{"detail": "El archivo es demasiado grande (máximo 20 MB)."}
HTTP 413
```

</details>

⏺ All good, but the 400 for `start` repeats itself ("start está fuera del vídeo: start=… está fuera del vídeo"). Fixing the message:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python - <<'EOF'
from pathlib import Path
p = Path("app/routers/video.py")
s = p.read_text()
a = '''                detail=f"start está fuera del vídeo: {error}.",'''
assert a in s
s = s.replace(a, '''                detail=f"El recorte no puede empezar ahí: {error}.",''')
p.write_text(s)
EOF
source .venv/bin/activate && python -m pytest tests/test_api_video_container.py --no-cov -q | tail -1 && flake8 app && git add app/routers/video.py && git commit -qm "fix: avoid repeating the start error message in /video/bbb-container

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && echo ok
```

<details><summary>resultado</summary>

```text
19 passed in 0.37s
ok
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && (uvicorn app.main:app --port 8000 > /tmp/uvicorn_ex5.log 2>&1 & echo $! > /tmp/uvicorn_ex5.pid) && sleep 3 && dd if=/dev/zero of=media/grande_101mb.bin bs=1048576 count=101 2>/dev/null &&
echo '$ curl -F file=@media/bbb.mp4 -F start=9999'; curl -s -w "\nHTTP %{http_code}\n" -F "file=@media/bbb.mp4" -F start=9999 http://localhost:8000/video/bbb-container
echo '$ curl -F file=@media/grande_101mb.bin'; curl -s -w "\nHTTP %{http_code}\n" -F "file=@media/grande_101mb.bin" http://localhost:8000/video/bbb-container
kill $(cat /tmp/uvicorn_ex5.pid); sleep 1; lsof -i :8000 | head -2; rm media/grande_101mb.bin
echo '$ ffprobe -hide_banner media/bbb_container.mp4'; ffprobe -hide_banner media/bbb_container.mp4
echo '$ ffprobe -v error -show_entries stream=index,codec_type,codec_name,channels,bit_rate -of json media/bbb_container.mp4'; ffprobe -v error -show_entries stream=index,codec_type,codec_name,channels,bit_rate -of json media/bbb_container.mp4
ffprobe -v error -show_entries format=duration:stream=index,duration -of compact media/bbb_container_60s.mp4
```

<details><summary>resultado</summary>

```text
$ curl -F file=@media/bbb.mp4 -F start=9999
{"detail":"El recorte no puede empezar ahí: start=9999.0 s está fuera del vídeo (dura 596.458 s)."}
HTTP 400
$ curl -F file=@media/grande_101mb.bin
{"detail": "El archivo es demasiado grande (máximo 100 MB)."}
HTTP 413
$ ffprobe -hide_banner media/bbb_container.mp4
[mov,mp4,m4a,3gp,3g2,mj2 @ 0x7b6b01c000] UDTA parsing failed retrying raw
    Last message repeated 2 times
Input #0, mov,mp4,m4a,3gp,3g2,mj2, from 'media/bbb_container.mp4':
  Metadata:
    major_brand     : isom
    minor_version   : 512
    compatible_brands: isomdby1iso2avc1mp41
    title           : Big Buck Bunny
    artist          : Blender Foundation
    composer        : Blender Foundation
    date            : 2008
    encoder         : Lavf63.16.100
  Duration: 00:00:20.04, start: 0.000000, bitrate: 1014 kb/s
  Stream #0:0[0x1](und): Video: h264 (Constrained Baseline) (avc1 / 0x31637661), yuv420p(progressive), 320x180 [SAR 1:1 DAR 16:9], 656 kb/s, 24 fps, 24 tbr, 12288 tbn (default)
    Metadata:
      handler_name    : VideoHandler
  Stream #0:1[0x2](eng): Audio: aac (LC) (mp4a / 0x6134706D), 48000 Hz, mono, fltp, 64 kb/s (default)
    Metadata:
      handler_name    : SoundHandler
      name            : AAC mono
  Stream #0:2[0x3](eng): Audio: mp3 (mp3float) (mp4a / 0x6134706D), 48000 Hz, stereo, fltp, 96 kb/s
    Metadata:
      handler_name    : SoundHandler
… (49 líneas más)
```

</details>

⏺ Local works: 200 in 0.27 s, 4 tracks, 400s, 422 and 413 (101 MB). Now checking that each audio track actually has sound, and looking at the frames:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && for n in 0 1 2; do printf "a:$n "; ffmpeg -hide_banner -i media/bbb_container.mp4 -map 0:a:$n -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume" | tr '\n' ' '; echo; done; printf "orig "; ffmpeg -hide_banner -t 20 -i media/bbb.mp4 -map 0:a:0 -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume" | tr '\n' ' '; echo
mkdir -p screenshots/s2 && ffmpeg -v error -y -i media/bbb_container.mp4 -i media/bbb_container_60s.mp4 -filter_complex "[0:v]select='eq(n\,0)+eq(n\,240)+eq(n\,479)',tile=3x1[a];[1:v]select='eq(n\,0)+eq(n\,240)+eq(n\,479)',tile=3x1[b];[a][b]vstack" -frames:v 1 screenshots/s2/ex5_container.png && ls -la screenshots/s2/ex5_container.png
```

<details><summary>resultado</summary>

```text
a:0 [Parsed_volumedetect_0 @ 0x74ab070fc0] mean_volume: -24.7 dB [Parsed_volumedetect_0 @ 0x74ab070fc0] max_volume: -7.7 dB 
a:1 [Parsed_volumedetect_0 @ 0x7bab044fc0] mean_volume: -26.9 dB [Parsed_volumedetect_0 @ 0x7bab044fc0] max_volume: -6.9 dB 
a:2 [Parsed_volumedetect_0 @ 0x7ba3044fc0] mean_volume: -26.4 dB [Parsed_volumedetect_0 @ 0x7ba3044fc0] max_volume: -6.5 dB 
orig [Parsed_volumedetect_0 @ 0x7c4cc1ccc0] mean_volume: -26.4 dB [Parsed_volumedetect_0 @ 0x7c4cc1ccc0] max_volume: -6.4 dB 
-rw-r--r--@ 1 juliocaballerocarrion  staff  347572 Dec 21 18:53 screenshots/s2/ex5_container.png
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/screenshots/s2/ex5_container.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && ffmpeg -v error -i media/bbb.mp4 -frames:v 1 -vf signalstats,metadata=print:key=lavfi.signalstats.YAVG -f null - 2>&1 | grep YAVG; docker compose up --build -d 2>&1 | tail -3; sleep 5; docker compose ps --format '{{.Name}} {{.Status}}'
```

<details><summary>resultado</summary>

```text
 Container practice1-ffmpeg-1 Started 
 Container practice1-api-1 Starting 
 Container practice1-api-1 Started 
practice1-api-1 Up 5 seconds (health: starting)
practice1-ffmpeg-1 Up 5 seconds
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && ffmpeg -v info -i media/bbb.mp4 -frames:v 1 -vf signalstats,metadata=print:key=lavfi.signalstats.YAVG -f null - 2>&1 | grep -i yavg | head -2
echo '$ curl -s -o media/bbb_container_docker.mp4 -F "file=@media/bbb.mp4" http://localhost:8000/video/bbb-container'; curl -s -o media/bbb_container_docker.mp4 -w "HTTP %{http_code}, %{size_download} bytes, %{time_total} s\n" -F "file=@media/bbb.mp4" http://localhost:8000/video/bbb-container
echo '$ ... -F start=60'; curl -s -o media/bbb_container_docker_60s.mp4 -w "HTTP %{http_code}, %{size_download} bytes, %{time_total} s\n" -F "file=@media/bbb.mp4" -F start=60 http://localhost:8000/video/bbb-container
for c in "file=@media/sin_audio.mp4" "file=@media/no_video.txt" "file=@media/vacio.mp4"; do echo "\$ curl -F $c"; curl -s -w "\nHTTP %{http_code}\n" -F "$c" http://localhost:8000/video/bbb-container; done
echo '$ start=9999'; curl -s -w "\nHTTP %{http_code}\n" -F "file=@media/bbb.mp4" -F start=9999 http://localhost:8000/video/bbb-container
ffprobe -v error -show_entries stream=index,codec_type,codec_name,channels,bit_rate:stream_tags=name,language:stream_disposition=default -of compact media/bbb_container_docker.mp4
docker compose logs ffmpeg | tail -12
```

<details><summary>resultado</summary>

```text
[Parsed_metadata_1 @ 0x7819052580] lavfi.signalstats.YAVG=16
[Parsed_metadata_1 @ 0x7819052580] lavfi.signalstats.YAVG=16
$ curl -s -o media/bbb_container_docker.mp4 -F "file=@media/bbb.mp4" http://localhost:8000/video/bbb-container
HTTP 200, 2541008 bytes, 1.824023 s
$ ... -F start=60
HTTP 200, 2706789 bytes, 1.482889 s
$ curl -F file=@media/sin_audio.mp4
{"detail":"El vídeo no tiene audio: no hay nada que exportar a AAC, MP3 y AC3."}
HTTP 400
$ curl -F file=@media/no_video.txt
{"detail":"El archivo no es un vídeo válido o está corrupto."}
HTTP 400
$ curl -F file=@media/vacio.mp4
{"detail":"El archivo está vacío."}
HTTP 400
$ start=9999
{"detail":"El recorte no puede empezar ahí: start=9999.0 s está fuera del vídeo (dura 596.458 s)."}
HTTP 400
stream|index=0|codec_name=h264|codec_type=video|bit_rate=656143|disposition:default=1|tag:language=und
stream|index=1|codec_name=aac|codec_type=audio|channels=1|bit_rate=64160|disposition:default=1|tag:language=eng|tag:name=AAC mono
stream|index=2|codec_name=mp3|codec_type=audio|channels=2|bit_rate=96004|disposition:default=0|tag:language=eng|tag:name=MP3 estéreo 96 kb/s
stream|index=3|codec_name=ac3|codec_type=audio|channels=2|bit_rate=192000|disposition:default=0|tag:language=eng|tag:name=AC3 estéreo 192 kb/s
ffmpeg-1  | 2026-12-21T17:53:21Z [worker] c300e977afc442b8bb6205992075d2bc empieza ffmpeg (54 argumentos)
ffmpeg-1  | 2026-12-21T17:53:21Z [worker] c300e977afc442b8bb6205992075d2bc termina código=0
ffmpeg-1  | 2026-12-21T17:53:22Z [worker] 06792ebb913e4e39bcf06deefe0ae7c5 empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T17:53:22Z [worker] 06792ebb913e4e39bcf06deefe0ae7c5 termina código=0
ffmpeg-1  | 2026-12-21T17:53:22Z [worker] e0a86e9a526d49afbbb233fc398804a2 empieza ffmpeg (54 argumentos)
ffmpeg-1  | 2026-12-21T17:53:23Z [worker] e0a86e9a526d49afbbb233fc398804a2 termina código=0
ffmpeg-1  | 2026-12-21T17:53:23Z [worker] 3b86942922ce41a391caff70bb19fa99 empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T17:53:23Z [worker] 3b86942922ce41a391caff70bb19fa99 termina código=0
… (4 líneas más)
```

</details>

⏺ The worker handles it (`ffprobe` + `ffmpeg (54 argumentos)`), 1.8 s with full BBB, and UTF-8 titles survive the volume. Running the tests inside Docker and shutting down:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && docker compose exec api ls -A /data/jobs; echo "(jobs)"; docker compose run --rm api pytest -q 2>&1 | tail -3; docker compose down 2>&1 | tail -1
```

<details><summary>resultado</summary>

```text
(jobs)
TOTAL                           938      5    99%
Required test coverage of 70% reached. Total coverage: 99.47%
441 passed, 41 skipped in 45.24s
 Network practice1_default Removed
```

</details>

⏺ Docker verified: 441 passed, 41 skipped (the skips are tests that call ffmpeg directly and the API image has none), and the job queue is empty. Now `S2_RESULTS.md`:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 146,160p S2_RESULTS.md; tail -15 S2_RESULTS.md
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && tail -c 1 S2_RESULTS.md | xxd | head -1; ls -la media/bbb_container.mp4; ffprobe -v error -show_entries stream=index,bit_rate -of csv media/bbb.mp4
```

<details><summary>resultado</summary>

```text
## Ejercicio 4 – Información de un vídeo

Endpoint: `POST /video/info` (`file`). Ejecuta ffprobe (en Docker, a
través del worker con un trabajo `.probe`) y devuelve un JSON:

```text
ffprobe -v error -print_format json -show_format -show_streams entrada
```

### Respuesta real con `media/bbb_20s.mp4`

```text
$ curl -s -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/info | python3 -m json.tool
```


El mismo vídeo recodificado en 4:4:4 cambia de perfil (libx264 lo elige
según el `pix_fmt`) y de nivel: 1.2 (libx264 elige el nivel más bajo en el
que cabe; el bitrate es mucho menor, 169 kb/s).

### Errores

| Entrada | Respuesta |
|---|---|
| archivo vacío | 400 `El archivo está vacío.` |
| texto (`no_video.txt`) | 400 `El archivo no es un vídeo válido o está corrupto.` (ffprobe sale con código 1) |
| WAV solo con audio | 400 `El archivo no tiene ninguna pista de vídeo.` |
| `bbb.mp4` (62 MB) | 413 `El archivo es demasiado grande (máximo 20 MB).` |
| sin `file` | 422 |
| worker parado / sin ffprobe | 500 |
```

</details>

<details><summary>resultado</summary>

```text
00000000: 0a                                       .
-rw-r--r--@ 1 juliocaballerocarrion  staff  2541520 Dec 21 18:52 media/bbb_container.mp4
stream,0,702655
stream,1,159997
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> S2_RESULTS.md <<'EOF'

## Ejercicio 5 – El contenedor de BBB (1 vídeo + 3 audios)

Endpoint: `POST /video/bbb-container` (`file` y, opcional, `start` en
segundos, por defecto 0). Recorta el vídeo a **20 s** y devuelve un MP4 con
**4 pistas** (`services/video_container.py`). Entrada: Big Buck Bunny
**completo** (`media/bbb.mp4`, 62 MB). Para que quepa, las rutas
`/video/` tienen ahora su propio límite de subida, **100 MB**
(`MAX_VIDEO_UPLOAD_BYTES`); el resto de la API sigue con 20 MB (ver
`app/limites.py`). Por eso la fila de `bbb.mp4 → 413` del ex4 ya no vale.

| Pista | Qué | Cómo |
|---|---|---|
| 0 | vídeo H.264 original, **sin recodificar** | `-c:v copy` |
| 1 | audio AAC **mono**, 64 kb/s (por defecto) | `-c:a:0 aac -ac:a:0 1 -b:a:0 64k` |
| 2 | audio MP3 **estéreo**, 96 kb/s (el original es AAC estéreo a 160 kb/s) | `-c:a:1 libmp3lame -ac:a:1 2 -b:a:1 96k` |
| 3 | audio AC-3 (Dolby Digital) estéreo, 192 kb/s | `-c:a:2 ac3 -ac:a:2 2 -b:a:2 192k` |

El ffmpeg de Alpine (contenedor `ffmpeg`) tiene los tres encoders; no ha
hecho falta cambiar nada:

```text
$ docker compose run --rm --entrypoint ffmpeg ffmpeg -hide_banner -encoders | grep -E " (aac|libmp3lame|ac3|ac3_fixed) "
 A....D aac                  AAC (Advanced Audio Coding)
 A....D ac3                  ATSC A/52A (AC-3)
 A....D ac3_fixed            ATSC A/52A (AC-3) (codec ac3)
 A....D libmp3lame           libmp3lame MP3 (MPEG audio layer 3) (codec mp3)
```

### El comando final (uno solo)

Lo que ejecuta el worker con `start=0` (`entrada` y `salida.mp4` están en
la carpeta de la petición, en el volumen):

```text
ffmpeg -y -ss 0.000 -i entrada -t 20 \
  -map 0:v:0 -map 0:a:0 -map 0:a:0 -map 0:a:0 \
  -c:v copy \
  -c:a:0 aac        -ac:a:0 1 -b:a:0 64k \
    -metadata:s:a:0 "title=AAC mono"             -metadata:s:a:0 language=eng -disposition:a:0 default \
  -c:a:1 libmp3lame -ac:a:1 2 -b:a:1 96k \
    -metadata:s:a:1 "title=MP3 estéreo 96 kb/s"  -metadata:s:a:1 language=eng -disposition:a:1 0 \
  -c:a:2 ac3        -ac:a:2 2 -b:a:2 192k \
    -metadata:s:a:2 "title=AC3 estéreo 192 kb/s" -metadata:s:a:2 language=eng -disposition:a:2 0 \
  salida.mp4
```

- `-ss` **antes** de `-i`: salta (rápido) al fotograma clave anterior a
  `start`. `-t 20` **después** de `-i`: duración de la salida.
- Cada `-map` crea una pista de salida: `0:a:0` tres veces = tres pistas
  de audio a partir del mismo audio original.
- `a:N` en `-c:a:N`, `-b:a:N`, `-ac:a:N`, `-metadata:s:a:N` y
  `-disposition:a:N` es la N-ésima pista de audio **de salida**.
- `-disposition`: solo el AAC queda como pista "por defecto" (sin esto
  ffmpeg marcaba las tres).

### Resultado

```text
$ curl -s -o media/bbb_container.mp4 -F "file=@media/bbb.mp4" http://localhost:8000/video/bbb-container
HTTP 200, 2541520 bytes, 0.27 s (local) / 1.82 s (Docker, worker con 1 CPU)
```

`ffprobe -hide_banner media/bbb_container.mp4`:

```text
[mov,mp4,m4a,3gp,3g2,mj2 @ 0x7b6b01c000] UDTA parsing failed retrying raw
    Last message repeated 2 times
Input #0, mov,mp4,m4a,3gp,3g2,mj2, from 'media/bbb_container.mp4':
  Metadata:
    major_brand     : isom
    minor_version   : 512
    compatible_brands: isomdby1iso2avc1mp41
    title           : Big Buck Bunny
    artist          : Blender Foundation
    composer        : Blender Foundation
    date            : 2008
    encoder         : Lavf63.16.100
  Duration: 00:00:20.04, start: 0.000000, bitrate: 1014 kb/s
  Stream #0:0[0x1](und): Video: h264 (Constrained Baseline) (avc1 / 0x31637661), yuv420p(progressive), 320x180 [SAR 1:1 DAR 16:9], 656 kb/s, 24 fps, 24 tbr, 12288 tbn (default)
    Metadata:
      handler_name    : VideoHandler
  Stream #0:1[0x2](eng): Audio: aac (LC) (mp4a / 0x6134706D), 48000 Hz, mono, fltp, 64 kb/s (default)
    Metadata:
      handler_name    : SoundHandler
      name            : AAC mono
  Stream #0:2[0x3](eng): Audio: mp3 (mp3float) (mp4a / 0x6134706D), 48000 Hz, stereo, fltp, 96 kb/s
    Metadata:
      handler_name    : SoundHandler
      name            : MP3 estéreo 96 kb/s
  Stream #0:3[0x4](eng): Audio: ac3 (ac-3 / 0x332D6361), 48000 Hz, stereo, fltp, 192 kb/s, start 0.016000
    Metadata:
      handler_name    : SoundHandler
      name            : AC3 estéreo 192 kb/s
    Side data:
      Audio Service Type: main
```

`ffprobe -v error -show_entries stream=index,codec_type,codec_name,channels,bit_rate -of json media/bbb_container.mp4`:

```json
{
    "streams": [
        {"index": 0, "codec_name": "h264", "codec_type": "video", "bit_rate": "656143"},
        {"index": 1, "codec_name": "aac", "codec_type": "audio", "channels": 1, "bit_rate": "64059"},
        {"index": 2, "codec_name": "mp3", "codec_type": "audio", "channels": 2, "bit_rate": "96000"},
        {"index": 3, "codec_name": "ac3", "codec_type": "audio", "channels": 2, "bit_rate": "192000",
         "side_data_list": [{}]}
    ]
}
```

(JSON compactado a una línea por pista; los valores son los reales.)

Cómo leerlo:

- **4 pistas**: 1 de vídeo (`h264`) + 3 de audio (`aac` mono, `mp3`
  estéreo, `ac3` estéreo), todas de 20 s.
- **El vídeo no se ha recodificado**: mismo perfil (Constrained
  Baseline), mismo `bit_rate` (656143 b/s, el mismo número exacto que el
  `bbb_20s.mp4` del ex4) y la petición tarda 0,27 s. Recodificar 20 s de
  H.264 llevaría bastante más.
- **Títulos**: en MP4, ffmpeg guarda `title` en la caja `name` de cada
  pista, y ffprobe lo enseña como `name`. El aviso `UDTA parsing failed
  retrying raw` lo da **ffprobe al leer** cuando el título tiene 5 o más
  letras (primero intenta leerlo como texto 3GPP, falla y lo lee en
  bruto): el título sale bien, no es un fallo del archivo.
- `start 0.016000` del AC-3: el encoder AC-3 añade un pequeño retardo
  inicial (*priming*); el contenedor lo apunta para que siga sincronizado.
- Las 3 pistas suenan igual que el original (`volumedetect` en los 20 s:
  original −26,4 dB de media; MP3 −26,9 dB y AC-3 −26,4 dB; el AAC mono,
  −24,7 dB porque la mezcla de L y R suma lo que es común a los dos
  canales).

Con `start=60` sale otro MP4 de 20,000 s exactos (4 pistas de 20 s). BBB
tiene un fotograma clave cada 0,5 s, así que un `start` entero corta
justo donde se pide aunque el vídeo se copie.

### Prueba visual

![Fotogramas 0, 240 y 479 con start=0 (arriba) y start=60 (abajo)](screenshots/s2/ex5_container.png)

`screenshots/s2/ex5_container.png`: arriba, `start=0` (el primer
fotograma es negro porque BBB empieza en negro: la luma media del
fotograma 0 del original es 16, el negro del rango limitado); abajo,
`start=60`, con el conejo ya en pantalla.

### Por qué un MP4 puede llevar varias pistas de audio

**Contenedor ≠ códec.** El **códec** (H.264, AAC, MP3, AC-3) dice cómo se
comprime una señal; el **contenedor** (MP4, MKV, MOV…) solo dice cómo se
guardan juntas varias señales ya comprimidas. Un MP4 (ISO Base Media File
Format, ISO/IEC 14496-12, derivado de QuickTime) es un árbol de cajas: en
`moov` hay una caja `trak` por pista, cada una con su tipo (`vide`,
`soun`), su descripción del códec (`avc1`, `mp4a`, `ac-3`), su idioma,
sus tiempos y la tabla de dónde están sus muestras dentro de `mdat`. El
formato no limita el número de `trak`: se pueden tener varias pistas de
audio (idiomas, comentarios del director, versiones en estéreo y 5.1…).
El reproductor elige una (la marcada `default`) y deja cambiar a las
demás. Lo único que pone el contenedor es la **lista de códecs que
admite**: MP3 va dentro de MP4 con la etiqueta `mp4a` (objectTypeIndication
de MPEG-1 Audio) y AC-3 con `ac-3` (ETSI TS 102 366, Anexo F). Por eso
`-c:v copy` funciona: el vídeo comprimido no cambia, solo se mete en un
contenedor nuevo junto a tres audios recién codificados.

### Errores

| Entrada | Respuesta |
|---|---|
| archivo vacío | 400 `El archivo está vacío.` |
| texto (`no_video.txt`) | 400 `El archivo no es un vídeo válido o está corrupto.` |
| vídeo sin audio | 400 `El vídeo no tiene audio: no hay nada que exportar a AAC, MP3 y AC3.` |
| `start=9999` | 400 `El recorte no puede empezar ahí: start=9999.0 s está fuera del vídeo (dura 596.458 s).` |
| `start=-1` | 422 |
| 101 MB | 413 `El archivo es demasiado grande (máximo 100 MB).` |
| `bbb.mp4` a `/image/resize` | 413 `... (máximo 20 MB).` (las imágenes siguen en 20 MB) |
| worker parado / sin ffmpeg / ffmpeg falla | 500 |
EOF
git add S2_RESULTS.md screenshots/s2/ex5_container.png && git commit -qm "docs: add ex5 BBB container results and frame capture

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && echo ok
```

<details><summary>resultado</summary>

```text
ok
```

</details>

⏺ Now `PROMPTS.md`. First, the final summary of pytest and flake8 for the record:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && python -m pytest -v 2>&1 | grep -E "limites.py|video_container.py|^TOTAL|Required|passed" ; python -m pytest -q tests/test_video_container.py tests/test_api_video_container.py tests/test_limites.py --no-cov | tail -1; flake8 app services tests && echo "flake8 ok"; git status --short
```

<details><summary>resultado</summary>

```text
tests/test_api_video_container.py::test_devuelve_mp4_con_cuatro_pistas PASSED [ 19%]
tests/test_api_video_container.py::test_con_start PASSED                 [ 19%]
tests/test_api_video_container.py::test_sin_audio_da_400 PASSED          [ 19%]
tests/test_api_video_container.py::test_no_es_un_video_da_400 PASSED     [ 19%]
tests/test_api_video_container.py::test_start_fuera_da_400 PASSED        [ 20%]
tests/test_api_video_container.py::test_vacio_da_400 PASSED              [ 20%]
tests/test_api_video_container.py::test_start_invalido_da_422[-1] PASSED [ 20%]
tests/test_api_video_container.py::test_start_invalido_da_422[abc] PASSED [ 20%]
tests/test_api_video_container.py::test_start_invalido_da_422[nan] PASSED [ 20%]
tests/test_api_video_container.py::test_sin_archivo_da_422 PASSED        [ 21%]
tests/test_api_video_container.py::test_errores[error0-400-no es un v\xeddeo] PASSED [ 21%]
tests/test_api_video_container.py::test_errores[error1-400-ninguna pista de v\xeddeo] PASSED [ 21%]
tests/test_api_video_container.py::test_errores[error2-400-no tiene audio] PASSED [ 21%]
tests/test_api_video_container.py::test_errores[error3-400-start=9 s] PASSED [ 21%]
tests/test_api_video_container.py::test_errores[error4-500-ffmpeg fall\xf3 al crear] PASSED [ 22%]
tests/test_api_video_container.py::test_errores[error5-500-no responde] PASSED [ 22%]
tests/test_api_video_container.py::test_errores[error6-500-no est\xe1 instalado] PASSED [ 22%]
tests/test_api_video_container.py::test_nombres_fijos_y_start_por_defecto PASSED [ 22%]
tests/test_api_video_container.py::test_aparece_en_openapi PASSED        [ 23%]
tests/test_limites.py::test_cuerpo_pequeno_pasa PASSED                   [ 65%]
tests/test_limites.py::test_content_length_grande_da_413 PASSED          [ 65%]
tests/test_limites.py::test_chunked_grande_da_413 PASSED                 [ 65%]
tests/test_limites.py::test_la_api_real_tiene_el_limite PASSED           [ 66%]
tests/test_limites.py::test_video_tiene_su_propio_limite PASSED          [ 66%]
tests/test_limites.py::test_video_por_encima_de_su_limite_da_413 PASSED  [ 66%]
tests/test_limites.py::test_limite_para_cada_ruta[/video/bbb-container-1000] PASSED [ 66%]
tests/test_limites.py::test_limite_para_cada_ruta[/video/info-1000] PASSED [ 67%]
tests/test_limites.py::test_limite_para_cada_ruta[/image/resize-100] PASSED [ 67%]
tests/test_limites.py::test_limite_para_cada_ruta[/videos-100] PASSED    [ 67%]
tests/test_limites.py::test_limite_para_cada_ruta[/-100] PASSED          [ 67%]
… (39 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> PROMPTS.md <<'EOF'

## Ejercicio 5 – El contenedor de BBB (1 vídeo + 3 audios)

### Prompt

<!-- PROMPT_EX5 -->

### Log del agente

[agent_logs/ex5_container.md](agent_logs/ex5_container.md)

### Qué hizo la IA

- **Límite de subida para vídeos** (`app/limites.py`): `MAX_VIDEO_BYTES`
  (100 MB por defecto, variable `MAX_VIDEO_UPLOAD_BYTES`) para las rutas
  que empiezan por `/video/`; el resto sigue con 20 MB. `LimiteCuerpo`
  elige el límite con `limite_para(scope["path"])` antes de leer el
  cuerpo, y el 413 dice el límite que toca ("máximo 100 MB"). Explicado
  en el docstring, en `CLAUDE.md` y en el README.
- **`services/video_container.py`**: `build_container_args` (función pura
  con el comando) y `make_bbb_container` (ffprobe con `probe` del ex4 para
  ver que hay vídeo y audio y que `start` cae dentro del vídeo, y luego
  UN solo ffmpeg). Excepciones propias: `VideoIlegibleError`,
  `SinPistaDeAudioError`, `InicioFueraDelVideoError`.
- **`POST /video/bbb-container`** en `app/routers/video.py`: `file` +
  `start` (float, >= 0, por defecto 0). Devuelve el MP4 de 4 pistas.
- **Tests**: `tests/test_video_container.py` (17), 
  `tests/test_api_video_container.py` (19) y 10 nuevos en
  `tests/test_limites.py` (los dos límites, por ruta, y la app real
  llamada por ASGI con un `Content-Length` de 62 y 101 MB, sin mandar
  los bytes).
- **Docs**: README (fila nueva, 100 MB en `/video/*`, variable nueva),
  `CLAUDE.md` (límite de subida resuelto), `S2_RESULTS.md` (comando,
  ffprobe de las 4 pistas, contenedor ≠ códec) y
  `screenshots/s2/ex5_container.png`.
- 11 commits: límite (`feat` + `test`), service (`feat` + `test`),
  endpoint (`feat` + `test`), README, `CLAUDE.md`, un `fix` del mensaje
  del 400 de `start`, resultados y este `PROMPTS.md`.

### Decisiones

- **Bitrates**: AAC mono 64 kb/s (la mitad de los 128 kb/s del AAC
  estéreo por defecto: la mitad de canales), MP3 estéreo 96 kb/s (más bajo
  que los 160 kb/s del original, como pide el enunciado), AC-3 192 kb/s
  (lo habitual en AC-3 estéreo). Se ponen explícitos para que no dependan
  de los valores por defecto de cada versión de ffmpeg.
- **Idioma `eng`** en las tres pistas: BBB no tiene diálogos (lo más
  exacto sería `zxx`, "sin contenido lingüístico", de ISO 639-2), pero
  `eng` es lo más simple y lo entiende cualquier reproductor. El vídeo se
  queda con el `und` del original.
- **Títulos** `AAC mono`, `MP3 estéreo 96 kb/s`, `AC3 estéreo 192 kb/s`.
  ffmpeg los guarda en la caja `name` y ffprobe avisa `UDTA parsing
  failed retrying raw` con títulos de 5 letras o más (lo he comprobado:
  `ABCD` no avisa, `AACmono` sí). Es un aviso del lector y el título se
  lee bien; no se ha cambiado nada por ello.
- **`-disposition`**: solo el AAC es la pista por defecto. Sin esto
  ffmpeg marcaba las tres como `default`, y un reproductor no sabría cuál
  poner. No lo pedía el enunciado, pero es una línea por pista.
- **`start` como `float`** (`ge=0`): permite `start=62.5`. Se pasa a
  ffmpeg con 3 decimales (`f"{start:.3f}"`) porque ffmpeg no entiende
  `1e-05`. `nan` → 422. `start` ≥ duración → 400. Si quedan menos de 20 s,
  el MP4 sale más corto (no es un error).
- **El corte con `-c:v copy` empieza en un fotograma clave**: con `-ss`
  antes de `-i` ffmpeg salta al clave anterior. En BBB hay uno cada 0,5 s,
  así que con un `start` entero es exacto. No se ha añadido recodificación
  para cortes exactos: el enunciado pide no recodificar.
- **Sin `check_video`**: el service ya llama a ffprobe (que hace falta
  para saber si hay audio y la duración); un fallo de ffprobe es
  `VideoIlegibleError` → 400. Un fallo del ffmpeg final es 500 (el
  archivo sí era un vídeo). Un vídeo cuyo códec no quepa en MP4 (p. ej.
  Theora) daría 500; no se comprueba el códec.
- **Solo se usa el PRIMER audio** del archivo (`0:a:0`).
- **100 MB y no más**: da margen sobre los 62 MB de BBB. El límite de
  30 s del worker no ha hecho falta tocarlo: con BBB completo tarda 1,8 s
  en Docker (el vídeo no se recodifica y el audio son solo 20 s).
- **Memoria**: la API guarda el vídeo 2-3 veces por petición (temporal
  del formulario en `/tmp`, que en Docker es tmpfs, `file.read()` y la
  escritura en el volumen). Con 4 peticiones a la vez, ~1,2 GB como
  mucho, dentro de los 2,5 GB del contenedor de la API. No se ha medido
  con 4 BBB a la vez.

### Qué tuve que arreglar a mano

### Cómo lo he verificado

```text
# Encoders en los dos ffmpeg (Mac y Alpine):
$ ffmpeg -hide_banner -encoders | grep -E " (aac|libmp3lame|ac3|ac3_fixed) "
 A....D aac                  AAC (Advanced Audio Coding)
 A....D ac3                  ATSC A/52A (AC-3)
 A....D ac3_fixed            ATSC A/52A (AC-3) (codec ac3)
 A....D libmp3lame           libmp3lame MP3 (MPEG audio layer 3) (codec mp3)
$ docker compose run --rm --entrypoint ffmpeg ffmpeg -hide_banner -encoders | grep ...
(las mismas 4 líneas)

$ python -m pytest -v
services/video_container.py      35      0   100%
app/limites.py                   83      3    96%   154-155, 185
TOTAL                           938      5    99%
Required test coverage of 70% reached. Total coverage: 99.47%
481 passed, 1 skipped in 9.64s

$ flake8 app services tests
(sin errores)

# --- En local (uvicorn, ffmpeg/ffprobe del Mac) ---
$ curl -s -o media/bbb_container.mp4 -F "file=@media/bbb.mp4" http://localhost:8000/video/bbb-container
HTTP 200, 2541520 bytes, 0.272313 s
$ curl -s -o media/bbb_container_60s.mp4 -F "file=@media/bbb.mp4" -F start=60 http://localhost:8000/video/bbb-container
HTTP 200, 2707053 bytes, 0.269074 s
$ curl -F file=@media/sin_audio.mp4 ...
{"detail":"El vídeo no tiene audio: no hay nada que exportar a AAC, MP3 y AC3."}
HTTP 400
$ curl -F file=@media/no_video.txt ...
{"detail":"El archivo no es un vídeo válido o está corrupto."}
HTTP 400
$ curl -F file=@media/vacio.mp4 ...
{"detail":"El archivo está vacío."}
HTTP 400
$ curl -F file=@media/bbb.mp4 -F start=9999 ...
{"detail":"El recorte no puede empezar ahí: start=9999.0 s está fuera del vídeo (dura 596.458 s)."}
HTTP 400
$ curl -F file=@media/bbb.mp4 -F start=-1 ...
{... "msg":"Input should be greater than or equal to 0" ...}
HTTP 422
$ curl -F file=@media/grande_101mb.bin ...
{"detail": "El archivo es demasiado grande (máximo 100 MB)."}
HTTP 413
$ curl -F file=@media/bbb.mp4 -F factor=2 http://localhost:8000/image/resize
{"detail": "El archivo es demasiado grande (máximo 20 MB)."}
HTTP 413

$ ffprobe -v error -show_entries stream=index,codec_type,codec_name,channels,bit_rate -of json media/bbb_container.mp4
h264 (656143) | aac 1 canal (64059) | mp3 2 canales (96000) | ac3 2 canales (192000)
(salida completa en S2_RESULTS.md)
$ ffprobe ... media/bbb_container_60s.mp4
4 pistas de 20.000000 s; format duration=20.000000

# Las 3 pistas de audio tienen sonido (volumedetect, 20 s):
a:0 (AAC mono)  mean_volume: -24.7 dB  max_volume: -7.7 dB
a:1 (MP3)       mean_volume: -26.9 dB  max_volume: -6.9 dB
a:2 (AC3)       mean_volume: -26.4 dB  max_volume: -6.5 dB
original        mean_volume: -26.4 dB  max_volume: -6.4 dB

# Prueba visual: screenshots/s2/ex5_container.png (fotogramas 0, 240 y 479
# con start=0 y start=60), abierta y revisada: negro inicial de BBB (YAVG
# del fotograma 0 del original = 16), prado, pájaro; con start=60, el conejo.

# --- En Docker (docker compose up --build -d) ---
$ curl -s -o media/bbb_container_docker.mp4 -F "file=@media/bbb.mp4" http://localhost:8000/video/bbb-container
HTTP 200, 2541008 bytes, 1.824023 s
$ ... -F start=60
HTTP 200, 2706789 bytes, 1.482889 s
sin_audio.mp4 -> 400, no_video.txt -> 400, vacio.mp4 -> 400, start=9999 -> 400 (los mismos mensajes)
$ ffprobe ... media/bbb_container_docker.mp4
stream|index=0|codec_name=h264|codec_type=video|bit_rate=656143|disposition:default=1|tag:language=und
stream|index=1|codec_name=aac|codec_type=audio|channels=1|bit_rate=64160|disposition:default=1|tag:language=eng|tag:name=AAC mono
stream|index=2|codec_name=mp3|codec_type=audio|channels=2|bit_rate=96004|disposition:default=0|tag:language=eng|tag:name=MP3 estéreo 96 kb/s
stream|index=3|codec_name=ac3|codec_type=audio|channels=2|bit_rate=192000|disposition:default=0|tag:language=eng|tag:name=AC3 estéreo 192 kb/s
(los títulos con "é" pasan bien por el archivo .job del volumen)

$ docker compose logs ffmpeg | tail -12
ffmpeg-1  | 2026-12-21T17:53:21Z [worker] c300e977... empieza ffmpeg (54 argumentos)
ffmpeg-1  | 2026-12-21T17:53:21Z [worker] c300e977... termina código=0
ffmpeg-1  | 2026-12-21T17:53:22Z [worker] 06792ebb... empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T17:53:22Z [worker] 06792ebb... termina código=0
ffmpeg-1  | 2026-12-21T17:53:22Z [worker] e0a86e9a... empieza ffmpeg (54 argumentos)
ffmpeg-1  | 2026-12-21T17:53:23Z [worker] e0a86e9a... termina código=0
ffmpeg-1  | 2026-12-21T17:53:23Z [worker] 3b869429... empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T17:53:23Z [worker] 3b869429... termina código=0
ffmpeg-1  | 2026-12-21T17:53:24Z [worker] ecf419ba... empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T17:53:24Z [worker] ecf419ba... termina código=1
ffmpeg-1  | 2026-12-21T17:53:24Z [worker] e12629da... empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T17:53:24Z [worker] e12629da... termina código=0
(cada petición: ffprobe + ffmpeg de 54 argumentos; código=1 = no_video.txt;
 el último ffprobe = start=9999, que la API rechaza sin llamar a ffmpeg)
$ docker compose exec api ls -A /data/jobs
(vacía)

$ docker compose run --rm api pytest -q
Required test coverage of 70% reached. Total coverage: 99.47%
441 passed, 41 skipped in 45.24s

$ docker compose down
```
EOF
git add PROMPTS.md && git commit -qm "docs: add S2 ex5 section to PROMPTS.md

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline a5f5dca..HEAD && git status --short
```

<details><summary>resultado</summary>

```text
ddcfe40 docs: add S2 ex5 section to PROMPTS.md
15c800e docs: add ex5 BBB container results and frame capture
1c4b4a4 fix: avoid repeating the start error message in /video/bbb-container
7a20756 docs: document the video upload limit in CLAUDE.md
13f8826 docs: document /video/bbb-container and the video upload limit in README
e306806 test: add tests for POST /video/bbb-container
f9f33d1 feat(api): add POST /video/bbb-container
8c104fe test: add tests for the BBB container service
ef8444d feat(services): add BBB container service (video copy + 3 audio tracks)
fdb442c test: cover the per-route video upload limit
bc40bc6 feat(api): add a 100 MB upload limit for /video/ routes
?? .coverage
```

</details>

⏺ I wrote "10 nuevos" for `test_limites.py`, but the real number is 9 (1+1+5+1+1). Fixing that in the last commit (it hasn't been pushed):

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -i '' 's/`tests\/test_api_video_container.py` (19) y 10 nuevos en/`tests\/test_api_video_container.py` (19) y 9 nuevos en/; s/`tests\/test_video_container.py` (17), $/`tests\/test_video_container.py` (17),/' PROMPTS.md && grep -n "9 nuevos en" PROMPTS.md && git add PROMPTS.md && git commit -q --amend --no-edit && git log --oneline -1 && git status --short
```

<details><summary>resultado</summary>

```text
2997:  `tests/test_api_video_container.py` (19) y 9 nuevos en
ba2083c docs: add S2 ex5 section to PROMPTS.md
?? .coverage
```

</details>

⏺ He terminado el ejercicio 5: `POST /video/bbb-container` funciona en local y en Docker con `media/bbb.mp4` completo, y devuelve un MP4 de 4 pistas (guardado en `media/bbb_container.mp4`). Pasan todos los tests (481, más 1 skip) y flake8 no da errores.

## 1. Qué está hecho

- **Límite de subida para vídeo** (`app/limites.py`): las rutas `/video/` aceptan hasta 100 MB (`MAX_VIDEO_UPLOAD_BYTES`); el resto de la API sigue en 20 MB. El límite se elige por la ruta antes de leer el cuerpo, así que un archivo demasiado grande sigue dando 413 sin leer de más. Está explicado en el docstring, en `CLAUDE.md` y en el README.
- **Service** `services/video_container.py`: primero ffprobe comprueba que hay vídeo, que hay audio y que `start` cae dentro del vídeo. Después hace **un solo** comando de ffmpeg: el vídeo con `-c:v copy`, y el mismo audio mapeado 3 veces como AAC mono 64k, MP3 estéreo 96k y AC3 192k, con título, idioma y solo el AAC marcado como pista por defecto.
- **Endpoint**: recibe `file` y `start` (float ≥ 0, por defecto 0).
  - 400 si el archivo está vacío, no es un vídeo, no tiene audio o `start` está fuera del vídeo.
  - 422 si `start` es negativo.
  - 413 si pasa de 100 MB.
  - 500 si falla ffmpeg o el worker no responde.
- **El ffmpeg de Alpine ya tiene `libmp3lame` y `ac3`**; no he tenido que cambiar nada.
- **Tests nuevos**: 17 del service, 19 del endpoint (vídeos sintéticos con audio) y 9 de límites. Los de límites prueban la app real con un `Content-Length` de 62 y de 101 MB sin enviar esos bytes.
- **Resultados**:
  - En local: 200 en 0,27 s. En Docker: 1,8 s, y en `docker compose logs ffmpeg` se ve que lo hace el worker (`ffprobe` y luego `ffmpeg (54 argumentos)`).
  - Dentro de Docker los tests dan 441 passed y 41 skipped; los skips son tests que llaman a ffmpeg directamente y la imagen de la API no lo tiene.
  - Las 3 pistas de audio tienen sonido (lo he medido con `volumedetect`).
  - He mirado los fotogramas: `screenshots/s2/ex5_container.png`.
- **Documentación**: sección del ex5 en `S2_RESULTS.md` (comando, los dos ffprobe y "contenedor ≠ códec") y en `PROMPTS.md` (con *Qué tuve que arreglar a mano* vacío).
- **11 commits** desde `bc40bc6` hasta `ba2083c`, sin push. Uvicorn está parado y `docker compose down` hecho.

## 2. Problemas y dudas que quedan

- **Aviso de ffprobe**: con títulos de 5 letras o más, ffprobe escribe `UDTA parsing failed retrying raw`. Es un aviso al leer el archivo, no un fallo: los títulos se leen bien. Está documentado en `S2_RESULTS.md`.
- **Corte con `-c:v copy`**: el corte empieza en el fotograma clave anterior a `start`. En BBB hay uno cada 0,5 s, así que con segundos enteros el corte es exacto; con otros vídeos puede empezar un poco antes.
- **Idioma**: he puesto `eng`, aunque `zxx` ("sin contenido lingüístico") sería lo más exacto para BBB.
- **Memoria**: calculo ~1,2 GB con 4 BBB a la vez en la API, pero no lo he medido.
- **Ex4 desactualizado**: en la tabla de errores del ex4 de `S2_RESULTS.md`, `bbb.mp4 → 413` ya no se cumple. No lo he cambiado porque es el registro del ex4; lo explico en el ex5.
- **Un `rm` demasiado amplio**: al limpiar mis pruebas borré `media/t*.mp4`. Lo he comprobado: los únicos archivos con ese nombre que aparecen en la documentación (`tmp_yuv*.mp4`) ya no existían en el ex3, así que no parece que se haya perdido nada.

## 3. EXPLÍCAMELO TODO

**Contenedor vs. códec.** Un **códec** comprime una señal: H.264 el vídeo; AAC, MP3 y AC-3 el audio. Un **contenedor** (MP4, MKV) solo *empaqueta* señales ya comprimidas y guarda cuándo se reproduce cada trozo.

- Un MP4 (ISO BMFF, ISO/IEC 14496-12) es un árbol de "cajas". Dentro de `moov` hay una caja `trak` por pista, con su tipo (`vide` o `soun`), su códec (`avc1`, `mp4a`, `ac-3`), su idioma y una tabla que dice dónde están sus muestras dentro de `mdat`.
- No hay límite de pistas. Por eso una película puede llevar varios doblajes, o estéreo y 5.1 a la vez. El reproductor pone la que está marcada como `default` y deja cambiar a las demás.
- El contenedor solo limita *qué códecs* admite. MP3 entra como `mp4a`, con el identificador de "MPEG-1 Audio"; AC-3 entra como `ac-3`, según ETSI TS 102 366, Anexo F.

**El comando, parte por parte:**

- **`-ss 0.000` antes de `-i`**: busca en la entrada, saltando directamente al fotograma clave anterior a esa posición; es rápido.
- **`-t 20` después de `-i`**: es la duración *de la salida*.
- **`-map 0:v:0`**: el primer vídeo del archivo 0.
- **`-map 0:a:0` tres veces**: tres pistas de salida que salen del mismo audio. ffmpeg lo decodifica una vez y lo manda a tres encoders.
- **`-c:v copy`**: copia los paquetes H.264 sin decodificarlos.
  - No hay pérdida de calidad y tarda 0,27 s.
  - Por eso solo se puede cortar en un fotograma **I**: los P y B dependen de los anteriores y no se pueden decodificar sin ellos. Es la estructura del GOP.
- **`-c:a:N`, `-b:a:N`, `-ac:a:N`**: encoder, bitrate y número de canales de la N-ésima pista de audio **de salida**. `-ac 1` mezcla L y R en un solo canal (mono).
- **`-metadata:s:a:N title=…` y `language=eng`**: el nombre y el idioma de la pista. En MP4, el título se guarda en la caja `name`.
- **`-disposition:a:0 default`** (y `0` en las otras): cuál suena al abrir el vídeo.

**Por qué cambian los tamaños.** Cada códec es un codificador perceptual: con un banco de filtros o una MDCT pasa a frecuencia, y usa un modelo psicoacústico para quitar lo que no se oye.

- **AAC**: MDCT con ventanas de 1024 muestras; es más eficiente que MP3 al mismo bitrate.
- **MP3**: banco de filtros híbrido (polifásico + MDCT); a 96 kb/s ya se notan artefactos.
- **AC-3**: MDCT de bloques de 256/512; necesita más bitrate para la misma calidad, pero es el estándar de DVD y TV.
- **Mono**: la mitad de canales, la mitad de bitrate (64k).
- **El `start 0.016` del AC-3**: es su retardo inicial (*priming*), y el contenedor lo apunta para no desincronizar.

**Preguntas que te puede hacer el profe:**

1. *¿Por qué no puedes cortar en el segundo 60,3 exacto sin recodificar?*
   Porque con `-c:v copy` no se decodifica nada, y el primer fotograma de la salida tiene que ser un fotograma I (autocontenido). Si el 60,3 cae en un P o un B, ffmpeg empieza en el I anterior. Para un corte exacto hay que recodificar, al menos el primer GOP.
2. *¿El MP3 dentro del MP4 es "un MP4" o "un MP3"?*
   El archivo es un MP4: el contenedor. Una de sus pistas contiene tramas MP3: el códec. La extensión indica el contenedor, no el códec. Por eso `ffprobe` dice `mov,mp4…` en el formato y `mp3` en la pista 2.
3. *¿Por qué ha hecho falta un límite de subida propio para vídeo y no se ha subido el de 20 MB?*
   Porque el límite es una defensa contra abusos (ex10). Las imágenes no necesitan más de 20 MB, y subirlo para todas las rutas solo daría más margen a un atacante. Con un límite por ruta, solo `/video/` acepta 100 MB, lo justo para BBB (62 MB) con margen. Además se decide antes de leer el cuerpo, así que sigue sin gastar memoria con archivos enormes.

*Fin del turno · 269 s · 20 pasos · success*

