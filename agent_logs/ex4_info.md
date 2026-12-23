# S2 – Ejercicio 4: Información de un vídeo (trabajador)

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
# Ejercicio 4 – Información de un vídeo (y resolver ffprobe)

> **Video info.** Create an endpoint that reads a video and returns at least 5 relevant data. Use ffprobe with JSON output: codec, profile/level, bitrate, fps, pix_fmt, duration…
> Deliver: endpoint + an example JSON response

## Primero: el punto abierto de `ffprobe` (decidido)

La imagen de la API no tiene ffprobe y el worker solo ejecuta `ffmpeg`. Solución decidida:

- En `services/ffmpeg_runner.py`, nueva función `run_ffprobe(args, *, context="") -> str` que devuelve el **stdout** de ffprobe. Mismas validaciones que `run_ffmpeg` (lista de `str`, sin saltos de línea).
  - Modo `local`: `subprocess.run(["ffprobe", *args], capture_output=True, text=True)`.
  - Modo `volume`: mismo protocolo de cola, pero el archivo de trabajo indica el programa. Diseño: el worker acepta `<id>.job` (ffmpeg, como ahora) y `<id>.probe` (ffprobe); para `.probe` guarda el stdout en `<id>.out` (temporal + `mv`) **antes** de dejar `<id>.done`. El worker solo puede ejecutar esos dos programas (lista blanca, nada configurable desde el archivo). La API lee `<id>.out` y lo borra con los demás en la limpieza.
- Comprueba que el `ffmpeg` de Alpine trae `ffprobe` (`docker compose run --rm --entrypoint ffprobe ffmpeg -version`); si no, añade lo necesario al `ffmpeg/Dockerfile`.
- Tests para `run_ffprobe` en los dos modos (mira `tests/test_ffmpeg_runner.py`: simula el worker igual que allí) y actualiza `CLAUDE.md`: el punto abierto de ffprobe queda resuelto (explica cómo se usa `run_ffprobe`). Commits separados para el runner, el worker y la doc.

## Después: el endpoint

- `POST /video/info` en `app/routers/video.py`, service `services/video_info.py`, con `ffprobe -v error -print_format json -show_format -show_streams`.
- Respuesta JSON con `response_model` (modelos en `app/schemas.py`), por ejemplo: contenedor (`format_name`), duración, tamaño, bitrate total, número de pistas; para el vídeo: codec, profile, level, ancho, alto, fps (como número, calculado desde `avg_frame_rate`), `pix_fmt`, bitrate, número de fotogramas; para el audio (si hay): codec, sample rate, canales, layout, bitrate. Campos que ffprobe no dé → `null`.
- Archivo vacío o que ffprobe no puede leer → 400. Fallo del worker → 500.
- Tests del service (con salida de ffprobe simulada y con un vídeo sintético real) y del endpoint.
- `S2_RESULTS.md`, Ejercicio 4: la respuesta JSON real con `media/bbb_20s.mp4` y una línea explicando cada campo (qué es el profile/level de H.264, `pix_fmt`, etc.).

Log: `agent_logs/ex4_info.md`.
~~~~

*Sesión `49899c91-3657-4537-8d0a-9cfc3d701985` · modelo `claude-opus-5-5` · permisos `auto`*

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat services/ffmpeg_runner.py ffmpeg/worker.sh ffmpeg/Dockerfile && ls services tests app app/routers && git log --oneline | head -20
```

<details><summary>resultado</summary>

```text
<persisted-output>
Output too large (30.9KB). Full output saved to: /Users/juliocaballerocarrion/.claude/projects/-Users-juliocaballerocarrion-Desktop-Uni-Audio-Coding-P1-Ship-it-P1---Ship-it-/49899c91-3657-4537-8d0a-9cfc3d701985/tool-results/b2o92xuca.txt

Preview (first 2KB):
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
… (14 líneas más)
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/services/ffmpeg_runner.py
```

<details><summary>resultado</summary>

```text
1	"""Ejecutar ffmpeg desde la API: en local o a través del contenedor de FFmpeg.
2	
3	Ejercicio 5 (docker-compose). Hasta el ex4, ``services/resize.py`` y
4	``services/chroma.py`` llamaban a ``subprocess.run`` directamente, así que
5	ffmpeg tenía que estar instalado donde corre la API. Ahora los dos llaman a
6	:func:`run_ffmpeg`, que elige CÓMO se ejecuta ffmpeg según la variable de
7	entorno ``FFMPEG_MODE``:
8	
9	``local`` (por defecto)
10	    ``subprocess.run`` como antes. Es lo que se usa con ``uvicorn`` en el
11	    Mac (ffmpeg de Homebrew) y en los tests.
12	
13	``volume``
14	    La API NO ejecuta ffmpeg: deja un "trabajo" en la carpeta de cola del
15	    volumen compartido y el worker del contenedor de FFmpeg
16	    (``ffmpeg/worker.sh``) lo ejecuta. El protocolo, con
17	    ``<cola> = $FFMPEG_SHARED_DIR/jobs``:
18	
19	    1. La API escribe los argumentos de ffmpeg, UNO POR LÍNEA, en
20	       ``<cola>/<id>.job.tmp`` y lo renombra a ``<cola>/<id>.job`` con
21	       ``os.replace`` (atómico: el worker nunca ve un trabajo a medias).
22	    2. El worker reclama el trabajo con ``mv <id>.job <id>.running``
23	       (también atómico: un trabajo nunca se procesa dos veces).
24	    3. El worker ejecuta ``ffmpeg -nostdin <argumentos>`` y deja
25	       ``<id>.done`` (contenido: ``0``) o ``<id>.err`` (código de salida en
26	       la primera línea y después el final del stderr), escritos también
27	       con temporal + ``mv``.
28	    4. La API espera a que aparezca ``.done`` o ``.err`` (como mucho
29	       ``FFMPEG_TIMEOUT`` segundos) y borra todos sus archivos de la cola.
30	
… (342 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat ffmpeg/worker.sh ffmpeg/Dockerfile docker-compose.yml && ls services tests app app/routers agent_logs screenshots && git log --oneline | head -30
```

<details><summary>resultado</summary>

```text
#!/bin/sh
# worker.sh – worker de la cola de trabajos de ffmpeg (ejercicio 5).
#
# Corre dentro del contenedor de FFmpeg (servicio "ffmpeg" del
# docker-compose.yml, que sobrescribe el ENTRYPOINT de la imagen para
# lanzar este script). La API (services/ffmpeg_runner.py, modo "volume")
# deja trabajos en la carpeta de cola del volumen compartido y este script:
#
#   1. Cada ~0.5 s busca archivos <id>.job en la cola.
#   2. Reclama cada uno con "mv <id>.job <id>.running" (atómico).
#   3. Lee los argumentos de ffmpeg, UNO POR LÍNEA, sin eval ni sh -c.
#   4. Ejecuta "ffmpeg -nostdin <argumentos>".
#   5. Deja <id>.done (contenido "0") o <id>.err (código de salida + final
#      del stderr), escrito también de forma atómica (temporal + mv).
#   6. Escribe una línea de log por trabajo en stdout
#      (se ve con "docker compose logs ffmpeg").
#   7. Con SIGTERM/SIGINT (docker compose down, Ctrl+C) termina enseguida.
#
# Está en POSIX sh (no bash): la imagen es debian:bookworm-slim, donde
# /bin/sh es dash. Es la única pieza del proyecto que no es Python porque
# la imagen de FFmpeg no tiene Python y meterlo solo para este bucle la
# haría bastante más grande.
#
# Configuración (variables de entorno):
#   FFMPEG_JOBS_DIR  carpeta de la cola (por defecto /data/jobs). Se puede
#                    cambiar para probar el worker en local contra una
#                    carpeta temporal.
#
# Fuentes:
#   - Lenguaje del shell POSIX (expansión de parámetros, "set --", "$@",
… (562 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat app/routers/video.py services/video_chroma.py && sed -n 1,400p app/schemas.py | grep -n "class\|^from\|^import" 
```

<details><summary>resultado</summary>

```text
"""Router de vídeo (S2 – MPEG-4 Lab): ``POST /video/resize`` (ex2) y
``POST /video/chroma`` (ex3).

Aquí irán todos los endpoints de vídeo del S2. Igual que ``image.py``, el
router no monta comandos de ffmpeg (eso es ``services/video_resize.py`` y
``services/video_chroma.py``). Los dos endpoints siguen el mismo flujo
(``_procesar_video``):

1. Lee la subida; si está vacía -> 400.
2. La guarda en la carpeta de ``ffmpeg_work_dir()`` con un nombre fijo.
3. Comprueba con ffmpeg que es un vídeo (``check_video``); si no -> 400.
4. Lo procesa (resolución o croma) y devuelve el MP4.
5. Si ffmpeg falla, no está instalado o el worker no responde -> 500.

Límites (punto abierto de ``CLAUDE.md``, decidido en el ex2: NO se
cambian). Se mantienen los de las imágenes de la P1:

- **20 MB por petición** (``MAX_UPLOAD_BYTES``, middleware ``LimiteCuerpo``
  de ``app/limites.py``): un vídeo más grande recibe 413 antes de llegar
  aquí. Big Buck Bunny entero (``media/bbb.mp4``, ~62 MB) NO cabe; para
  probar se usa un recorte de 20 s (``media/bbb_20s.mp4``, ~2 MB), que es
  también el vídeo con el que trabaja el resto del S2.
- **30 s de espera al worker** (``FFMPEG_TIMEOUT``) por cada ejecución de
  ffmpeg. Por eso la salida es como mucho 960x540 (ver ``ANCHO_MAX`` y
  ``ALTO_MAX``): es lo más grande que, con el recorte de 20 s, se codifica
  con holgura en el contenedor de FFmpeg (1 CPU).
- Como mucho ``MAX_PESADAS`` peticiones pesadas a la vez (503 si no).

``comprobar_pixeles`` (el límite de 4 megapíxeles de las imágenes) no se
usa: Pillow no abre un vídeo, así que no haría nada. El tamaño de SALIDA
… (349 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat tests/test_ffmpeg_runner.py && sed -n 1,40p app/schemas.py && sed -n 120,200p app/schemas.py
```

<details><summary>resultado</summary>

```text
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
… (454 líneas más)
```

</details>

⏺ Leyendo el código existente (runner, worker, tests) antes de implementar `run_ffprobe`. Sigo.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat tests/conftest.py && sed -n 1,80p tests/test_video_chroma.py && sed -n 1,60p tests/test_api_video_chroma.py && ls S2_RESULTS.md screenshots/s2; grep -n "^#" PROMPTS.md | tail -30
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && awk '/^## Ejercicio 3/,0' PROMPTS.md && grep -n "ffprobe\|Ejercicio 3" S2_RESULTS.md | head && tail -5 S2_RESULTS.md
```

<details><summary>resultado</summary>

```text
"""Fixtures compartidas por varios archivos de test.

pytest carga este archivo automáticamente antes que los tests de esta
carpeta; las fixtures definidas aquí se pueden usar en cualquier test solo
poniendo su nombre como argumento, sin importarlas.

Fuente (sección "conftest.py: sharing fixtures across multiple files"):
https://docs.pytest.org/en/stable/reference/fixtures.html
"""

import os
import shutil
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.main import app
from tests.helpers import imagen_a_bytes

# Raíz del repo: este archivo está en <repo>/tests/conftest.py.
RAIZ_REPO = Path(__file__).resolve().parent.parent

# Ex7: copia de las variables FFMPEG_* tal y como estaban al arrancar
# pytest, ANTES de que la fixture autouse de abajo las borre. Dentro de
# "docker compose run api pytest" valen FFMPEG_MODE=volume y compañía (las
# pone el compose); así los tests de integración saben que hay un worker de
# FFmpeg al otro lado del volumen y pueden usarlo de verdad.
… (272 líneas más)
```

</details>

<details><summary>resultado</summary>

```text
<persisted-output>
Output too large (144.1KB). Full output saved to: /Users/juliocaballerocarrion/.claude/projects/-Users-juliocaballerocarrion-Desktop-Uni-Audio-Coding-P1-Ship-it-P1---Ship-it-/49899c91-3657-4537-8d0a-9cfc3d701985/tool-results/bzatzgm2z.txt

Preview (first 2KB):
## Ejercicio 3 – Migrar el S1

### Prompt

~~~~markdown
# P1 "Ship it! JPEG as a Service" – Ejercicio 3: Migrar el S1

Hola! Seguimos con la práctica. Te pongo en contexto rápido y luego te explico qué quiero, ¿vale?

## 1. Contexto del proyecto

Estoy haciendo la práctica P1 de la asignatura de codificación de vídeo de la UPF, que se llama **"Ship it! JPEG as a Service"**. La idea es coger lo que hicimos en el seminario S1 ("Build your own JPEG") y convertirlo poco a poco en una API de verdad, con FastAPI y Docker.

Los **ejercicios 1 y 2 ya están hechos** y commiteados en esta rama (`Julio-Caballero`). Ahora mismo el repo tiene:

- `app/` (`__init__.py`, `main.py`): la API de FastAPI con un único endpoint `GET /health`.
- `requirements.txt` (fastapi + uvicorn, versiones fijadas).
- `Dockerfile` en la raíz: imagen de la API (`python:3.13-slim`), que copia **solo** `requirements.txt` y `app/`.
- `ffmpeg/Dockerfile`: el contenedor de FFmpeg del ex2.
- `.dockerignore`, `.gitignore`, `PROMPTS.md` (con las secciones del ex1 y ex2: **míratelas**, la del ex3 tiene que seguir la misma estructura), `screenshots/p1/`.
- Las cosas del S1: `first_seminar.py`, `foto.jpeg`, `test_algorithm.png`, las carpetas de resultados (`ex3 - original-chroma-luma`, `ex3 - yuv outputs`, `ex4 - resized images`, `ex8 - comparision`), `README.md` y `AI_REVIEW.md`.

**Léete entero `first_seminar.py` antes de empezar**. Es un único archivo de ~450 líneas con los ejercicios ex2–ex9 del S1, y tiene bastantes cosas feas que justamente son las que hay que arreglar al migrar:

- `ColorTranslator` (ex2): `rgb_to_yuv` / `yuv_to_rgb` están escritas **sin `self` ni `@staticmethod`**, y el código de prueba (con prints) está **dentro del cuerpo de la clase**.
- `resize` (ex4): llama a ffmpeg con `subprocess`, pero está **indentada dentro de `ColorTranslator` sin querer**, escribe el output con un nombre fijo en la carpeta actual y no mira si ffmpeg ha fallado.
… (2 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 2582,2760p PROMPTS.md; echo ======; head -20 S2_RESULTS.md; grep -n "^##" S2_RESULTS.md
```

<details><summary>resultado</summary>

```text
### Log del agente

[agent_logs/ex3_chroma.md](agent_logs/ex3_chroma.md)

### Qué hizo la IA

- **`services/video_chroma.py`**: `change_video_chroma(entrada, salida,
  mode)` con `-map 0:v:0 -map 0:a:0? -c:v libx264 -preset medium -crf 23
  -pix_fmt <yuv444p|yuv422p|yuv420p> -c:a aac`. Reutiliza la tabla
  `PIX_FMTS` de `services/chroma.py` (P1, `/image/chroma`); un modo raro da
  `ValueError` sin llamar a ffmpeg. Pasa por `run_ffmpeg`.
- **`app/routers/video.py`**: `POST /video/chroma` con `mode` del enum
  `ChromaMode` (otro valor → 422). Sacó el flujo común del ex2 (leer →
  vacío 400 → `check_video` 400 → procesar → 500) a `_procesar_video`, y
  `_error_500` recibe ahora qué estaba haciendo ffmpeg para el mensaje.
  `/video/resize` se comporta igual (sus tests pasan sin cambios).
- **Tests**: `tests/test_video_chroma.py` (15) y
  `tests/test_api_video_chroma.py` (19). Helper nuevo en
  `tests/helpers.py`: `bytes_por_pixel` (saca 1 fotograma en crudo con
  `-f rawvideo` y divide por ancho x alto: 3 / 2 / 1,5), que sirve para
  saber el croma sin ffprobe y funciona también con el worker.
- **README**: fila nueva en la tabla de endpoints.
- **`S2_RESULTS.md`** (nuevo): tamaños y bitrates de las tres salidas,
  ffprobe (pix_fmt y profile), tamaño de 1 s en crudo, tabla resumen,
  experimento con `chroma_qp_offset`, PSNR por plano y comentario.
- **Capturas**: `screenshots/s2/ex3_chroma_{444,422,420}.png` (t = 10 s).

### Decisiones

- **"Mismos ajustes" = mismo comando.** Se ponen a mano `-preset medium
… (137 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && grep -rn "worker.sh" tests | head; grep -n "def \|run_ffmpeg" tests/helpers.py services/video_resize.py; which ffprobe ffmpeg; ffprobe -version | head -1; sed -n 1,60p tests/test_api_video.py | head -80; grep -n "video" README.md | head
```

<details><summary>resultado</summary>

```text
tests/test_ffmpeg_runner.py:6:  mismo que ``ffmpeg/worker.sh`` (reclamar con un renombrado, leer un
tests/test_ffmpeg_runner.py:218:    """Arranca un hilo que hace de ``ffmpeg/worker.sh``.
tests/test_ffmpeg_runner.py:235:                    # Reclamar con un renombrado (como "mv" en worker.sh).
tests/helpers.py:14:from services.ffmpeg_runner import FFmpegError, ffmpeg_work_dir, run_ffmpeg
tests/helpers.py:17:def imagen_a_bytes(img: Image.Image, formato: str = "PNG") -> bytes:
tests/helpers.py:37:# sine = un pitido). Todo pasa por run_ffmpeg, así que funciona igual en
tests/helpers.py:47:def generar_video(ancho: int = 64, alto: int = 48, segundos: int = 1,
tests/helpers.py:72:        run_ffmpeg(args, context="al generar el vídeo de test")
tests/helpers.py:76:def tamano_del_video(mp4: bytes) -> tuple[int, int]:
tests/helpers.py:90:        run_ffmpeg(["-y", "-i", str(entrada), "-frames:v", "1",
tests/helpers.py:96:def tiene_audio(mp4: bytes) -> bool:
tests/helpers.py:110:            run_ffmpeg(["-v", "error", "-i", str(entrada), "-map", "0:a:0",
tests/helpers.py:119:def bytes_por_pixel(mp4: bytes) -> float:
tests/helpers.py:127:    ``run_ffmpeg`` (funciona también con el worker de Docker).
tests/helpers.py:140:        run_ffmpeg(["-y", "-i", str(entrada), "-frames:v", "1",
services/video_resize.py:1:"""Cambiar la resolución de un vídeo con FFmpeg vía ``run_ffmpeg``. S2, ex2.
services/video_resize.py:44:from services.ffmpeg_runner import run_ffmpeg
services/video_resize.py:47:def check_video(input_path: str | Path) -> None:
services/video_resize.py:53:    error. Se usa ffmpeg (no ffprobe) porque ``run_ffmpeg`` y el worker
services/video_resize.py:71:    run_ffmpeg(args, context=f"al comprobar el vídeo {input_path!s}")
services/video_resize.py:74:def resize_video(input_path: str | Path, output_path: str | Path,
services/video_resize.py:123:    run_ffmpeg(args, context=f"al cambiar la resolución {input_path!s} -> "
/opt/homebrew/bin/ffprobe
/opt/homebrew/bin/ffmpeg
ffprobe version 9.1 Copyright (c) 2007-2026 the FFmpeg developers
"""Tests de POST /video/resize (S2, ex2).

Como en ``test_api_image.py``:

- **Con ffmpeg de verdad** (fixture ``ffmpeg_de_verdad``): en local usan el
… (57 líneas más)
```

</details>

⏺ First, check that the Alpine image has ffprobe.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && docker compose build ffmpeg -q 2>&1 | tail -3; docker compose run --rm --entrypoint ffprobe ffmpeg -version 2>&1 | head -3
```

<details><summary>resultado</summary>

```text
 Image practice1-ffmpeg Building 
 Image practice1-ffmpeg Built 
 Network practice1_default Creating 
 Network practice1_default Created 
 Container practice1-ffmpeg-run-8caaf6f2f5e4 Creating
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && docker compose run --rm --entrypoint ffprobe ffmpeg -version 2>/dev/null | head -3; docker compose run --rm --entrypoint sh ffmpeg -c 'which ffprobe; apk info -W /usr/bin/ffprobe' 2>/dev/null
```

<details><summary>resultado</summary>

```text
ffprobe version 8.1.4 Copyright (c) 2007-2026 the FFmpeg developers
built with gcc 15.2.0 (Alpine 15.2.0)
configuration: --prefix=/usr --disable-librtmp --disable-lzma --disable-static --disable-stripping --enable-avfilter --enable-gpl --enable-ladspa --enable-libaom --enable-libass --enable-libbluray --enable-libdav1d --enable-libdrm --enable-libdvdnav --enable-libdvdread --enable-libfontconfig --enable-libfreetype --enable-libfribidi --enable-libharfbuzz --enable-libjxl --enable-libmp3lame --enable-libopenmpt --enable-libopus --enable-libplacebo --enable-libpulse --enable-librav1e --enable-librist --enable-libshaderc --enable-libsoxr --enable-libsrt --enable-libssh --enable-libtheora --enable-libv4l2 --enable-libvidstab --enable-libvorbis --enable-libvpx --enable-libwebp --enable-libx264 --enable-libx265 --enable-libxcb --enable-libxml2 --enable-libxvid --enable-libzimg --enable-libzmq --enable-lto=auto --enable-lv2 --enable-openssl --enable-pic --enable-pthreads --enable-shared --enable-vaapi --enable-vdpau --enable-version3 --enable-vulkan --optflags=-O3 --enable-libsvtav1
/usr/bin/ffprobe
/usr/bin/ffprobe is owned by ffmpeg-8.1.4-r0
```

</details>

⏺ ffprobe is already in the Alpine package (`ffmpeg-8.1.4-r0`), so the Dockerfile needs no change. Now the runner.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python3 - <<'EOF'
from pathlib import Path
p = Path("services/ffmpeg_runner.py")
s = p.read_text()

def rep(old, new):
    global s
    assert s.count(old) == 1, old[:60]
    s = s.replace(old, new)

rep('''Decisión: la lista ``args`` NO lleva ``"ffmpeg"`` delante.''',
'''S2, ex4: ``ffprobe``. :func:`run_ffprobe` ejecuta ``ffprobe`` con el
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

Decisión: la lista ``args`` NO lleva ``"ffmpeg"`` delante.''')

rep('''# Cuántas líneas del final del stderr se ponen en el mensaje de error.
LINEAS_STDERR = 5
''', '''# Cuántas líneas del final del stderr se ponen en el mensaje de error.
LINEAS_STDERR = 5
# Programas que se pueden ejecutar y la extensión de su archivo de
# trabajo en la cola (la misma tabla está en ffmpeg/worker.sh).
EXTENSION_TRABAJO = {"ffmpeg": "job", "ffprobe": "probe"}
''')

rep('''def _mensaje_fallo(codigo: int, contexto: str, stderr: str) -> str:
    """Mensaje de error de ffmpeg, igual en los dos modos.

    Con ``contexto`` queda igual que el que daban resize.py y chroma.py
    en el ex4, p. ej. ``ffmpeg falló (código 1) al redimensionar a -> b:``
    seguido del final del stderr.
    """
    donde = f" {contexto}" if contexto else ""
    return (f"ffmpeg falló (código {codigo}){donde}:\\n"
            f"{_ultimas_lineas(stderr)}")''',
'''def _mensaje_fallo(codigo: int, contexto: str, stderr: str,
                   programa: str = "ffmpeg") -> str:
    """Mensaje de error de ffmpeg (o ffprobe), igual en los dos modos.

    Con ``contexto`` queda igual que el que daban resize.py y chroma.py
    en el ex4, p. ej. ``ffmpeg falló (código 1) al redimensionar a -> b:``
    seguido del final del stderr.
    """
    donde = f" {contexto}" if contexto else ""
    return (f"{programa} falló (código {codigo}){donde}:\\n"
            f"{_ultimas_lineas(stderr)}")''')

rep('''    args = list(args)
    _validar_argumentos(args)
    if get_mode() == "volume":
        _run_volume(args, context)
    else:
        _run_local(args, context)


def _run_local(args: list[str], contexto: str) -> None:
    """Modo ``local``: ejecuta ffmpeg aquí mismo con ``subprocess.run``."""
    # Comando como lista (sin shell): cada elemento es un argumento, así no
    # hay problemas con espacios en las rutas ni inyección de comandos.
    cmd = ["ffmpeg", *args]
    # capture_output=True guarda stdout/stderr en vez de llenar la terminal,
    # y text=True los devuelve como str (para el mensaje de error).
    resultado = subprocess.run(cmd, capture_output=True, text=True)
    # 0 = todo bien; cualquier otro código es un fallo de ffmpeg.
    if resultado.returncode != 0:
        raise FFmpegError(_mensaje_fallo(resultado.returncode, contexto,
                                         resultado.stderr))


def _run_volume(args: list[str], contexto: str) -> None:
    """Modo ``volume``: deja el trabajo en la cola y espera al worker."""''',
'''    _ejecutar("ffmpeg", args, context)


def run_ffprobe(args: list[str], *, context: str = "") -> str:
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
    return _ejecutar("ffprobe", args, context)


def _ejecutar(programa: str, args: list[str], contexto: str) -> str:
    """Valida los argumentos y ejecuta ``programa`` en el modo que toque.

    Returns:
        El stdout del programa ("" para ffmpeg en modo ``volume``: el
        worker lo tira porque nadie lo usa).
    """
    args = list(args)
    _validar_argumentos(args)
    if get_mode() == "volume":
        return _run_volume(args, contexto, programa)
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
    # ffprobe, para devolver el JSON).
    resultado = subprocess.run(cmd, capture_output=True, text=True)
    # 0 = todo bien; cualquier otro código es un fallo del programa.
    if resultado.returncode != 0:
        raise FFmpegError(_mensaje_fallo(resultado.returncode, contexto,
                                         resultado.stderr, programa))
    return resultado.stdout


def _run_volume(args: list[str], contexto: str,
                programa: str = "ffmpeg") -> str:
    """Modo ``volume``: deja el trabajo en la cola y espera al worker.

    Returns:
        Con ``ffprobe``, el contenido de ``<id>.out`` (su stdout); con
        ``ffmpeg``, ``""``.
    """''')

rep('''    temporal = cola / f"{id_trabajo}.job.tmp"   # el worker lo ignora
    trabajo = cola / f"{id_trabajo}.job"         # el worker busca *.job
    en_curso = cola / f"{id_trabajo}.running"    # lo crea el worker (mv)
    hecho = cola / f"{id_trabajo}.done"          # resultado: bien
    fallo = cola / f"{id_trabajo}.err"           # resultado: mal
''', '''    # .job (ffmpeg) o .probe (ffprobe): es lo que elige el programa.
    ext = EXTENSION_TRABAJO[programa]
    temporal = cola / f"{id_trabajo}.{ext}.tmp"  # el worker lo ignora
    trabajo = cola / f"{id_trabajo}.{ext}"       # el worker busca *.job
    en_curso = cola / f"{id_trabajo}.running"    # lo crea el worker (mv)
    hecho = cola / f"{id_trabajo}.done"          # resultado: bien
    fallo = cola / f"{id_trabajo}.err"           # resultado: mal
    salida = cola / f"{id_trabajo}.out"          # stdout de ffprobe
''')

rep('''                motivo = "lo ha recogido pero no ha terminado a tiempo"
            donde = f" {contexto}" if contexto else ""
            raise FFmpegTimeoutError(
                f"el worker de ffmpeg no responde: sin resultado tras "
                f"{timeout:g} s{donde}; {motivo}"
            )
        codigo, stderr = resultado
        if codigo != 0:
            raise FFmpegError(_mensaje_fallo(codigo, contexto, stderr))
    finally:''', '''                motivo = "lo ha recogido pero no ha terminado a tiempo"
            donde = f" {contexto}" if contexto else ""
            raise FFmpegTimeoutError(
                f"el worker de ffmpeg no responde: sin resultado tras "
                f"{timeout:g} s{donde}; {motivo}"
            )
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
    finally:''')

rep('''        for ruta in (temporal, trabajo, en_curso, hecho, fallo):''',
'''        #    - .out: la salida de ffprobe, ya leída (o sin leer si falló).
        for ruta in (temporal, trabajo, en_curso, hecho, fallo, salida):''')
p.write_text(s)
EOF
sed -n '/^def run_ffmpeg/,/^    """$/p' services/ffmpeg_runner.py | tail -5
```

<details><summary>resultado</summary>

```text
            resultado en ``FFMPEG_TIMEOUT`` segundos.
        FileNotFoundError: (modo ``local``) si el ejecutable ``ffmpeg`` no
            está instalado (lo lanza ``subprocess.run`` y se deja pasar;
            el router lo convierte en un 500).
    """
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -i '' 's|trabajo = cola / f"{id_trabajo}.{ext}"       # el worker busca \*.job|trabajo = cola / f"{id_trabajo}.{ext}"       # el worker lo busca|' services/ffmpeg_runner.py && grep -n "worker lo busca\|_ejecutar(\"ffmpeg\"" services/ffmpeg_runner.py
```

<details><summary>resultado</summary>

```text
247:    _ejecutar("ffmpeg", args, context)
332:    trabajo = cola / f"{id_trabajo}.{ext}"       # el worker lo busca
[This command modified 1 file you've previously read: services/ffmpeg_runner.py. Call Read before editing.]
```

</details>

⏺ Now the runner tests: extend the fake worker to handle `.probe`/`.out`, and add `run_ffprobe` tests.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python3 - <<'EOF'
from pathlib import Path
p = Path("tests/test_ffmpeg_runner.py")
s = p.read_text()
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:70]
    s = s.replace(old, new)

rep('''  argumento por línea y dejar ``.done`` o ``.err``), sin ejecutar ffmpeg.
''', '''  argumento por línea y dejar ``.done`` o ``.err``), sin ejecutar ffmpeg.
  S2, ex4: también entiende los trabajos ``.probe`` de :func:`run_ffprobe`
  (deja el stdout en ``.out`` antes del ``.done``).
''')
rep('''    get_timeout,
    run_ffmpeg,
)''', '''    get_timeout,
    run_ffmpeg,
    run_ffprobe,
)''')
rep('''def _proceso(returncode: int, stderr: str = "") -> subprocess.CompletedProcess:
    """Crea un resultado falso de subprocess.run con el código indicado."""
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout="", stderr=stderr)''',
'''def _proceso(returncode: int, stderr: str = "",
             stdout: str = "") -> subprocess.CompletedProcess:
    """Crea un resultado falso de subprocess.run con el código indicado."""
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout=stdout, stderr=stderr)''')
rep('''# Lo que hace el worker falso con cada trabajo: recibe la lista de
# argumentos leída del archivo y devuelve (código, stderr), o None para
# "reclamarlo y no contestar nunca".
Respuesta = Callable[[list[str]], tuple[int, str] | None]''',
'''# Lo que hace el worker falso con cada trabajo: recibe la lista de
# argumentos leída del archivo y devuelve (código, stderr), o None para
# "reclamarlo y no contestar nunca". Para un .probe puede devolver
# (código, stderr, stdout): el stdout se deja en <id>.out.
Respuesta = Callable[[list[str]], tuple | None]''')
rep('''    Uso: ``visto = worker_falso(respuesta)``. ``visto`` es un dict donde
    el hilo guarda el contenido crudo del último trabajo (``"crudo"``) y
    los argumentos leídos (``"args"``), para comprobarlos en el test.
    """''', '''    Uso: ``visto = worker_falso(respuesta)``. ``visto`` es un dict donde
    el hilo guarda el contenido crudo del último trabajo (``"crudo"``),
    los argumentos leídos (``"args"``) y el programa que ejecutaría el
    worker según la extensión (``"programa"``: ``.job`` -> ffmpeg,
    ``.probe`` -> ffprobe), para comprobarlos en el test.
    """''')
rep('''                for trabajo in sorted(modo_volume.glob("*.job")):
                    id_trabajo = trabajo.name.removesuffix(".job")''',
'''                trabajos = [*modo_volume.glob("*.job"),
                            *modo_volume.glob("*.probe")]
                for trabajo in sorted(trabajos):
                    id_trabajo, ext = trabajo.name.split(".")
                    programa = "ffmpeg" if ext == "job" else "ffprobe"''')
rep('''                    visto["crudo"] = crudo''', '''                    visto["crudo"] = crudo
                    visto["programa"] = programa''')
rep('''                    codigo, stderr = resultado
                    # Resultado escrito de forma atómica (temporal + mv).
                    tmp = modo_volume / f"{id_trabajo}.result.tmp"
                    if codigo == 0:''', '''                    codigo, stderr = resultado[:2]
                    # ffprobe bien: el stdout va a .out ANTES del .done.
                    if codigo == 0 and len(resultado) == 3:
                        tmp_out = modo_volume / f"{id_trabajo}.out.tmp"
                        tmp_out.write_text(resultado[2], encoding="utf-8")
                        os.replace(tmp_out,
                                   modo_volume / f"{id_trabajo}.out")
                    # Resultado escrito de forma atómica (temporal + mv).
                    tmp = modo_volume / f"{id_trabajo}.result.tmp"
                    if codigo == 0:''')
rep('''    visto = worker_falso(lambda args: (0, ""))
    run_ffmpeg(ARGS)
    # Un argumento por línea''', '''    visto = worker_falso(lambda args: (0, ""))
    run_ffmpeg(ARGS)
    assert visto["programa"] == "ffmpeg"
    # Un argumento por línea''')

s = s.replace('''# ---------------------------------------------------------------------------
# ffmpeg_work_dir: dónde va la carpeta de cada petición''', '''# ---------------------------------------------------------------------------
# run_ffprobe (S2, ex4): lo mismo, pero ejecuta ffprobe y devuelve stdout
# ---------------------------------------------------------------------------

ARGS_PROBE = ["-v", "error", "-print_format", "json", "-show_format",
              "-show_streams", "/data/work/req-1/entrada"]
JSON_PROBE = '{"streams": [], "format": {"format_name": "mov"}}'


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0, stdout=JSON_PROBE))
def test_ffprobe_local_devuelve_stdout(mock_run):
    """Ejecuta ["ffprobe", *args] sin shell y devuelve su stdout."""
    assert run_ffprobe(ARGS_PROBE) == JSON_PROBE
    assert mock_run.call_args.args[0] == ["ffprobe", *ARGS_PROBE]
    assert mock_run.call_args.kwargs == {"capture_output": True,
                                         "text": True}


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(
    1, "entrada: Invalid data found when processing input"))
def test_ffprobe_local_error(mock_run):
    """Código != 0 -> FFmpegError que dice "ffprobe falló"."""
    with pytest.raises(FFmpegError) as info:
        run_ffprobe(ARGS_PROBE, context="al leer x")
    mensaje = str(info.value)
    assert mensaje.startswith("ffprobe falló (código 1) al leer x:\\n")
    assert "Invalid data found" in mensaje


@mock.patch(SUBPROCESS_RUN, side_effect=FileNotFoundError("ffprobe"))
def test_ffprobe_local_sin_ffprobe(mock_run):
    """Sin ffprobe instalado: FileNotFoundError (el router da 500)."""
    with pytest.raises(FileNotFoundError):
        run_ffprobe(ARGS_PROBE)


@mock.patch(SUBPROCESS_RUN)
def test_ffprobe_valida_argumentos(mock_run):
    """Mismas validaciones que run_ffmpeg, antes de ejecutar nada."""
    with pytest.raises(ValueError, match="no puede contener saltos"):
        run_ffprobe(["-i", "a\\nb"])
    with pytest.raises(TypeError, match="tienen que ser str"):
        run_ffprobe([Path("entrada")])
    mock_run.assert_not_called()


def test_ffprobe_volume_bien(modo_volume, worker_falso):
    """El trabajo va como .probe (el worker ejecutaría ffprobe), la API
    devuelve el contenido del .out y la cola queda vacía (.out incluido).
    """
    visto = worker_falso(lambda args: (0, "", JSON_PROBE))
    assert run_ffprobe(ARGS_PROBE) == JSON_PROBE
    assert visto["programa"] == "ffprobe"
    assert visto["args"] == ARGS_PROBE
    assert list(modo_volume.iterdir()) == []


def test_ffprobe_volume_error(modo_volume, worker_falso):
    """Con .err: FFmpegError "ffprobe falló" y cola vacía."""
    worker_falso(lambda args: (1, "entrada: Invalid data found", "basura"))
    with pytest.raises(FFmpegError, match="ffprobe falló .código 1."):
        run_ffprobe(ARGS_PROBE)
    assert list(modo_volume.iterdir()) == []


def test_ffprobe_volume_done_sin_out(modo_volume, worker_falso):
    """Un .done sin .out (worker roto) es un FFmpegError, no un crash."""
    worker_falso(lambda args: (0, ""))
    with pytest.raises(FFmpegError, match="no ha dejado la salida"):
        run_ffprobe(ARGS_PROBE)
    assert list(modo_volume.iterdir()) == []


def test_ffprobe_volume_timeout(monkeypatch, modo_volume):
    """Sin worker: FFmpegTimeoutError y el .probe se borra."""
    monkeypatch.setenv("FFMPEG_TIMEOUT", "0.3")
    with pytest.raises(FFmpegTimeoutError, match="nadie ha recogido"):
        run_ffprobe(ARGS_PROBE)
    assert list(modo_volume.iterdir()) == []


def test_ffmpeg_en_volume_devuelve_vacio(modo_volume, worker_falso):
    """run_ffmpeg no devuelve nada aunque el worker deje un .out."""
    worker_falso(lambda args: (0, "", "no debería leerse"))
    assert run_ffmpeg(ARGS) is None
    assert list(modo_volume.iterdir()) == []


@pytest.mark.skipif(shutil.which("ffprobe") is None,
                    reason="ffprobe no está instalado")
def test_ffprobe_local_de_verdad(tmp_path):
    """Con el ffprobe instalado: devuelve un JSON con format y streams."""
    video = tmp_path / "v.mp4"
    run_ffmpeg(["-y", "-f", "lavfi", "-i", "testsrc=size=32x24:rate=5",
                "-t", "1", "-pix_fmt", "yuv420p", str(video)])
    datos = json.loads(run_ffprobe(["-v", "error", "-print_format", "json",
                                    "-show_format", "-show_streams",
                                    str(video)]))
    assert datos["streams"][0]["width"] == 32
    assert "mp4" in datos["format"]["format_name"]


# ---------------------------------------------------------------------------
# ffmpeg_work_dir: dónde va la carpeta de cada petición''')
rep('''import os
import subprocess''', '''import json
import os
import shutil
import subprocess''')
p.write_text(s)
EOF
source .venv/bin/activate && python -m pytest tests/test_ffmpeg_runner.py --no-cov -q 2>&1 | tail -5
```

<details><summary>resultado</summary>

```text
......................................                                   [100%]
38 passed in 1.64s
```

</details>

⏺ Runner tests pass. Commit the runner, then the worker.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && flake8 services tests && git add services/ffmpeg_runner.py tests/test_ffmpeg_runner.py && git commit -q -m "feat(services): add run_ffprobe to the ffmpeg runner

Runs ffprobe locally or through the worker (.probe job, stdout in .out)
and returns its stdout. Same validation and errors as run_ffmpeg.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1
```

<details><summary>resultado</summary>

```text
8e71e16 feat(services): add run_ffprobe to the ffmpeg runner
```

</details>

⏺ Now the worker script.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python3 - <<'EOF'
from pathlib import Path
p = Path("ffmpeg/worker.sh")
s = p.read_text()
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:70]
    s = s.replace(old, new)

rep('''#   7. Con SIGTERM/SIGINT (docker compose down, Ctrl+C) termina enseguida.
#''', '''#   7. Con SIGTERM/SIGINT (docker compose down, Ctrl+C) termina enseguida.
#
# S2, ex4 (ffprobe): además de <id>.job (ffmpeg) acepta <id>.probe, que se
# ejecuta con "ffprobe <argumentos>". Si ffprobe acaba bien, su stdout se
# deja en <id>.out (temporal + mv) ANTES del <id>.done, para que la API lo
# lea. La EXTENSIÓN es lo único que elige el programa y solo hay dos
# posibles (lista blanca en "procesar"): el contenido del archivo nunca
# decide qué se ejecuta.
#''')
rep('''# procesar RUTA_JOB: reclama y ejecuta UN trabajo.
procesar() {
    trabajo=$1
    # basename quita la carpeta y el sufijo: /data/jobs/abc.job -> abc
    id=$(basename "$trabajo" .job)
    en_curso="$JOBS_DIR/$id.running"
''', '''# procesar RUTA_TRABAJO: reclama y ejecuta UN trabajo (.job o .probe).
procesar() {
    trabajo=$1
    # Lista blanca: la extensión decide el programa y solo hay dos. El
    # basename quita la carpeta y el sufijo: /data/jobs/abc.job -> abc
    case $trabajo in
        *.job)   programa=ffmpeg;  id=$(basename "$trabajo" .job) ;;
        *.probe) programa=ffprobe; id=$(basename "$trabajo" .probe) ;;
        *)       return 0 ;;
    esac
    en_curso="$JOBS_DIR/$id.running"
''')
rep('''    # 4) Ejecutar ffmpeg. -nostdin: ffmpeg no lee de la entrada estándar
    #    (si no, podría quedarse esperando teclas como "q"). La salida
    #    normal se tira y el stderr se guarda para el .err.
    log "$id empieza ($# argumentos)"
    stderr_tmp="$TMP_DIR/worker-$id.stderr"
    ffmpeg -nostdin "$@" >/dev/null 2>"$stderr_tmp"
    codigo=$?
''', '''    # 4) Ejecutar el programa. El stderr se guarda para el .err.
    #    - ffmpeg: -nostdin, no lee de la entrada estándar (si no, podría
    #      quedarse esperando teclas como "q"). La salida normal se tira.
    #    - ffprobe: no tiene -nostdin; se le da /dev/null como entrada. Su
    #      stdout (el JSON) va a un temporal EN LA COLA (mismo sistema de
    #      archivos, para que el mv de después sea atómico).
    log "$id empieza $programa ($# argumentos)"
    stderr_tmp="$TMP_DIR/worker-$id.stderr"
    salida_tmp="$JOBS_DIR/$id.out.tmp"
    if [ "$programa" = ffmpeg ]; then
        ffmpeg -nostdin "$@" >/dev/null 2>"$stderr_tmp"
        codigo=$?
    else
        ffprobe "$@" </dev/null >"$salida_tmp" 2>"$stderr_tmp"
        codigo=$?
    fi
''')
rep('''        log "$id termina código=$codigo (la API ya no espera: descartado)"
        rm -f "$stderr_tmp"
        return 0''', '''        log "$id termina código=$codigo (la API ya no espera: descartado)"
        rm -f "$stderr_tmp" "$salida_tmp"
        return 0''')
rep('''    if [ "$codigo" -eq 0 ]; then
        printf '0\\n' > "$resultado_tmp"
        final="$JOBS_DIR/$id.done"''', '''    if [ "$codigo" -eq 0 ]; then
        # ffprobe: primero el .out (completo) y DESPUÉS el .done. Cuando
        # la API ve el .done, el .out ya está entero.
        if [ "$programa" = ffprobe ]; then
            mv "$salida_tmp" "$JOBS_DIR/$id.out"
        fi
        printf '0\\n' > "$resultado_tmp"
        final="$JOBS_DIR/$id.done"''')
rep('''    mv "$resultado_tmp" "$final"
    rm -f "$en_curso" "$stderr_tmp"''', '''    mv "$resultado_tmp" "$final"
    # El temporal del stdout ya no existe si se ha movido al .out; si
    # ffprobe falló (o era ffmpeg) se borra aquí.
    rm -f "$en_curso" "$stderr_tmp" "$salida_tmp"''')
rep('''    # El glob se ordena alfabéticamente. Si no hay ningún .job, el patrón
    # se queda tal cual ("/data/jobs/*.job"), por eso el [ -e ].
    for trabajo in "$JOBS_DIR"/*.job; do''', '''    # El glob se ordena alfabéticamente. Si no hay ningún .job, el patrón
    # se queda tal cual ("/data/jobs/*.job"), por eso el [ -e ]. Primero
    # los .job (ffmpeg) y luego los .probe (ffprobe).
    for trabajo in "$JOBS_DIR"/*.job "$JOBS_DIR"/*.probe; do''')
p.write_text(s)
EOF
which shellcheck && shellcheck ffmpeg/worker.sh; sh -n ffmpeg/worker.sh && echo sintaxis-ok
```

<details><summary>resultado</summary>

```text
shellcheck not found
sintaxis-ok
```

</details>

⏺ Test the real worker on the Mac against a temp folder, with `run_ffprobe`/`run_ffmpeg` in `volume` mode:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && T=$(mktemp -d) && (FFMPEG_JOBS_DIR=$T/jobs sh ffmpeg/worker.sh > $T/worker.log 2>&1 &) ; sleep 1; FFMPEG_MODE=volume FFMPEG_SHARED_DIR=$T python - <<'EOF'
import json
from services.ffmpeg_runner import run_ffprobe, run_ffmpeg, FFmpegError
d = json.loads(run_ffprobe(["-v","error","-print_format","json","-show_format","-show_streams","media/bbb_20s.mp4"]))
print("OK probe:", d["format"]["format_name"], [s["codec_name"] for s in d["streams"]])
try:
    run_ffprobe(["-v","error","-show_format","README.md"])
except FFmpegError as e:
    print("ERR probe:", str(e).splitlines()[0])
run_ffmpeg(["-v","error","-f","lavfi","-i","testsrc","-t","0.1","-f","null","-"])
print("OK ffmpeg")
EOF
sleep 0.6; cat $T/worker.log; ls -A $T/jobs; pkill -f "sh ffmpeg/worker.sh"; rm -rf $T
```

<details><summary>resultado</summary>

```text
OK probe: mov,mp4,m4a,3gp,3g2,mj2 ['h264', 'aac']
ERR probe: ffprobe falló (código 1):
OK ffmpeg
2026-12-21T16:06:01Z [worker] arrancado, vigilando /var/folders/6m/0zgb98yx31l2rl80pm27y2vc0000gn/T/tmp.HOMXPaHMH6/jobs
2026-12-21T16:06:02Z [worker] d5a2ed7c6070459c9922d75293b023ca empieza ffprobe (7 argumentos)
2026-12-21T16:06:02Z [worker] d5a2ed7c6070459c9922d75293b023ca termina código=0
2026-12-21T16:06:03Z [worker] a313fce6e645467e81b3bcf1907b4db3 empieza ffprobe (4 argumentos)
2026-12-21T16:06:03Z [worker] a313fce6e645467e81b3bcf1907b4db3 termina código=1
2026-12-21T16:06:03Z [worker] 92e7ae26e666418eb21dd2ed6bc8e18d empieza ffmpeg (11 argumentos)
2026-12-21T16:06:04Z [worker] 92e7ae26e666418eb21dd2ed6bc8e18d termina código=0
```

</details>

⏺ The real worker handles both job types and leaves the queue empty. Commit:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && git add ffmpeg/worker.sh && git commit -q -m "feat(ffmpeg): run ffprobe jobs in the worker

The worker now accepts <id>.probe jobs (ffprobe) besides <id>.job
(ffmpeg) and writes ffprobe's stdout to <id>.out before <id>.done. The
file extension is the only thing that picks the program (whitelist).

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1
```

<details><summary>resultado</summary>

```text
beb1ef1 feat(ffmpeg): run ffprobe jobs in the worker
```

</details>

⏺ Now update `CLAUDE.md` (the ffprobe open point is resolved).

**🔧 Edit**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/CLAUDE.md
--- antes
Errores: `FFmpegError` (ffmpeg falla), `FFmpegTimeoutError` (subclase; el worker no responde: capturarla ANTES) y `FileNotFoundError` (ffmpeg no instalado, modo local).

**Puntos abiertos del S2 (sin decidir: pregunta antes de resolverlos):**

- `ffprobe`: `run_ffmpeg` y el worker solo ejecutan `ffmpeg`, y `run_ffmpeg` no devuelve su salida. Falta decidir cómo se ejecuta `ffprobe`.
- Los límites
+++ después
Errores: `FFmpegError` (ffmpeg falla), `FFmpegTimeoutError` (subclase; el worker no responde: capturarla ANTES) y `FileNotFoundError` (ffmpeg no instalado, modo local).

**ffprobe (resuelto en el ex4 del S2):** `run_ffprobe(args, *, context="") -> str` (en `services/ffmpeg_runner.py`) ejecuta `ffprobe` y **devuelve su stdout**. Mismas reglas que `run_ffmpeg`: lista de `str` sin `"ffprobe"` delante, sin saltos de línea, rutas de `ffmpeg_work_dir()`, mismos errores (el mensaje empieza por `ffprobe falló`). En `volume` el trabajo va como `<id>.probe` (en vez de `<id>.job`); el worker ejecuta `ffprobe` y deja el stdout en `<id>.out` antes del `<id>.done`. La extensión es lo único que elige el programa (lista blanca: `.job` → ffmpeg, `.probe` → ffprobe). El `ffmpeg` de Alpine ya trae `ffprobe`.

```python
salida = run_ffprobe(["-v", "error", "-print_format", "json",
                      "-show_format", "-show_streams", str(entrada)],
                     context=f"al leer la info de {entrada!s}")
datos = json.loads(salida)
```

**Puntos abiertos del S2 (sin decidir: pregunta antes de resolverlos):**

- Los límites
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && grep -n "ffmpeg_runner.py\|worker.sh\|ÚNICO" CLAUDE.md
```

<details><summary>resultado</summary>

```text
The file /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/CLAUDE.md has been updated successfully.

You may not have seen this part of the file. Its first lines and the lines around your edit:
1	# CLAUDE.md – contexto del repo para agentes de IA
2	
3	## 1. Qué es el proyecto
...
63	
64	Errores: `FFmpegError` (ffmpeg falla), `FFmpegTimeoutError` (subclase; el worker no responde: capturarla ANTES) y `FileNotFoundError` (ffmpeg no instalado, modo local).
65	
[your edit]
75	**Puntos abiertos del S2 (sin decidir: pregunta antes de resolverlos):**
76	
77	- Los límites están pensados para imágenes: cuerpo máximo de 20 MB (`MAX_UPLOAD_BYTES`), 30 s de espera al worker (`FFMPEG_TIMEOUT`), un trabajo a la vez en el worker, y 512 MB y 1 CPU para el contene… [+14 chars]
78	
79	## 4. Convenciones de código
```

</details>

<details><summary>resultado</summary>

```text
19:  ffmpeg_runner.py      ÚNICO sitio que ejecuta ffmpeg
22:ffmpeg/                 Dockerfile (Alpine) y worker.sh del contenedor de FFmpeg
38:   - `volume` (docker-compose): deja `/data/jobs/<id>.job`; `ffmpeg/worker.sh` lo ejecuta en el otro contenedor y deja `<id>.done` o `<id>.err`.
66:**ffprobe (resuelto en el ex4 del S2):** `run_ffprobe(args, *, context="") -> str` (en `services/ffmpeg_runner.py`) ejecuta `ffprobe` y **devuelve su stdout**. Mismas reglas que `run_ffmpeg`: lista de `str` sin `"ffprobe"` delante, sin saltos de línea, rutas de `ffmpeg_work_dir()`, mismos errores (el mensaje empieza por `ffprobe falló`). En `volume` el trabajo va como `<id>.probe` (en vez de `<id>.job`); el worker ejecuta `ffprobe` y deja el stdout en `<id>.out` antes del `<id>.done`. La extensión es lo único que elige el programa (lista blanca: `.job` → ffmpeg, `.probe` → ffprobe). El `ffmpeg` de Alpine ya trae `ffprobe`.
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -i '' 's|  ffmpeg_runner.py      ÚNICO sitio que ejecuta ffmpeg|  ffmpeg_runner.py      ÚNICO sitio que ejecuta ffmpeg y ffprobe|' CLAUDE.md && sed -i '' 's|- \*\*Nunca `subprocess` en routers ni services.\*\* Siempre `run_ffmpeg`, y solo desde `services/`.|- **Nunca `subprocess` en routers ni services.** Siempre `run_ffmpeg` (o `run_ffprobe`), y solo desde `services/`.|' CLAUDE.md && git diff --stat && git add CLAUDE.md && git commit -q -m "docs: document run_ffprobe in CLAUDE.md

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1
```

<details><summary>resultado</summary>

```text
 CLAUDE.md | 14 +++++++++++---
 1 file changed, 11 insertions(+), 3 deletions(-)
7db4c9b docs: document run_ffprobe in CLAUDE.md
[This command modified 1 file you've previously read: CLAUDE.md. Call Read before editing.]
```

</details>

⏺ Runner, worker and docs are committed. Now the endpoint: first I look at the real ffprobe output for BBB.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && ffprobe -v error -print_format json -show_format -show_streams media/bbb_20s.mp4 | python3 -c "
import json,sys; d=json.load(sys.stdin)
for s in d['streams']: print({k:v for k,v in s.items() if k not in ('disposition','tags')})
print({k:v for k,v in d['format'].items() if k!='tags'})"; printf 'hola' > media/no_video.txt; ffprobe -v error -print_format json -show_format -show_streams media/no_video.txt; echo "code=$?"; ffmpeg -v error -y -f lavfi -i sine -t 1 media/solo_audio.wav; ffprobe -v error -print_format json -show_streams media/solo_audio.wav | head -5
```

<details><summary>resultado</summary>

```text
{'index': 0, 'codec_name': 'h264', 'codec_long_name': 'H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10', 'profile': 'Constrained Baseline', 'level': 13, 'codec_type': 'video', 'codec_tag_string': 'avc1', 'codec_tag': '0x31637661', 'mime_codec_string': 'avc1.42c00d', 'width': 320, 'height': 180, 'coded_width': 320, 'coded_height': 180, 'has_b_frames': 0, 'sample_aspect_ratio': '1:1', 'display_aspect_ratio': '16:9', 'pix_fmt': 'yuv420p', 'chroma_location': 'left', 'field_order': 'progressive', 'is_avc': 'true', 'nal_length_size': '4', 'id': '0x1', 'r_frame_rate': '24/1', 'avg_frame_rate': '24/1', 'time_base': '1/12288', 'start_pts': 0, 'start_time': '0.000000', 'duration_ts': 245760, 'duration': '20.000000', 'bit_rate': '656143', 'bits_per_raw_sample': '8', 'nb_frames': '480', 'extradata_size': 40}
{'index': 1, 'codec_name': 'aac', 'codec_long_name': 'AAC (Advanced Audio Coding)', 'profile': 'LC', 'codec_type': 'audio', 'codec_tag_string': 'mp4a', 'codec_tag': '0x6134706d', 'mime_codec_string': 'mp4a.40.2', 'sample_fmt': 'fltp', 'sample_rate': '48000', 'channels': 2, 'channel_layout': 'stereo', 'bits_per_sample': 0, 'initial_padding': 0, 'seek_preroll': 1024, 'id': '0x2', 'r_frame_rate': '0/0', 'avg_frame_rate': '0/0', 'time_base': '1/48000', 'start_pts': 0, 'start_time': '0.000000', 'duration_ts': 960512, 'duration': '20.010667', 'bit_rate': '160874', 'nb_frames': '938', 'extradata_size': 2}
{'filename': 'media/bbb_20s.mp4', 'nb_streams': 2, 'nb_programs': 0, 'nb_stream_groups': 0, 'format_name': 'mov,mp4,m4a,3gp,3g2,mj2', 'format_long_name': 'QuickTime / MOV', 'start_time': '0.000000', 'duration': '20.010667', 'size': '2054511', 'bit_rate': '821366', 'probe_score': 100}
media/no_video.txt: Invalid data found when processing input
{

}
code=1
{
    "streams": [
        {
            "index": 0,
            "codec_name": "pcm_s16le",
```

</details>

⏺ Now the service `services/video_info.py`:

**🔧 Write**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/services/video_info.py

"""Información de un vídeo con ffprobe (salida JSON). S2, ex4.

Ejecuta (con :func:`services.ffmpeg_runner.run_ffprobe`)::

    ffprobe -v error -print_format json -show_format -show_streams <entrada>

y resume el JSON de ffprobe en un dict con lo más relevante:

- **Contenedor** (``format``): nombre del formato, duración, tamaño,
  bitrate total y número de pistas.
- **Vídeo** (la PRIMERA pista de vídeo): codec, profile, level, ancho,
  alto, fps, ``pix_fmt``, bitrate y número de fotogramas.
- **Audio** (la PRIMERA pista de audio, si hay): codec, frecuencia de
  muestreo, canales, layout y bitrate.

ffprobe escribe casi todos los números como TEXTO (``"duration":
"20.010667"``, ``"bit_rate": "656143"``) y omite los campos que no conoce
(p. ej. un MKV no guarda ``bit_rate`` ni ``nb_frames`` por pista). Aquí
se convierten a ``int``/``float`` y lo que falte (o valga ``"N/A"``) queda
como ``None`` (``null`` en el JSON de la API).

Los fps se calculan desde ``avg_frame_rate`` (fotogramas / duración, como
fracción: ``"24/1"``, ``"30000/1001"``), no desde ``r_frame_rate`` (la
"base" de tiempos más pequeña que representa bien todos los fotogramas;
en un vídeo de fps variable no es la media).

El ``level`` se devuelve tal cual lo da ffprobe: en H.264 es el nivel x10
(``13`` = nivel 1.3, ``31`` = 3.1). ffprobe pone ``-99`` cuando no lo sabe
(``FF_LEVEL_UNKNOWN``): eso se devuelve como ``None``.

Este módulo no sabe nada de HTTP: el 400/500 lo decide
``app/routers/video.py``.

Fuentes:
    - Documentación de ffprobe (``-print_format``/``-of``, ``-show_format``,
      ``-show_streams``, ``-v error``): https://ffmpeg.org/ffprobe.html
    - Wiki de FFmpeg, "FFprobe Tips":
      https://trac.ffmpeg.org/wiki/FFprobeTips
    - ``avg_frame_rate`` vs ``r_frame_rate`` (``AVStream`` de libavformat):
      https://ffmpeg.org/doxygen/trunk/structAVStream.html
… (183 líneas más)
```

<details><summary>resultado</summary>

```text
File created successfully at: /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/services/video_info.py (file state is current in your context — no need to Read it back)
```

</details>

⏺ Now the Pydantic models:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> app/schemas.py <<'EOF'


# --- POST /video/info (S2, ex4) ----------------------------------------------
# Todo lo que viene de ffprobe puede faltar (p. ej. un MKV no guarda el
# bitrate de cada pista): por eso casi todos los campos son "X | None".

class ContainerInfoOut(BaseModel):
    """El contenedor (sección ``format`` de ffprobe)."""

    format_name: str | None = Field(
        description="Formato del contenedor según ffprobe (los demuxers "
                    "que lo leen, separados por comas).",
        examples=["mov,mp4,m4a,3gp,3g2,mj2"],
    )
    format_long_name: str | None = Field(description="Nombre largo del "
                                                     "formato.",
                                         examples=["QuickTime / MOV"])
    duration_s: float | None = Field(description="Duración en segundos.",
                                     examples=[20.011])
    size_bytes: int | None = Field(description="Tamaño del archivo en "
                                               "bytes.",
                                   examples=[2054511])
    bit_rate: int | None = Field(description="Bitrate total (todas las "
                                             "pistas + contenedor), en "
                                             "bits por segundo.",
                                 examples=[821366])
    nb_streams: int | None = Field(description="Número de pistas (vídeo, "
                                               "audio, subtítulos...).",
                                   examples=[2])


class VideoStreamInfoOut(BaseModel):
    """La primera pista de vídeo."""

    codec_name: str | None = Field(description="Codec de vídeo.",
                                   examples=["h264"])
    codec_long_name: str | None = Field(
        description="Nombre largo del codec.",
        examples=["H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10"],
    )
    profile: str | None = Field(description="Perfil del codec: qué "
                                            "herramientas de codificación "
                                            "usa.",
                                examples=["Constrained Baseline"])
    level: int | None = Field(
        description="Nivel tal cual lo da ffprobe (en H.264, el nivel x10: "
                    "13 = 1.3). Límites de resolución, fps y bitrate que "
                    "tiene que aguantar el decodificador.",
        examples=[13],
    )
    width: int | None = Field(description="Ancho en píxeles.",
                              examples=[320])
    height: int | None = Field(description="Alto en píxeles.",
                               examples=[180])
    fps: float | None = Field(description="Fotogramas por segundo medios "
                                          "(desde avg_frame_rate).",
                              examples=[24.0])
    pix_fmt: str | None = Field(description="Formato de píxel (espacio de "
                                            "color, submuestreo de croma y "
                                            "bits por muestra).",
                                examples=["yuv420p"])
    bit_rate: int | None = Field(description="Bitrate del vídeo, en bits "
                                             "por segundo.",
                                 examples=[656143])
    nb_frames: int | None = Field(description="Número de fotogramas.",
                                  examples=[480])


class AudioStreamInfoOut(BaseModel):
    """La primera pista de audio."""

    codec_name: str | None = Field(description="Codec de audio.",
                                   examples=["aac"])
    sample_rate: int | None = Field(description="Frecuencia de muestreo "
                                                "en Hz.",
                                    examples=[48000])
    channels: int | None = Field(description="Número de canales.",
                                 examples=[2])
    channel_layout: str | None = Field(description="Disposición de los "
                                                   "canales.",
                                       examples=["stereo"])
    bit_rate: int | None = Field(description="Bitrate del audio, en bits "
                                             "por segundo.",
                                 examples=[160874])


class VideoInfoOut(BaseModel):
    """Respuesta de ``POST /video/info``: resumen de ``ffprobe``."""

    container: ContainerInfoOut = Field(description="El contenedor.")
    video: VideoStreamInfoOut = Field(description="La primera pista de "
                                                  "vídeo.")
    audio: AudioStreamInfoOut | None = Field(description="La primera "
                                                         "pista de audio; "
                                                         "null si no hay.")
EOF
grep -n "Fuentes\|typing.Literal" app/schemas.py | head -3
```

<details><summary>resultado</summary>

```text
16:Fuentes:
30:    - ``typing.Literal`` (``winner_psnr`` / ``winner_ssim``, ejercicio 6):
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python3 - <<'EOF'
from pathlib import Path
p = Path("app/schemas.py"); s = p.read_text()
old = '''      https://docs.pydantic.dev/latest/api/standard_library_types/#typingliteral
"""'''
assert s.count(old) == 1
s = s.replace(old, '''      https://docs.pydantic.dev/latest/api/standard_library_types/#typingliteral
    - Campos opcionales (``X | None``, ``null`` en el JSON; S2, ex4):
      https://docs.pydantic.dev/latest/concepts/models/#required-fields
"""''')
p.write_text(s)

p = Path("app/routers/video.py"); s = p.read_text()
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:60]
    s = s.replace(old, new)
rep('''"""Router de vídeo (S2 – MPEG-4 Lab): ``POST /video/resize`` (ex2) y
``POST /video/chroma`` (ex3).
''', '''"""Router de vídeo (S2 – MPEG-4 Lab): ``POST /video/resize`` (ex2),
``POST /video/chroma`` (ex3) y ``POST /video/info`` (ex4).
''')
rep('''5. Si ffmpeg falla, no está instalado o el worker no responde -> 500.
''', '''5. Si ffmpeg falla, no está instalado o el worker no responde -> 500.

``/video/info`` no devuelve un vídeo sino un JSON (``VideoInfoOut``) con lo
que dice ffprobe (``services/video_info.py``). No usa ``check_video``: si
ffprobe no puede leer el archivo ya es un 400, y así es UNA sola llamada
al worker.
''')
rep('''from app.schemas import ChromaMode''', '''from app.schemas import ChromaMode, VideoInfoOut''')
rep('''from services.video_chroma import change_video_chroma
''', '''from services.video_chroma import change_video_chroma
from services.video_info import SinPistaDeVideoError, get_video_info
''')
s += '''

@router.post("/info", response_model=VideoInfoOut)
def info_video_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo a analizar (MP4, "
                                                 "MKV, MOV...).")],
) -> dict:
    """Lee el vídeo con ffprobe y devuelve sus datos principales en JSON.

    Contenedor (formato, duración, tamaño, bitrate total, número de
    pistas), la primera pista de vídeo (codec, profile, level, tamaño,
    fps, ``pix_fmt``, bitrate, fotogramas) y la primera de audio si hay
    (codec, frecuencia, canales, layout, bitrate). Lo que ffprobe no dé
    sale como ``null``.

    Args:
        file: Vídeo subido (como mucho 20 MB).

    Returns:
        dict: Los datos, con la forma de ``VideoInfoOut``.

    Raises:
        HTTPException: 400 si el archivo está vacío, ffprobe no lo puede
            leer o no tiene pista de vídeo; 500 si ffprobe no está
            instalado o el worker no responde.
    """
    datos = file.file.read()
    if not datos:
        raise HTTPException(status_code=400, detail="El archivo está vacío.")

    with ffmpeg_work_dir() as carpeta:
        # Nombre fijo y sin extensión: ffprobe detecta el formato mirando
        # el contenido, no el nombre que manda el cliente.
        entrada = carpeta / "entrada"
        entrada.write_bytes(datos)
        try:
            return get_video_info(entrada)
        except (FFmpegTimeoutError, FileNotFoundError) as error:
            # Culpa nuestra (worker parado o ffprobe sin instalar) -> 500.
            # FFmpegTimeoutError va ANTES porque es un FFmpegError.
            raise _error_500(error, "leer la información del vídeo")
        except FFmpegError:
            # ffprobe ha fallado leyendo el archivo -> culpa del archivo.
            raise HTTPException(
                status_code=400,
                detail="El archivo no es un vídeo válido o está corrupto.",
            )
        except SinPistaDeVideoError:
            raise HTTPException(
                status_code=400,
                detail="El archivo no tiene ninguna pista de vídeo.",
            )
'''
p.write_text(s)
EOF
sed -i '' 's|        detalle = "ffmpeg no está instalado en la máquina donde corre la API."|        detalle = "ffmpeg no está instalado en la máquina donde corre la API."|' app/routers/video.py; grep -n "Custom Response" app/routers/video.py
```

<details><summary>resultado</summary>

```text
44:    - Custom Response (``Response`` con ``media_type``):
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && grep -rn "no está instalado en la máquina" tests app | head
```

<details><summary>resultado</summary>

```text
app/routers/video.py:119:        detalle = "ffmpeg no está instalado en la máquina donde corre la API."
app/routers/image.py:172:                detail="ffmpeg no está instalado en la máquina donde corre "
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python3 - <<'EOF'
from pathlib import Path
p = Path("app/routers/video.py"); s = p.read_text()
old = '''        detalle = "ffmpeg no está instalado en la máquina donde corre la API."'''
new = '''        # (ffmpeg o, desde el ex4, ffprobe: van en el mismo paquete).
        detalle = ("ffmpeg/ffprobe no está instalado en la máquina donde "
                   "corre la API.")'''
assert s.count(old) == 1; s = s.replace(old, new)
old = '''    - Custom Response (``Response`` con ``media_type``):'''
new = '''    - Response Model (``response_model``, ex4):
      https://fastapi.tiangolo.com/tutorial/response-model/
    - Custom Response (``Response`` con ``media_type``):'''
assert s.count(old) == 1; s = s.replace(old, new)
p.write_text(s)
EOF
source .venv/bin/activate && flake8 app services && uvicorn app.main:app --port 8000 > /tmp/uv_ex4.log 2>&1 &
sleep 3; curl -s -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/info | python3 -m json.tool
```

<details><summary>resultado</summary>

```text
{
    "container": {
        "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
        "format_long_name": "QuickTime / MOV",
        "duration_s": 20.011,
        "size_bytes": 2054511,
        "bit_rate": 821366,
        "nb_streams": 2
    },
    "video": {
        "codec_name": "h264",
        "codec_long_name": "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10",
        "profile": "Constrained Baseline",
        "level": 13,
        "width": 320,
        "height": 180,
        "fps": 24.0,
        "pix_fmt": "yuv420p",
        "bit_rate": 656143,
        "nb_frames": 480
    },
    "audio": {
        "codec_name": "aac",
        "sample_rate": 48000,
        "channels": 2,
        "channel_layout": "stereo",
        "bit_rate": 160874
    }
}
```

</details>

⏺ Works. Commit service and endpoint, then write tests.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && git add services/video_info.py && git commit -q -m "feat(services): add video info with ffprobe JSON output

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git add app/schemas.py app/routers/video.py && git commit -q -m "feat(api): add POST /video/info

Returns container, first video stream and first audio stream data from
ffprobe as JSON (VideoInfoOut). Empty, unreadable or video-less files
give 400; worker timeout or missing ffprobe give 500.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -2
```

<details><summary>resultado</summary>

```text
849496c feat(api): add POST /video/info
c621a8f feat(services): add video info with ffprobe JSON output
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 30,75p tests/helpers.py && sed -n 60,140p tests/test_api_video_chroma.py
```

<details><summary>resultado</summary>

```text
    return buffer.getvalue()


# --- S2, ex2: vídeos sintéticos ---------------------------------------------
#
# Los tests NUNCA usan Big Buck Bunny: generan vídeos pequeños con las
# fuentes "lavfi" de ffmpeg (testsrc = carta de ajuste con un contador,
# sine = un pitido). Todo pasa por run_ffmpeg, así que funciona igual en
# local que dentro de "docker compose run api pytest" (allí la API no tiene
# ffmpeg y lo hace el worker, por eso las rutas salen de ffmpeg_work_dir).
# Fuentes:
#   - testsrc (fuentes de vídeo):
#     https://ffmpeg.org/ffmpeg-filters.html#Video-Sources
#   - sine: https://ffmpeg.org/ffmpeg-filters.html#sine
#   - lavfi: https://ffmpeg.org/ffmpeg-devices.html#lavfi


def generar_video(ancho: int = 64, alto: int = 48, segundos: int = 1,
                  audio: bool = True) -> bytes:
    """Genera un MP4 sintético (H.264 y, si ``audio``, AAC) y devuelve sus
    bytes.

    Args:
        ancho: Ancho en píxeles.
        alto: Alto en píxeles.
        segundos: Duración.
        audio: Si lleva una pista de audio (un seno de 440 Hz).

    Returns:
        Los bytes del MP4.
… (97 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat > tests/test_video_info.py <<'EOF'
"""Tests de services.video_info (S2, ex4: información de un vídeo).

- **Con la salida de ffprobe simulada**: ``summarize`` es una función pura
  y se prueba con JSON escritos a mano (el de ``media/bbb_20s.mp4``
  recortado, uno sin audio, uno de MKV sin bitrates...). ``probe`` se
  prueba parcheando ``subprocess.run`` para ver el comando exacto.
- **Con ffprobe de verdad** (skip si no está): vídeo sintético
  (``testsrc`` + ``sine``), nunca Big Buck Bunny.

Fuentes:
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - ``skipif`` + ``shutil.which``:
      https://docs.pytest.org/en/stable/how-to/skipping.html
    - ``pytest.approx``:
      https://docs.pytest.org/en/stable/reference/reference.html#pytest-approx
"""

import json
import shutil
import subprocess
from unittest import mock

import pytest

from services.ffmpeg_runner import FFmpegError
from services.video_info import (SinPistaDeVideoError, get_video_info, probe,
                                 summarize)
from tests.helpers import generar_video

SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"

hay_ffprobe = pytest.mark.skipif(shutil.which("ffprobe") is None,
                                 reason="ffprobe no está instalado")

# Lo que da ffprobe con media/bbb_20s.mp4 (recortado a lo que se usa).
# Fíjate en que casi todos los números son TEXTO.
FFPROBE_BBB = {
    "streams": [
        {"index": 0, "codec_name": "h264",
         "codec_long_name": "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10",
         "profile": "Constrained Baseline", "codec_type": "video",
         "width": 320, "height": 180, "pix_fmt": "yuv420p", "level": 13,
         "r_frame_rate": "24/1", "avg_frame_rate": "24/1",
         "duration": "20.000000", "bit_rate": "656143",
         "nb_frames": "480"},
        {"index": 1, "codec_name": "aac", "profile": "LC",
         "codec_type": "audio", "sample_fmt": "fltp",
         "sample_rate": "48000", "channels": 2,
         "channel_layout": "stereo", "r_frame_rate": "0/0",
         "avg_frame_rate": "0/0", "bit_rate": "160874",
         "nb_frames": "938"},
    ],
    "format": {"nb_streams": 2, "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
               "format_long_name": "QuickTime / MOV",
               "duration": "20.010667", "size": "2054511",
               "bit_rate": "821366"},
}


def _proceso(returncode: int, stdout: str = "",
             stderr: str = "") -> subprocess.CompletedProcess:
    """Resultado falso de subprocess.run."""
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout=stdout, stderr=stderr)


# --- summarize (sin ffprobe) -------------------------------------------------

def test_summarize_bbb():
    """Los textos de ffprobe se convierten a int/float y cada campo sale
    de donde toca."""
    assert summarize(FFPROBE_BBB) == {
        "container": {
            "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
            "format_long_name": "QuickTime / MOV",
            "duration_s": 20.011,
            "size_bytes": 2054511,
            "bit_rate": 821366,
            "nb_streams": 2,
        },
        "video": {
            "codec_name": "h264",
            "codec_long_name": "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10",
            "profile": "Constrained Baseline",
            "level": 13,
            "width": 320,
            "height": 180,
            "fps": 24.0,
            "pix_fmt": "yuv420p",
            "bit_rate": 656143,
            "nb_frames": 480,
        },
        "audio": {
            "codec_name": "aac",
            "sample_rate": 48000,
            "channels": 2,
            "channel_layout": "stereo",
            "bit_rate": 160874,
        },
    }


@pytest.mark.parametrize("fraccion, fps", [
    ("24/1", 24.0),
    ("30000/1001", 29.97),
    ("24000/1001", 23.976),
    ("25/2", 12.5),
    ("0/0", None),          # ffprobe no lo sabe
    ("0/1", None),
    ("N/A", None),
    (None, None),
])
def test_fps_desde_avg_frame_rate(fraccion, fps):
    """fps = la fracción avg_frame_rate en decimal (3 decimales)."""
    datos = {"streams": [{"codec_type": "video",
                          "avg_frame_rate": fraccion,
                          "r_frame_rate": "50/1"}],
             "format": {}}
    assert summarize(datos)["video"]["fps"] == fps


def test_campos_que_faltan_son_none():
    """Un MKV no guarda bitrate ni nb_frames por pista; level -99 =
    desconocido; "N/A" = no lo sabe. Todo eso -> None, sin errores."""
    datos = {
        "streams": [{"codec_type": "video", "codec_name": "vp9",
                     "width": 64, "height": 48, "level": -99,
                     "avg_frame_rate": "10/1", "bit_rate": "N/A"},
                    {"codec_type": "audio", "codec_name": "opus",
                     "sample_rate": "48000", "channels": 1}],
        "format": {"format_name": "matroska,webm", "duration": "1.000000"},
    }
    info = summarize(datos)
    assert info["video"]["level"] is None
    assert info["video"]["profile"] is None
    assert info["video"]["pix_fmt"] is None
    assert info["video"]["bit_rate"] is None
    assert info["video"]["nb_frames"] is None
    assert info["audio"]["bit_rate"] is None
    assert info["audio"]["channel_layout"] is None
    assert info["container"]["size_bytes"] is None
    assert info["container"]["bit_rate"] is None
    # nb_streams no viene en "format": se cuentan las pistas.
    assert info["container"]["nb_streams"] == 2


def test_sin_audio_audio_es_none():
    """Sin pista de audio -> "audio": None."""
    datos = {"streams": [FFPROBE_BBB["streams"][0]],
             "format": FFPROBE_BBB["format"]}
    assert summarize(datos)["audio"] is None


def test_usa_la_primera_pista_de_cada_tipo():
    """Con dos pistas de vídeo y dos de audio, se usa la primera."""
    datos = {"streams": [
        {"codec_type": "audio", "codec_name": "aac"},
        {"codec_type": "video", "codec_name": "h264"},
        {"codec_type": "subtitle", "codec_name": "mov_text"},
        {"codec_type": "video", "codec_name": "mjpeg"},
        {"codec_type": "audio", "codec_name": "mp3"},
    ], "format": {}}
    info = summarize(datos)
    assert info["video"]["codec_name"] == "h264"
    assert info["audio"]["codec_name"] == "aac"


@pytest.mark.parametrize("datos", [
    {"streams": [{"codec_type": "audio", "codec_name": "pcm_s16le"}],
     "format": {"format_name": "wav"}},
    {"streams": [], "format": {}},
    {},
], ids=["solo-audio", "sin-pistas", "vacio"])
def test_sin_pista_de_video(datos):
    """Sin pista de vídeo -> SinPistaDeVideoError (el router da 400)."""
    with pytest.raises(SinPistaDeVideoError, match="pista de vídeo"):
        summarize(datos)


def test_sin_pista_de_video_es_value_error():
    """Es un ValueError (el archivo no vale para este endpoint)."""
    assert issubclass(SinPistaDeVideoError, ValueError)


def test_duracion_infinita_o_nan_es_none():
    """NaN/inf no se pueden poner en JSON -> None."""
    for valor in ["nan", "inf"]:
        datos = {"streams": [{"codec_type": "video"}],
                 "format": {"duration": valor}}
        assert summarize(datos)["container"]["duration_s"] is None


# --- probe (comando, sin ffprobe) --------------------------------------------

@mock.patch(SUBPROCESS_RUN,
            return_value=_proceso(0, stdout=json.dumps(FFPROBE_BBB)))
def test_probe_comando_y_json(mock_run, tmp_path):
    """Ejecuta ffprobe con -v error -print_format json -show_format
    -show_streams y devuelve el JSON como dict."""
    entrada = tmp_path / "entrada"
    assert probe(entrada) == FFPROBE_BBB
    assert mock_run.call_args.args[0] == [
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(entrada),
    ]


@mock.patch(SUBPROCESS_RUN,
            return_value=_proceso(0, stdout=json.dumps(FFPROBE_BBB)))
def test_get_video_info_con_salida_simulada(mock_run, tmp_path):
    """get_video_info = probe + summarize."""
    info = get_video_info(tmp_path / "entrada")
    assert info == summarize(FFPROBE_BBB)


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(
    1, stderr="entrada: Invalid data found when processing input"))
def test_probe_archivo_ilegible(mock_run, tmp_path):
    """ffprobe falla -> FFmpegError (el router da 400)."""
    with pytest.raises(FFmpegError, match="ffprobe falló"):
        get_video_info(tmp_path / "entrada")


# --- Con ffprobe de verdad ---------------------------------------------------

@hay_ffprobe
def test_real_video_sintetico(tmp_path):
    """MP4 sintético de 64x48, 2 s, 10 fps con audio: ffprobe de verdad."""
    entrada = tmp_path / "entrada"
    entrada.write_bytes(generar_video(64, 48, segundos=2, audio=True))
    info = get_video_info(entrada)

    assert "mp4" in info["container"]["format_name"]
    assert info["container"]["duration_s"] == pytest.approx(2, abs=0.1)
    assert info["container"]["size_bytes"] == entrada.stat().st_size
    assert info["container"]["nb_streams"] == 2

    video = info["video"]
    assert video["codec_name"] == "h264"
    assert (video["width"], video["height"]) == (64, 48)
    assert video["fps"] == 10.0
    assert video["pix_fmt"] == "yuv420p"
    assert video["nb_frames"] == 20
    assert video["profile"] == "High"      # libx264 + yuv420p
    assert isinstance(video["level"], int)
    assert video["bit_rate"] > 0

    audio = info["audio"]
    assert audio["codec_name"] == "aac"
    assert audio["channels"] == 1           # sine = mono
    assert audio["sample_rate"] == 44100    # frecuencia por defecto de sine


@hay_ffprobe
def test_real_sin_audio(tmp_path):
    """Sin audio -> audio None y una sola pista."""
    entrada = tmp_path / "entrada"
    entrada.write_bytes(generar_video(32, 24, audio=False))
    info = get_video_info(entrada)
    assert info["audio"] is None
    assert info["container"]["nb_streams"] == 1


@hay_ffprobe
def test_real_archivo_que_no_es_video(tmp_path):
    """Texto -> ffprobe falla -> FFmpegError."""
    entrada = tmp_path / "entrada"
    entrada.write_bytes(b"esto no es un video")
    with pytest.raises(FFmpegError, match="ffprobe falló"):
        get_video_info(entrada)
EOF
cat > tests/test_api_video_info.py <<'EOF'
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
    """POST /video/info con un archivo."""
    return client.post(URL, files={"file": (nombre, contenido, "video/mp4")})


# --- Con ffprobe de verdad ---------------------------------------------------

def test_info_de_un_video_con_audio(client, ffmpeg_de_verdad):
    """JSON con contenedor, vídeo y audio de un MP4 sintético."""
    mp4 = generar_video(64, 48, segundos=1, audio=True)
    r = _subir(client, mp4)
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/json"
    info = r.json()
    assert set(info) == {"container", "video", "audio"}
    assert info["container"]["size_bytes"] == len(mp4)
    assert info["container"]["nb_streams"] == 2
    assert info["video"]["codec_name"] == "h264"
    assert (info["video"]["width"], info["video"]["height"]) == (64, 48)
    assert info["video"]["fps"] == 10.0
    assert info["video"]["pix_fmt"] == "yuv420p"
    assert info["video"]["nb_frames"] == 10
    assert info["audio"]["codec_name"] == "aac"


def test_info_sin_audio(client, ffmpeg_de_verdad):
    """Sin audio en el vídeo -> "audio": null."""
    r = _subir(client, generar_video(32, 24, audio=False))
    assert r.status_code == 200
    assert r.json()["audio"] is None


@pytest.mark.parametrize("contenido", [b"esto no es un video",
                                       b"\x00" * 1000],
                         ids=["texto", "ceros"])
def test_archivo_que_no_es_video_da_400(client, ffmpeg_de_verdad,
                                        contenido):
    """ffprobe no lo puede leer -> 400 (culpa del cliente)."""
    r = _subir(client, contenido, nombre="x.txt")
    assert r.status_code == 400
    assert "no es un vídeo" in r.json()["detail"]


# --- Sin ffmpeg (validación y errores) ---------------------------------------

def test_archivo_vacio_da_400(client):
    """Vacío -> 400 antes de llamar a ffprobe."""
    r = _subir(client, b"")
    assert r.status_code == 400
    assert "vacío" in r.json()["detail"]


def test_falta_el_archivo_da_422(client):
    """Sin ``file`` -> 422 de FastAPI."""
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


def test_la_entrada_tiene_nombre_fijo(client, monkeypatch):
    """El service recibe "entrada" (nunca el nombre del cliente) con los
    bytes subidos, y la respuesta sigue el response_model (los campos que
    faltan salen como null)."""
    vistos = []

    def info_falsa(entrada):
        vistos.append((entrada.name, entrada.read_bytes()))
        return {"container": {"format_name": None, "format_long_name": None,
                              "duration_s": None, "size_bytes": 5,
                              "bit_rate": None, "nb_streams": 1},
                "video": {"codec_name": "h264", "codec_long_name": None,
                          "profile": None, "level": None, "width": 2,
                          "height": 2, "fps": None, "pix_fmt": None,
                          "bit_rate": None, "nb_frames": None},
                "audio": None}

    monkeypatch.setattr("app.routers.video.get_video_info", info_falsa)
    r = _subir(client, b"video", nombre="../../etc/passwd")
    assert r.status_code == 200
    assert vistos == [("entrada", b"video")]
    assert r.json()["video"]["fps"] is None
    assert r.json()["audio"] is None


def test_aparece_en_openapi(client):
    """El endpoint sale en /openapi.json con su response_model."""
    esquema = client.get("/openapi.json").json()
    respuesta = esquema["paths"][URL]["post"]["responses"]["200"]
    ref = respuesta["content"]["application/json"]["schema"]["$ref"]
    assert ref.endswith("/VideoInfoOut")
EOF
source .venv/bin/activate && python -m pytest tests/test_video_info.py tests/test_api_video_info.py --no-cov -q 2>&1 | tail -15
```

<details><summary>resultado</summary>

```text
...................................                                      [100%]
35 passed in 0.39s
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && python -m pytest -v 2>&1 | grep -E "passed|failed|TOTAL|video_info|ffmpeg_runner.py|Required" | tail -8; flake8 app services tests && echo flake8-ok
```

<details><summary>resultado</summary>

```text
tests/test_video_info.py::test_real_video_sintetico PASSED               [ 94%]
tests/test_video_info.py::test_real_sin_audio PASSED                     [ 94%]
tests/test_video_info.py::test_real_archivo_que_no_es_video PASSED       [ 95%]
services/ffmpeg_runner.py     125      2    98%   413-415
services/video_info.py         54      0   100%
TOTAL                         870      5    99%
Required test coverage of 70% reached. Total coverage: 99.43%
======================== 436 passed, 1 skipped in 8.82s ========================
flake8-ok
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && git add tests/test_video_info.py tests/test_api_video_info.py && git commit -q -m "test: add video info service and endpoint tests

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1; grep -n "lines 413" /dev/null; sed -n 405,416p services/ffmpeg_runner.py
```

<details><summary>resultado</summary>

```text
dd62f3c test: add video info service and endpoint tests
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
```

</details>

⏺ Tests committed. Now the real curls in local (uvicorn is still running from before, but it was started before the final code — restart it).

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && pkill -f "uvicorn app.main:app --port 8000"; sleep 1; source .venv/bin/activate && (uvicorn app.main:app --port 8000 > /tmp/uv_ex4.log 2>&1 &); sleep 3
echo '$ curl -s -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/info'
curl -s -w '\nHTTP %{http_code}, %{time_total} s\n' -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/info | tee media/ex4_info_local.json
: > media/vacio.mp4
for f in no_video.txt vacio.mp4 solo_audio.wav bbb.mp4; do echo "\$ curl -s -F \"file=@media/$f\" http://localhost:8000/video/info"; curl -s -w '\nHTTP %{http_code}\n' -F "file=@media/$f" http://localhost:8000/video/info; done
echo '$ curl -s -X POST http://localhost:8000/video/info'; curl -s -w '\nHTTP %{http_code}\n' -X POST http://localhost:8000/video/info
pkill -f "uvicorn app.main:app --port 8000"; echo uvicorn parado
```

<details><summary>resultado</summary>

```text
$ curl -s -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/info
{"container":{"format_name":"mov,mp4,m4a,3gp,3g2,mj2","format_long_name":"QuickTime / MOV","duration_s":20.011,"size_bytes":2054511,"bit_rate":821366,"nb_streams":2},"video":{"codec_name":"h264","codec_long_name":"H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10","profile":"Constrained Baseline","level":13,"width":320,"height":180,"fps":24.0,"pix_fmt":"yuv420p","bit_rate":656143,"nb_frames":480},"audio":{"codec_name":"aac","sample_rate":48000,"channels":2,"channel_layout":"stereo","bit_rate":160874}}
HTTP 200, 0.056009 s
$ curl -s -F "file=@media/no_video.txt" http://localhost:8000/video/info
{"detail":"El archivo no es un vídeo válido o está corrupto."}
HTTP 400
$ curl -s -F "file=@media/vacio.mp4" http://localhost:8000/video/info
{"detail":"El archivo está vacío."}
HTTP 400
$ curl -s -F "file=@media/solo_audio.wav" http://localhost:8000/video/info
{"detail":"El archivo no tiene ninguna pista de vídeo."}
HTTP 400
$ curl -s -F "file=@media/bbb.mp4" http://localhost:8000/video/info
{"detail": "El archivo es demasiado grande (máximo 20 MB)."}
HTTP 413
$ curl -s -X POST http://localhost:8000/video/info
{"detail":[{"type":"missing","loc":["body","file"],"msg":"Field required","input":null}]}
HTTP 422
uvicorn parado
```

</details>

⏺ Local works. Now Docker:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && docker compose up --build -d 2>&1 | tail -3 && sleep 6 && docker compose ps --format '{{.Name}} {{.Status}}'
```

<details><summary>resultado</summary>

```text
 Container practice1-ffmpeg-1 Started 
 Container practice1-api-1 Starting 
 Container practice1-api-1 Started 
practice1-api-1 Up 6 seconds (healthy)
practice1-ffmpeg-1 Up 6 seconds
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && echo '$ curl -s -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/info'
curl -s -w '\nHTTP %{http_code}, %{time_total} s\n' -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/info | tee media/ex4_info_docker.json
for f in bbb_20s_chroma_444.mp4 no_video.txt vacio.mp4 solo_audio.wav bbb.mp4; do echo "\$ curl -s -F \"file=@media/$f\" http://localhost:8000/video/info"; curl -s -w '\nHTTP %{http_code}\n' -F "file=@media/$f" http://localhost:8000/video/info; done
echo '$ docker compose logs ffmpeg | tail -8'; docker compose logs ffmpeg | tail -8
echo '$ docker compose exec api ls -A /data/jobs'; docker compose exec api ls -A /data/jobs; echo "(vacía)"
```

<details><summary>resultado</summary>

```text
$ curl -s -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/info
{"container":{"format_name":"mov,mp4,m4a,3gp,3g2,mj2","format_long_name":"QuickTime / MOV","duration_s":20.011,"size_bytes":2054511,"bit_rate":821366,"nb_streams":2},"video":{"codec_name":"h264","codec_long_name":"H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10","profile":"Constrained Baseline","level":13,"width":320,"height":180,"fps":24.0,"pix_fmt":"yuv420p","bit_rate":656143,"nb_frames":480},"audio":{"codec_name":"aac","sample_rate":48000,"channels":2,"channel_layout":"stereo","bit_rate":160874}}
HTTP 200, 0.254645 s
$ curl -s -F "file=@media/bbb_20s_chroma_444.mp4" http://localhost:8000/video/info
{"container":{"format_name":"mov,mp4,m4a,3gp,3g2,mj2","format_long_name":"QuickTime / MOV","duration_s":20.011,"size_bytes":757895,"bit_rate":302996,"nb_streams":2},"video":{"codec_name":"h264","codec_long_name":"H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10","profile":"High 4:4:4 Predictive","level":12,"width":320,"height":180,"fps":24.0,"pix_fmt":"yuv444p","bit_rate":169208,"nb_frames":480},"audio":{"codec_name":"aac","sample_rate":48000,"channels":2,"channel_layout":"stereo","bit_rate":128098}}
HTTP 200
$ curl -s -F "file=@media/no_video.txt" http://localhost:8000/video/info
{"detail":"El archivo no es un vídeo válido o está corrupto."}
HTTP 400
$ curl -s -F "file=@media/vacio.mp4" http://localhost:8000/video/info
{"detail":"El archivo está vacío."}
HTTP 400
$ curl -s -F "file=@media/solo_audio.wav" http://localhost:8000/video/info
{"detail":"El archivo no tiene ninguna pista de vídeo."}
HTTP 400
$ curl -s -F "file=@media/bbb.mp4" http://localhost:8000/video/info
{"detail": "El archivo es demasiado grande (máximo 20 MB)."}
HTTP 413
$ docker compose logs ffmpeg | tail -8
ffmpeg-1  | 2026-12-21T16:09:11Z [worker] 03deb9cf73f74f37ad60f2f3eea14f8b empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T16:09:11Z [worker] 03deb9cf73f74f37ad60f2f3eea14f8b termina código=0
ffmpeg-1  | 2026-12-21T16:09:11Z [worker] 6fbe8be1a4ac4677aea4db9ee7135b63 empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T16:09:11Z [worker] 6fbe8be1a4ac4677aea4db9ee7135b63 termina código=0
ffmpeg-1  | 2026-12-21T16:09:12Z [worker] 5d70d46a13614cb7b270b556f0146592 empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T16:09:12Z [worker] 5d70d46a13614cb7b270b556f0146592 termina código=1
ffmpeg-1  | 2026-12-21T16:09:12Z [worker] 234d64a2d5494c4c97161366a395de22 empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T16:09:12Z [worker] 234d64a2d5494c4c97161366a395de22 termina código=0
$ docker compose exec api ls -A /data/jobs
(vacía)
```

</details>

⏺ ffprobe goes through the worker. I also check that ffmpeg jobs still work in the new worker, and run the tests inside Docker:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && echo '$ curl -s -o media/ex4_resize_check.mp4 -F "file=@media/bbb_20s.mp4" -F width=160 -F height=90 http://localhost:8000/video/resize'; curl -s -o media/ex4_resize_check.mp4 -w 'HTTP %{http_code}, %{size_download} bytes\n' -F "file=@media/bbb_20s.mp4" -F width=160 -F height=90 http://localhost:8000/video/resize; docker compose logs ffmpeg | tail -4; echo '$ docker compose run --rm api pytest'; docker compose run --rm api pytest -q 2>&1 | grep -E "passed|failed|coverage" | tail -3
```

<details><summary>resultado</summary>

```text
$ curl -s -o media/ex4_resize_check.mp4 -F "file=@media/bbb_20s.mp4" -F width=160 -F height=90 http://localhost:8000/video/resize
HTTP 200, 451846 bytes
ffmpeg-1  | 2026-12-21T16:09:17Z [worker] d1e827d6a1134e79a57d7303bcce536f empieza ffmpeg (11 argumentos)
ffmpeg-1  | 2026-12-21T16:09:17Z [worker] d1e827d6a1134e79a57d7303bcce536f termina código=0
ffmpeg-1  | 2026-12-21T16:09:17Z [worker] 44f7ee25a80a4035b646ca56918d7133 empieza ffmpeg (16 argumentos)
ffmpeg-1  | 2026-12-21T16:09:18Z [worker] 44f7ee25a80a4035b646ca56918d7133 termina código=0
$ docker compose run --rm api pytest
_______________ coverage: platform linux, python 3.13.18-final-0 _______________
Required test coverage of 70% reached. Total coverage: 99.43%
399 passed, 38 skipped in 37.74s
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && docker compose down 2>&1 | tail -2
```

<details><summary>resultado</summary>

```text
 Network practice1_default Removing 
 Network practice1_default Removed
```

</details>

⏺ Docker verified and stopped. Now the documentation: README, `S2_RESULTS.md`, `PROMPTS.md`.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python3 - <<'EOF'
from pathlib import Path
p = Path("README.md"); s = p.read_text()
anchor = [l for l in s.splitlines() if l.startswith("| `POST /video/chroma`")][0]
s = s.replace(anchor, anchor + "\n| `POST /video/info` | Lee un vídeo con ffprobe y devuelve sus datos principales: contenedor, duración, tamaño, bitrate; codec, profile, level, tamaño, fps, `pix_fmt` y fotogramas del vídeo; codec, frecuencia, canales y bitrate del audio (lo que ffprobe no dé sale `null`) | vídeo (máx. 20 MB) | JSON |", 1)
p.write_text(s)
p = Path("docker-compose.yml"); s = p.read_text()
old = "#   /data/jobs/<id>.done  / <id>.err   resultado (worker)\n"
assert s.count(old) == 1
s = s.replace(old, old + "#   /data/jobs/<id>.probe / <id>.out   S2 ex4: lo mismo con ffprobe; su\n#                         stdout (JSON) en .out (worker)\n")
p.write_text(s)
EOF
grep -n "video/info" README.md; grep -n "README\|curl" README.md | grep -n "video/chroma" | head
```

<details><summary>resultado</summary>

```text
24:| `POST /video/info` | Lee un vídeo con ffprobe y devuelve sus datos principales: contenedor, duración, tamaño, bitrate; codec, profile, level, tamaño, fps, `pix_fmt` y fotogramas del vídeo; codec, frecuencia, canales y bitrate del audio (lo que ffprobe no dé sale `null`) | vídeo (máx. 20 MB) | JSON |
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && git add README.md docker-compose.yml && git commit -q -m "docs: add POST /video/info to README and .probe jobs to compose notes

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1
```

<details><summary>resultado</summary>

```text
507109d docs: add POST /video/info to README and .probe jobs to compose notes
```

</details>

⏺ Now `S2_RESULTS.md`:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> S2_RESULTS.md <<'EOF'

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

(Misma respuesta en local y en Docker.)

```json
{
    "container": {
        "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
        "format_long_name": "QuickTime / MOV",
        "duration_s": 20.011,
        "size_bytes": 2054511,
        "bit_rate": 821366,
        "nb_streams": 2
    },
    "video": {
        "codec_name": "h264",
        "codec_long_name": "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10",
        "profile": "Constrained Baseline",
        "level": 13,
        "width": 320,
        "height": 180,
        "fps": 24.0,
        "pix_fmt": "yuv420p",
        "bit_rate": 656143,
        "nb_frames": 480
    },
    "audio": {
        "codec_name": "aac",
        "sample_rate": 48000,
        "channels": 2,
        "channel_layout": "stereo",
        "bit_rate": 160874
    }
}
```

### Qué es cada campo

Contenedor (`format` de ffprobe):

- `format_name`: el **contenedor** (la "caja" que guarda las pistas, no
  cómo están comprimidas). ffprobe da la lista de formatos que entiende el
  mismo demuxer: MP4, MOV, 3GP... son todos de la familia ISO BMFF.
- `format_long_name`: el nombre largo del demuxer ("QuickTime / MOV").
- `duration_s`: duración total en segundos. 20,011 y no 20,000 porque el
  audio dura un poco más que el vídeo (20,0107 s): AAC trabaja en tramas
  de 1024 muestras y la última se rellena.
- `size_bytes`: tamaño del archivo (2 054 511 B = los 2 MB del recorte).
- `bit_rate`: bitrate **total** = tamaño x 8 / duración = 821 kb/s.
  Incluye vídeo + audio + cabeceras del contenedor (656 + 161 = 817 kb/s;
  el resto, ~4 kb/s, son las cajas del MP4).
- `nb_streams`: número de pistas (1 vídeo + 1 audio).

Vídeo (primera pista con `codec_type == "video"`):

- `codec_name` / `codec_long_name`: **H.264** = AVC = MPEG-4 Part 10, el
  códec de vídeo del estándar MPEG-4 (el "MPEG-4 Lab" del seminario).
- `profile`: **Constrained Baseline**. El perfil dice qué herramientas de
  codificación puede usar el encoder (y tiene que soportar el decoder).
  Baseline = solo fotogramas I y P (sin B), CAVLC en vez de CABAC, sin
  entrelazado; "Constrained" quita además FMO/ASO. Es el perfil más simple
  y compatible (móviles antiguos, videoconferencia). Main añade B-frames y
  CABAC; High añade la transformada 8x8 y matrices de cuantización; High
  4:2:2 / High 4:4:4 Predictive permiten más croma (ver ex3: el 4:4:4 sale
  `High 4:4:4 Predictive`, abajo).
- `level`: **13 = nivel 1.3** (ffprobe da el nivel x10). El nivel limita
  lo que el decoder tiene que aguantar: macrobloques por segundo, tamaño
  del fotograma y bitrate máximo. Nivel 1.3: hasta 11 880 MB/s y 768 kb/s
  (Baseline). Aquí: 320x180 = 20x12 = 240 MB (180 se redondea a 192 =
  12 MB de 16 píxeles) x 24 fps = 5 760 MB/s, y 656 kb/s < 768: cabe.
- `width` x `height`: 320 x 180 píxeles (16:9).
- `fps`: 24,0, calculado desde `avg_frame_rate` = "24/1" (fotogramas
  medios por segundo). Con NTSC saldría 23,976 (24000/1001).
- `pix_fmt`: **yuv420p** = Y'CbCr, submuestreo de croma **4:2:0** (Cb y
  Cr a mitad de ancho y de alto), 8 bits por muestra, "p" = planar (los
  tres planos por separado). Es lo que exige Baseline.
- `bit_rate`: bitrate de la pista de vídeo: 656 kb/s.
- `nb_frames`: 480 fotogramas = 20 s x 24 fps.

Audio (primera pista con `codec_type == "audio"`):

- `codec_name`: **AAC** (Advanced Audio Coding, perfil LC), el códec de
  audio de MPEG-4.
- `sample_rate`: 48 000 Hz (muestras por segundo y canal).
- `channels` / `channel_layout`: 2 canales, `stereo` (izquierdo y
  derecho).
- `bit_rate`: 161 kb/s.

Lo que ffprobe no da sale `null` (p. ej. un MKV no guarda `bit_rate` ni
`nb_frames` por pista; un vídeo sin audio da `"audio": null`).

### Comparación: la salida 4:4:4 del ex3

```text
$ curl -s -F "file=@media/bbb_20s_chroma_444.mp4" http://localhost:8000/video/info
"profile":"High 4:4:4 Predictive","level":12,"pix_fmt":"yuv444p","bit_rate":169208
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
EOF
echo ok
```

<details><summary>resultado</summary>

```text
ok
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python3 -c "print(2054511*8/20.010667, 320//16*((180+15)//16)*24)" && git add S2_RESULTS.md && git commit -q -m "docs: add ex4 video info example JSON and field notes

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1 && tail -3 PROMPTS.md
```

<details><summary>resultado</summary>

```text
821366.32427095 5760
0ebe035 docs: add ex4 video info example JSON and field notes

$ docker compose down
```
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> PROMPTS.md <<'EOF'

## Ejercicio 4 – Información de un vídeo

### Prompt

<!-- PROMPT_EX4 -->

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
- **`CLAUDE.md`**: el punto abierto de ffprobe pasa a "resuelto", con un
  ejemplo de uso de `run_ffprobe`.
- **`services/video_info.py`**: `probe` (ffprobe con `-v error
  -print_format json -show_format -show_streams` → dict), `summarize`
  (función pura: JSON de ffprobe → resumen, textos a int/float, lo que
  falte → `None`, fps desde `avg_frame_rate` con `Fraction`) y
  `get_video_info`. `SinPistaDeVideoError` si no hay vídeo.
- **`POST /video/info`** en `app/routers/video.py` con
  `response_model=VideoInfoOut` (modelos nuevos en `app/schemas.py`:
  `ContainerInfoOut`, `VideoStreamInfoOut`, `AudioStreamInfoOut`).
- **Tests**: 10 nuevos en `tests/test_ffmpeg_runner.py` (el worker falso
  entiende `.probe`), `tests/test_video_info.py` (19) y
  `tests/test_api_video_info.py` (12).
- **Docs**: fila en el README, nota en `docker-compose.yml`, sección del
  ex4 en `S2_RESULTS.md` con el JSON real y la explicación de cada campo.

### Decisiones

- **El programa lo elige la extensión, no el contenido.** `.job` → ffmpeg
  y `.probe` → ffprobe, como pedía el diseño. Así el formato del archivo
  de trabajo no cambia (sigue siendo un argumento por línea) y un
  trabajo no puede pedir otro programa.
- **`.out` se escribe en la cola, no en `/tmp`.** `mv` solo es atómico
  dentro del mismo sistema de archivos, y `/tmp` del worker es un tmpfs
  distinto del volumen. El stderr sí sigue en `/tmp` como antes.
- **Un fallo de ffprobe es un `FFmpegError`** (no una clase nueva): los
  routers ya saben qué hacer con él y el mensaje dice `ffprobe falló`.
  El 500 por `FileNotFoundError` de `/video/*` dice ahora "ffmpeg/ffprobe
  no está instalado".
- **`/video/info` no llama a `check_video`**: si ffprobe no puede leer el
  archivo ya es un 400, y así es una sola llamada al worker en vez de dos.
- **Archivo sin pista de vídeo (WAV, MP3) → 400** "no tiene ninguna pista
  de vídeo": el endpoint es de vídeo, y sin pista de vídeo no hay codec,
  fps, etc. que devolver. Si hay varias pistas de vídeo o de audio, se
  describe solo la primera de cada tipo.
- **`level` tal cual lo da ffprobe** (en H.264, nivel x10: `13` = 1.3), y
  `-99` (desconocido) → `null`. No se convierte a "1.3" porque la
  codificación del nivel cambia de un códec a otro (en HEVC es x30).
- **fps desde `avg_frame_rate`** (como pide el ejercicio), redondeado a 3
  decimales (23.976); `"0/0"` → `null`.
- **Campos extra pequeños**: `format_long_name` y `codec_long_name`, que
  ayudan a leer el JSON. No se ha añadido nada más.
- **JSON inválido de ffprobe**: no se trata aparte (no debería pasar con
  `-print_format json`); acabaría en un 500 genérico.
- **Límites**: no se tocan. ffprobe solo lee las cabeceras: tarda ~0,05 s
  en local y ~0,25 s por el worker con `bbb_20s.mp4`.
- **Sin captura**: la salida es un JSON, no una imagen; el JSON real está
  en `S2_RESULTS.md`.

### Qué tuve que arreglar a mano

### Cómo lo he verificado

```text
$ docker compose run --rm --entrypoint ffprobe ffmpeg -version
ffprobe version 8.1.4 Copyright (c) 2007-2026 the FFmpeg developers
built with gcc 15.2.0 (Alpine 15.2.0)
$ docker compose run --rm --entrypoint sh ffmpeg -c 'which ffprobe; apk info -W /usr/bin/ffprobe'
/usr/bin/ffprobe
/usr/bin/ffprobe is owned by ffmpeg-8.1.4-r0

# Worker real en el Mac contra una cola temporal (FFMPEG_JOBS_DIR=$T/jobs
# sh ffmpeg/worker.sh) y run_ffprobe/run_ffmpeg con FFMPEG_MODE=volume:
OK probe: mov,mp4,m4a,3gp,3g2,mj2 ['h264', 'aac']
ERR probe: ffprobe falló (código 1):
OK ffmpeg
[worker] d5a2ed7c... empieza ffprobe (7 argumentos)
[worker] d5a2ed7c... termina código=0
[worker] a313fce6... empieza ffprobe (4 argumentos)
[worker] a313fce6... termina código=1
[worker] 92e7ae26... empieza ffmpeg (11 argumentos)
[worker] 92e7ae26... termina código=0
(la cola queda vacía)

$ python -m pytest -v
services/ffmpeg_runner.py     125      2    98%   413-415
services/video_info.py         54      0   100%
TOTAL                         870      5    99%
Required test coverage of 70% reached. Total coverage: 99.43%
436 passed, 1 skipped in 8.82s

$ flake8 app services tests
(sin errores)

# --- En local (uvicorn, ffmpeg/ffprobe del Mac) ---
$ curl -s -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/info
{"container":{"format_name":"mov,mp4,m4a,3gp,3g2,mj2","format_long_name":"QuickTime / MOV","duration_s":20.011,"size_bytes":2054511,"bit_rate":821366,"nb_streams":2},"video":{"codec_name":"h264","codec_long_name":"H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10","profile":"Constrained Baseline","level":13,"width":320,"height":180,"fps":24.0,"pix_fmt":"yuv420p","bit_rate":656143,"nb_frames":480},"audio":{"codec_name":"aac","sample_rate":48000,"channels":2,"channel_layout":"stereo","bit_rate":160874}}
HTTP 200, 0.056009 s
$ curl -s -F "file=@media/no_video.txt" http://localhost:8000/video/info
{"detail":"El archivo no es un vídeo válido o está corrupto."}
HTTP 400
$ curl -s -F "file=@media/vacio.mp4" http://localhost:8000/video/info
{"detail":"El archivo está vacío."}
HTTP 400
$ curl -s -F "file=@media/solo_audio.wav" http://localhost:8000/video/info
{"detail":"El archivo no tiene ninguna pista de vídeo."}
HTTP 400
$ curl -s -F "file=@media/bbb.mp4" http://localhost:8000/video/info
{"detail": "El archivo es demasiado grande (máximo 20 MB)."}
HTTP 413
$ curl -s -X POST http://localhost:8000/video/info
{"detail":[{"type":"missing","loc":["body","file"],"msg":"Field required","input":null}]}
HTTP 422

# --- En Docker (docker compose up --build -d) ---
$ curl -s -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/info
(el mismo JSON que en local)
HTTP 200, 0.254645 s
$ curl -s -F "file=@media/bbb_20s_chroma_444.mp4" http://localhost:8000/video/info
{... "profile":"High 4:4:4 Predictive","level":12, ... "pix_fmt":"yuv444p","bit_rate":169208,"nb_frames":480}, ...}
HTTP 200
no_video.txt -> 400, vacio.mp4 -> 400, solo_audio.wav -> 400 (sin pista de vídeo), bbb.mp4 -> 413

$ docker compose logs ffmpeg | tail -8
ffmpeg-1  | 2026-12-21T16:09:11Z [worker] 03deb9cf73f74f37ad60f2f3eea14f8b empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T16:09:11Z [worker] 03deb9cf73f74f37ad60f2f3eea14f8b termina código=0
ffmpeg-1  | 2026-12-21T16:09:11Z [worker] 6fbe8be1a4ac4677aea4db9ee7135b63 empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T16:09:11Z [worker] 6fbe8be1a4ac4677aea4db9ee7135b63 termina código=0
ffmpeg-1  | 2026-12-21T16:09:12Z [worker] 5d70d46a13614cb7b270b556f0146592 empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T16:09:12Z [worker] 5d70d46a13614cb7b270b556f0146592 termina código=1
ffmpeg-1  | 2026-12-21T16:09:12Z [worker] 234d64a2d5494c4c97161366a395de22 empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T16:09:12Z [worker] 234d64a2d5494c4c97161366a395de22 termina código=0
(el código=1 es no_video.txt; el último, solo_audio.wav: ffprobe lo lee
 bien y es la API la que da 400 por no tener vídeo. Vacío y 413 no llegan
 al worker.)
$ docker compose exec api ls -A /data/jobs
(vacía: ni .probe ni .out sueltos)

# ffmpeg sigue funcionando con el worker nuevo:
$ curl -s -o media/ex4_resize_check.mp4 -F "file=@media/bbb_20s.mp4" -F width=160 -F height=90 http://localhost:8000/video/resize
HTTP 200, 451846 bytes
ffmpeg-1  | ... empieza ffmpeg (11 argumentos)  ... termina código=0
ffmpeg-1  | ... empieza ffmpeg (16 argumentos)  ... termina código=0

$ docker compose run --rm api pytest
Required test coverage of 70% reached. Total coverage: 99.43%
399 passed, 38 skipped in 37.74s
(skips: los tests que llaman a ffmpeg/ffprobe directamente en el
 contenedor de la API, que no los tiene; los del endpoint van por el
 worker)

$ docker compose down
```
EOF
git add PROMPTS.md && git commit -q -m "docs: add S2 ex4 section to PROMPTS.md

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -9 && git status --short
```

<details><summary>resultado</summary>

```text
6377b7d docs: add S2 ex4 section to PROMPTS.md
0ebe035 docs: add ex4 video info example JSON and field notes
507109d docs: add POST /video/info to README and .probe jobs to compose notes
dd62f3c test: add video info service and endpoint tests
849496c feat(api): add POST /video/info
c621a8f feat(services): add video info with ffprobe JSON output
7db4c9b docs: document run_ffprobe in CLAUDE.md
beb1ef1 feat(ffmpeg): run ffprobe jobs in the worker
8e71e16 feat(services): add run_ffprobe to the ffmpeg runner
?? .coverage
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && python -m pytest tests/test_video_info.py tests/test_api_video_info.py --co -q --no-cov | tail -1; python -m pytest tests/test_video_info.py --co -q --no-cov | tail -1
```

<details><summary>resultado</summary>

```text
35 tests collected in 0.01s
23 tests collected in 0.00s
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -i '' 's|  entiende `.probe`), `tests/test_video_info.py` (19) y|  entiende `.probe`), `tests/test_video_info.py` (23) y|' PROMPTS.md && git add PROMPTS.md && git commit -q -m "docs: fix ex4 test count in PROMPTS.md

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1
```

<details><summary>resultado</summary>

```text
f8b7570 docs: fix ex4 test count in PROMPTS.md
```

</details>

⏺ # Ejercicio 4 – Información de un vídeo (y ffprobe)

## 1. Qué he hecho

`POST /video/info` funciona en local y en Docker. Con `media/bbb_20s.mp4` devuelve un JSON con 21 datos del contenedor, del vídeo y del audio. ffprobe ahora pasa por el worker como cualquier trabajo de ffmpeg.

- **Tests:** `pytest` da 436 passed y 1 skipped (cobertura 99,43 %). `flake8` no da errores. `docker compose run --rm api pytest` da 399 passed y 38 skipped.
- **Docker:** las peticiones de ffprobe salen en el log del worker (`empieza ffprobe (7 argumentos)`) y la cola queda vacía. También he comprobado que `/video/resize` (ffmpeg) sigue funcionando con el worker nuevo.

**10 commits** en `Julio-Caballero`, sin push:

| Commit | Qué |
|---|---|
| `8e71e16 feat(services)` | `run_ffprobe` en el runner y sus 10 tests |
| `beb1ef1 feat(ffmpeg)` | el worker acepta trabajos `.probe` y deja el stdout en `.out` |
| `7db4c9b docs` | `CLAUDE.md`: el punto abierto de ffprobe queda resuelto |
| `c621a8f feat(services)` | `services/video_info.py` |
| `849496c feat(api)` | `POST /video/info` y sus modelos en `app/schemas.py` |
| `dd62f3c test` | 23 tests del service y 12 del endpoint |
| `507109d`, `0ebe035`, `6377b7d`, `f8b7570 docs` | README, nota en el compose, `S2_RESULTS.md` y `PROMPTS.md` |

No ha hecho falta tocar el Dockerfile de FFmpeg: el paquete `ffmpeg` de Alpine ya incluye `/usr/bin/ffprobe` (versión 8.1.4).

## 2. Lo que queda por revisar

- He cambiado el mensaje del 500 de todos los endpoints `/video/*` cuando falta el programa: ahora dice "ffmpeg/ffprobe no está instalado…". Esto toca un poco el ex2 y el ex3.
- Un archivo sin pista de vídeo (por ejemplo un WAV) da **400**. El enunciado no lo decía; está apuntado en *Decisiones*.
- `level` se devuelve tal como lo da ffprobe (`13` significa nivel 1.3), no como texto "1.3". El motivo es que cada códec lo escribe de otra forma (en HEVC va multiplicado por 30).
- Si ffprobe devolviera algo que no es JSON, sale un 500 genérico. Con `-print_format json` no debería pasar.
- No hay captura de pantalla porque la salida es un JSON. El JSON real está en `S2_RESULTS.md`.
- `### Qué tuve que arreglar a mano` está vacío para que lo rellenes tú.

## 3. EXPLÍCAMELO TODO

**ffprobe frente a ffmpeg.** ffmpeg transforma: decodifica, filtra y vuelve a codificar. ffprobe solo **lee** el archivo (las cabeceras del contenedor y los parámetros de cada pista) y lo describe sin decodificar el vídeo entero. Por eso tarda unos 0,05 s, frente a los segundos que tarda cualquier recodificación.

**El comando:** `ffprobe -v error -print_format json -show_format -show_streams entrada`
- **`-v error`:** por stderr solo salen errores. Así stdout lleva solo el JSON y no se mezcla con el banner.
- **`-print_format json`** (también se escribe `-of json`): la salida va en JSON, que se puede leer con `json.loads`. Hay otros formatos (`default`, `csv`, `flat`…).
- **`-show_format`:** añade la sección `format`, es decir, el **contenedor**: duración, tamaño, bitrate total y número de pistas.
- **`-show_streams`:** añade la lista `streams`, una entrada por pista: codec, profile, level, `pix_fmt`, `avg_frame_rate`, etc.
- **Ojo:** ffprobe escribe muchos números como texto (`"bit_rate": "656143"`) y omite lo que no sabe. Por eso `summarize` los convierte a número y pone `null` en lo que falta.

**Contenedor frente a códec (la idea clave).** El MP4 (ISO BMFF, `mov,mp4,…`) es la *caja*: guarda las pistas, el índice de tiempos y los metadatos. Dentro hay dos flujos comprimidos con **códecs** de MPEG-4: H.264/AVC (MPEG-4 Part 10) para el vídeo y AAC para el audio. El mismo H.264 podría ir dentro de un MKV o de un TS. Por eso hay un `bit_rate` del contenedor (821 kb/s, todo junto) y otro por pista (656 de vídeo + 161 de audio). La diferencia, unos 4 kb/s, son las cabeceras del MP4.

**Profile.** Dice qué herramientas de codificación usa el encoder y, por tanto, cuáles tiene que saber usar el decoder.
- **Constrained Baseline**, el de BBB: solo fotogramas I y P (sin B, así que no hay predicción bidireccional), entropía CAVLC (no CABAC) y sin entrelazado. Es el más simple y el más compatible.
- **Main** añade fotogramas B y CABAC (entre un 10 y un 15 % menos de bits).
- **High** añade la transformada 8×8 adaptativa y matrices de cuantización propias.
- **High 4:2:2** y **High 4:4:4 Predictive** permiten más croma. Por eso la salida 4:4:4 del ex3 aparece como `High 4:4:4 Predictive`.

**Level.** El perfil dice *qué herramientas* se usan; el nivel dice *cuánta carga* tiene que aguantar el decoder: macrobloques por segundo, tamaño del fotograma y bitrate máximo. Con BBB:
- La imagen ocupa 20×12 = 240 macrobloques. Los 180 píxeles de alto se redondean a 192, que es múltiplo de 16.
- Por segundo son 240 × 24 = 5 760 MB/s, y el bitrate es de 656 kb/s.
- El nivel 1.3 permite hasta 11 880 MB/s y 768 kb/s, así que cabe. El nivel 1.2 (6 000 MB/s y 384 kb/s) no, por el bitrate.
- La salida 4:4:4 del ex3 tiene 169 kb/s, así que libx264 eligió el nivel 1.2.

**pix_fmt `yuv420p`.** Y'CbCr con el croma a la mitad en ancho y en alto (4:2:0, 1,5 muestras por píxel), 8 bits por muestra. La "p" significa *planar*: los tres planos van por separado. Enlaza con el ex3 y con la P1: el ojo es menos sensible al color que al brillo, así que el croma se puede submuestrear.

**fps desde `avg_frame_rate`.** Es una fracción (`24/1`, `30000/1001`): fotogramas reales entre duración. `r_frame_rate` es la base de tiempos más fina que representa todos los fotogramas, y en vídeos de fps variable no coincide con la media. `"0/0"` significa que ffprobe no lo sabe, y entonces devolvemos `null`.

**Cómo se ejecuta ffprobe en Docker.** La API no tiene ni ffmpeg ni ffprobe, así que se usa la misma cola de archivos que con ffmpeg:
1. La API escribe `<id>.probe` (un argumento por línea).
2. El worker lo reclama con `mv` y ejecuta `ffprobe`. El programa lo decide **la extensión**, con un `case` que solo conoce `.job` → ffmpeg y `.probe` → ffprobe. El contenido del archivo nunca elige qué se ejecuta.
3. El stdout va a `<id>.out.tmp` **dentro del volumen** y se mueve a `<id>.out` **antes** de crear `<id>.done`. `mv` solo es atómico dentro del mismo sistema de archivos, y `/tmp` del worker es otro distinto. Gracias a este orden, cuando la API ve el `.done`, el `.out` ya está completo.

**Preguntas que te podría hacer el profe:**

1. *¿Por qué el bitrate total (821 kb/s) no es exactamente vídeo + audio (817 kb/s)?*
   Porque el total se calcula como tamaño del archivo × 8 / duración, y el archivo incluye la sobrecarga del contenedor: las cajas `moov` y `stbl` con los índices de cada muestra, las cabeceras de `mdat`, etc. Son unos 4 kb/s.
2. *Si BBB está en Constrained Baseline, ¿qué ganaría recodificándolo en High con el mismo CRF?*
   Fotogramas B (predicción bidireccional, que en animación aprovecha mucho la redundancia temporal), CABAC en lugar de CAVLC (entre un 10 y un 15 % menos de bits con la misma calidad) y la transformada 8×8. El archivo saldría más pequeño con la misma calidad, a cambio de un decoder más complejo y de perder compatibilidad con dispositivos muy antiguos.
3. *¿Por qué la duración es 20,011 s si el vídeo dura 20,000 s?*
   Porque la duración del contenedor es la de la pista más larga, que es el audio. AAC codifica en tramas de 1024 muestras: 938 tramas × 1024 / 48 000 = 20,0107 s, y la última trama se rellena.

*Fin del turno · 504 s · 45 pasos · success*

