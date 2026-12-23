# S2 – Ejercicio 9: Explorador de GOP (trabajador)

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
# Ejercicio 9 – Explorador de GOP

> **GOP explorer.** Create an endpoint that returns the frame type sequence (I / P / B) and the size of each frame. Encode BBB with different -g and -bf values and compare. Explain what you see in one paragraph, written by you, without AI.
> Deliver: JSON or chart + your own paragraph

**Importante:** el párrafo de explicación lo escribe Julio **sin IA**. Tú **no** escribas ninguna explicación ni conclusión del experimento en `S2_RESULTS.md`: deja el hueco (ver abajo). Sí puedes (y debes) explicarle los conceptos en tu mensaje final, para que los entienda, pero esa explicación no va al repo.

## Qué quiero

1. `POST /video/gop` en `app/routers/video.py`, service `services/video_gop.py`, con `run_ffprobe`: `-select_streams v:0 -show_frames -show_entries frame=pict_type,pkt_size,key_frame,best_effort_timestamp_time` en JSON. Respuesta (`response_model`): la secuencia como texto (p. ej. `"IPPPBBP..."`), la lista de fotogramas (`n`, `type`, `size` en bytes, `key_frame`, `time`), y un resumen: número y tamaño medio de I, P y B, posiciones de los I y longitud de cada GOP.
2. `POST /video/gop-encode`: recodifica el vídeo subido con `libx264` y los parámetros `g` (tamaño máximo de GOP) y `bf` (fotogramas B consecutivos), con rangos razonables (422 fuera de rango), y añade `-sc_threshold 0` para que los I salgan solo cada `g` (explica por qué). Devuelve el MP4.
3. Experimento con `media/bbb_20s.mp4` vía la API (en Docker si puedes): al menos estas combinaciones: original sin recodificar; `g=12,bf=0`; `g=12,bf=2`; `g=48,bf=2`; `g=250,bf=3`. Para cada una, guarda la respuesta de `/video/gop` en `results/s2/ex9/<nombre>.json` (sí se sube; si pesa mucho, quita la lista de fotogramas y deja la secuencia y el resumen) y el tamaño del MP4.
4. `S2_RESULTS.md`, Ejercicio 9: una tabla con, por combinación: tamaño total, nº de I/P/B, tamaño medio de I/P/B y los primeros ~30 caracteres de la secuencia. **Solo datos, sin interpretarlos.** Debajo, exactamente:

   ```markdown
   ### Explicación (Julio, sin IA)

   _PENDIENTE: este párrafo lo escribe Julio sin IA._
   ```
5. Tests de los dos endpoints.

Log: `agent_logs/ex9_gop.md`.
~~~~

*Sesión `a326aa4f-babc-4769-bbd3-df37232a526e` · modelo `claude-opus-5-5` · permisos `auto`*

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && ls && ls services tests app/routers results 2>/dev/null; wc -l app/routers/video.py app/schemas.py; git log --oneline | head -30
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat app/routers/video.py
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
app/routers:
__init__.py
__pycache__
battle.py
color.py
image.py
jpeg.py
… (90 líneas más)
```

</details>

<details><summary>resultado</summary>

```text
"""Router de vídeo (S2 – MPEG-4 Lab): ``POST /video/resize`` (ex2),
``POST /video/chroma`` (ex3), ``POST /video/info`` (ex4),
``POST /video/bbb-container`` (ex5), ``POST /video/tracks`` (ex6),
``POST /video/motion-vectors`` (ex7) y ``POST /video/histogram`` (ex8).

Aquí irán todos los endpoints de vídeo del S2. Igual que ``image.py``, el
router no monta comandos de ffmpeg (eso es ``services/video_resize.py`` y
``services/video_chroma.py``). Los dos endpoints siguen el mismo flujo
(``_procesar_video``):

1. Lee la subida; si está vacía -> 400.
2. La guarda en la carpeta de ``ffmpeg_work_dir()`` con un nombre fijo.
3. Comprueba con ffmpeg que es un vídeo (``check_video``); si no -> 400.
4. Lo procesa (resolución o croma) y devuelve el MP4.
5. Si ffmpeg falla, no está instalado o el worker no responde -> 500.

``/video/info`` no devuelve un vídeo sino un JSON (``VideoInfoOut``) con lo
que dice ffprobe (``services/video_info.py``). No usa ``check_video``: si
ffprobe no puede leer el archivo ya es un 400, y así es UNA sola llamada
al worker.

``/video/bbb-container`` (ex5) devuelve un MP4 con 4 pistas (vídeo copiado
+ AAC mono + MP3 estéreo + AC3) de 20 s (``services/video_container.py``).
Tampoco usa ``check_video``: el service ya mira con ffprobe que haya vídeo
y audio y que ``start`` caiga dentro del vídeo.

``/video/tracks`` (ex6) devuelve un JSON (``VideoTracksOut``) con cuántas
pistas tiene el archivo y el tipo y códec de cada una
(``services/video_tracks.py``). Comparte con ``/video/info`` el flujo de
"solo ffprobe" (``_analizar_con_ffprobe``) y sus errores.
… (539 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat services/video_tracks.py services/video_resize.py && sed -n 200,340p app/schemas.py
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat tests/test_video_tracks.py tests/test_api_video_tracks.py tests/conftest.py tests/helpers.py | head -400
```

<details><summary>resultado</summary>

```text
"""Tests de services.video_tracks (S2, ex6: contador de pistas).

- **Con la salida de ffprobe simulada**: ``summarize_tracks`` es una
  función pura y se prueba con JSON escritos a mano (el del MP4 del ex5
  recortado, uno de MKV con etiquetas en mayúsculas, uno vacío...).
- **Con ffprobe de verdad** (skip si no está): vídeos sintéticos
  (``testsrc`` + ``sine``), nunca Big Buck Bunny.

Fuentes:
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - ``skipif`` + ``shutil.which``:
      https://docs.pytest.org/en/stable/how-to/skipping.html
"""

import json
import shutil
import subprocess
from unittest import mock

import pytest

from services.ffmpeg_runner import FFmpegError, ffmpeg_work_dir
from services.video_tracks import (SinPistasError, count_tracks,
                                   summarize_tracks)
from tests.helpers import generar_video, generar_video_con_audios

SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"

hay_ffprobe = pytest.mark.skipif(shutil.which("ffprobe") is None,
… (370 líneas más)
```

</details>

<details><summary>resultado</summary>

```text
"""Contador de pistas de un archivo multimedia con ffprobe. S2, ex6.

Reutiliza :func:`services.video_info.probe` (ex4), que ejecuta::

    ffprobe -v error -print_format json -show_format -show_streams <entrada>

y de su JSON se queda solo con ``"streams"``: la lista de pistas
(*streams*) que hay dentro del contenedor. Por cada pista devuelve:

- ``index``: posición en el contenedor (0, 1, 2...), la que se usa en
  ``-map 0:N`` de ffmpeg.
- ``type``: ``codec_type`` de ffprobe (``video``, ``audio``, ``subtitle``,
  ``data`` o ``attachment``).
- ``codec`` y ``codec_long_name``: el códec con el que está comprimida.
- ``language`` y ``title``: de las etiquetas (``tags``) de la pista.
- ``channels`` (solo audio) y ``width``/``height`` (solo vídeo).

Y además ``total`` (número de pistas) y ``by_type`` (cuántas de cada
tipo, p. ej. ``{"video": 1, "audio": 3}``).

Dos detalles de las etiquetas:

- **Título**: en MKV ffprobe lo da como ``title``; en MP4, ffmpeg guarda
  ``-metadata:s:a:N title=...`` en la caja ``udta/name`` de la pista y
  ffprobe lo devuelve como ``name`` (ver el ex5). Por eso se mira
  ``title`` y, si no está, ``name``.
- **Idioma**: ``und`` (*undetermined*, ISO 639-2) significa "sin idioma";
  se devuelve como ``None``. Las claves de las etiquetas se comparan en
  minúsculas (algunos MKV las escriben en mayúsculas: ``LANGUAGE``).

… (374 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 95,200p tests/conftest.py; cat tests/helpers.py; cat services/video_histogram.py | sed -n 1,200p | grep -n "" | sed -n 60,200p; grep -n "def probe\|def a_int\|def a_float\|def texto" -A15 services/video_info.py | head -80
```

<details><summary>resultado</summary>

```text
    """PNG en color de 64x48 con un degradado (no es plano, así la
    compresión y el submuestreo hacen algo)."""
    x = np.linspace(0, 255, 64, dtype=np.uint8)
    rgb = np.zeros((48, 64, 3), dtype=np.uint8)
    rgb[..., 0] = x                 # rojo crece hacia la derecha
    rgb[..., 1] = x[::-1]           # verde decrece
    rgb[..., 2] = 128
    return imagen_a_bytes(Image.fromarray(rgb))


@pytest.fixture
def ffmpeg_de_verdad(monkeypatch: pytest.MonkeyPatch) -> str:
    """Para los tests que ejecutan ffmpeg DE VERDAD a través de la API.

    - Dentro de docker compose (FFMPEG_MODE=volume al arrancar): vuelve a
      poner las variables del compose, así la API deja el trabajo en el
      volumen y lo hace el contenedor de FFmpeg. Es la prueba de que los
      dos contenedores se hablan (ex5) también desde los tests.
    - Fuera de Docker: modo local si hay ffmpeg instalado.
    - Si no hay ninguna de las dos cosas: skip.

    Returns:
        El modo con el que se va a ejecutar ("volume" o "local").
    """
    if FFMPEG_ENTORNO_ORIGINAL.get("FFMPEG_MODE") == "volume":
        for nombre, valor in FFMPEG_ENTORNO_ORIGINAL.items():
            monkeypatch.setenv(nombre, valor)
        return "volume"
    if shutil.which("ffmpeg"):
        return "local"
… (441 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && ffprobe -version | head -1; ffprobe -v error -select_streams v:0 -show_frames -show_entries frame=pict_type,pkt_size,key_frame,best_effort_timestamp_time -print_format json media/bbb_20s.mp4 | head -30; ffprobe -v error -select_streams v:0 -show_entries frame=pict_type -of csv=p=0 media/bbb_20s.mp4 | tr -d '\n' | head -c 200; echo; cat ffmpeg/Dockerfile | head -20; grep -n "def run_ffprobe" -A30 services/ffmpeg_runner.py | head -40
```

<details><summary>resultado</summary>

```text
ffprobe version 9.1 Copyright (c) 2007-2026 the FFmpeg developers
{
    "frames": [
        {
            "key_frame": 1,
            "best_effort_timestamp_time": "0.000000",
            "pkt_size": "213",
            "pict_type": "I"
        },
        {
            "key_frame": 0,
            "best_effort_timestamp_time": "0.041667",
            "pkt_size": "12",
            "pict_type": "P"
        },
        {
            "key_frame": 0,
            "best_effort_timestamp_time": "0.083333",
            "pkt_size": "12",
            "pict_type": "P"
        },
        {
            "key_frame": 0,
            "best_effort_timestamp_time": "0.125000",
            "pkt_size": "12",
            "pict_type": "P"
        },
        {
            "key_frame": 0,
            "best_effort_timestamp_time": "0.166667",
… (53 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 1,69p services/video_info.py; sed -n 85,100p services/video_info.py; sed -n 1,60p services/video_histogram.py; tail -120 PROMPTS.md; cat S2_RESULTS.md | head -60; grep -n "^## " S2_RESULTS.md; ls results 2>/dev/null; cat .gitignore
```

<details><summary>resultado</summary>

```text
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

… (343 líneas más)
```

</details>

⏺ Leído el repo y el estilo de los ex anteriores; ahora escribo el service `services/video_gop.py`.

**🔧 Write**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/services/video_gop.py

"""Explorador de GOP: tipo (I / P / B) y tamaño de cada fotograma, y
recodificar un vídeo con otro GOP. S2, ex9.

**Leer el GOP** (:func:`analyze_gop`). Ejecuta (con
:func:`services.ffmpeg_runner.run_ffprobe`)::

    ffprobe -v error -select_streams v:0 -show_frames
        -show_entries frame=pict_type,pkt_size,key_frame,
                            best_effort_timestamp_time
        -print_format json <entrada>

- ``-select_streams v:0``: solo la primera pista de vídeo (sin esto
  saldrían también los "fotogramas" de audio).
- ``-show_frames``: ffprobe DECODIFICA el vídeo y escribe una entrada por
  fotograma, en el orden en que se muestran (orden de presentación, no
  el de decodificación: un B sale entre los dos fotogramas que usa de
  referencia aunque en el archivo vaya después).
- ``-show_entries frame=...``: de cada fotograma solo estos campos:
  ``pict_type`` (``I``, ``P``, ``B``; ``?`` si el decoder no lo sabe),
  ``pkt_size`` (bytes del paquete comprimido que lo contiene, es decir,
  lo que ocupa ese fotograma en el archivo), ``key_frame`` (1 si se puede
  empezar a decodificar ahí) y ``best_effort_timestamp_time`` (el
  instante en segundos en que se muestra).

Con eso se monta la secuencia como texto (``"IPPPBBP..."``), la lista de
fotogramas y un resumen: cuántos hay de cada tipo y su tamaño medio,
las posiciones de los ``I`` y la longitud de cada GOP (de un ``I`` al
siguiente; el último, hasta el final del vídeo).

**Recodificar** (:func:`encode_gop`). Ejecuta::

    ffmpeg -y -i <entrada> -map 0:v:0 -map 0:a:0?
        -c:v libx264 -g <g> -bf <bf> -sc_threshold 0 -pix_fmt yuv420p
        -c:a aac <salida.mp4>

- ``-g``: tamaño MÁXIMO del GOP, en fotogramas: como mucho cada ``g``
  fotogramas hay un fotograma clave (IDR).
- ``-bf``: número MÁXIMO de fotogramas B seguidos. libx264 decide cuántos
  pone de verdad en cada sitio (``b-adapt``), así que puede haber menos.
  ``-bf 0`` = sin B.
… (223 líneas más)
```

<details><summary>resultado</summary>

```text
File created successfully at: /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/services/video_gop.py (file state is current in your context — no need to Read it back)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && python -c "
from services.video_gop import analyze_gop, encode_gop
import time
r=analyze_gop('media/bbb_20s.mp4'); print(r['sequence'][:40], r['summary']['by_type'], r['summary']['gop_lengths'][:5], r['summary']['total_size'])
t=time.time(); encode_gop('media/bbb_20s.mp4','media/ex9_tmp.mp4',48,2); print(time.time()-t)
r=analyze_gop('media/ex9_tmp.mp4'); print(r['sequence'][:60], r['summary']['by_type'], r['summary']['gop_lengths'])
"
```

<details><summary>resultado</summary>

```text
IPPPPPPPPPPPIPPPPPPPPPPPIPPPPPPPPPPPIPPP {'I': {'count': 40, 'avg_size': 15829.0, 'total_size': 633162}, 'P': {'count': 440, 'avg_size': 2289.1, 'total_size': 1007197}, 'B': {'count': 0, 'avg_size': None, 'total_size': 0}} [12, 12, 12, 12, 12] 1640359
0.25808072090148926
IBBPBBPBBPBPBPBPPBBPBBPBBPBBPBBPBBPBBPBBPBBPBBPPIBPBBPBBPBBP {'I': {'count': 10, 'avg_size': 11904.8, 'total_size': 119048}, 'P': {'count': 240, 'avg_size': 1416.3, 'total_size': 339914}, 'B': {'count': 230, 'avg_size': 218.7, 'total_size': 50294}} [48, 48, 48, 48, 48, 48, 48, 48, 48, 48]
```

</details>

⏺ Funciona. Ahora los esquemas y los endpoints.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> app/schemas.py <<'EOF'


# --- POST /video/gop (S2, ex9) -----------------------------------------------

class GopFrameOut(BaseModel):
    """Un fotograma, en orden de presentación."""

    n: int = Field(description="Posición del fotograma (0 = el primero).",
                   examples=[0])
    type: str = Field(description="Tipo de fotograma según el decoder: I, "
                                  "P o B (\"?\" si no lo sabe).",
                      examples=["I"])
    size: int = Field(description="Bytes del fotograma comprimido "
                                  "(pkt_size).",
                      examples=[15829])
    key_frame: bool = Field(description="Si se puede empezar a "
                                        "decodificar en él.",
                            examples=[True])
    time: float | None = Field(description="Instante en que se muestra, "
                                           "en segundos.",
                               examples=[0.0])


class GopTypeOut(BaseModel):
    """Cuántos fotogramas hay de un tipo y cuánto ocupan."""

    count: int = Field(description="Número de fotogramas de este tipo.",
                       examples=[40])
    avg_size: float | None = Field(description="Tamaño medio en bytes; "
                                               "null si no hay ninguno.",
                                   examples=[15829.0])
    total_size: int = Field(description="Suma de sus tamaños, en bytes.",
                            examples=[633162])


class GopSummaryOut(BaseModel):
    """Resumen del GOP."""

    total_frames: int = Field(description="Número de fotogramas.",
                              examples=[480])
    total_size: int = Field(description="Bytes de todos los fotogramas "
                                        "(solo el vídeo, sin audio ni "
                                        "contenedor).",
                            examples=[1640359])
    by_type: dict[str, GopTypeOut] = Field(
        description="Resumen de los I, P y B (siempre las tres claves).")
    i_positions: list[int] = Field(description="Posiciones de los "
                                               "fotogramas I.",
                                   examples=[[0, 12, 24]])
    gop_lengths: list[int] = Field(description="Longitud de cada GOP: de "
                                               "un I al siguiente (el "
                                               "último, hasta el final).",
                                   examples=[[12, 12, 12]])


class VideoGopOut(BaseModel):
    """Respuesta de ``POST /video/gop``: tipo y tamaño de cada
    fotograma."""

    sequence: str = Field(description="Tipo de cada fotograma, uno por "
                                      "carácter, en orden de "
                                      "presentación.",
                          examples=["IPPPPPPPPPPPIPPP"])
    frames: list[GopFrameOut] = Field(description="Los fotogramas.")
    summary: GopSummaryOut = Field(description="Resumen por tipo y GOPs.")
EOF
python - <<'EOF'
import re
p="app/routers/video.py"; s=open(p).read()
s=s.replace('''``POST /video/motion-vectors`` (ex7) y ``POST /video/histogram`` (ex8).''','''``POST /video/motion-vectors`` (ex7), ``POST /video/histogram`` (ex8),
``POST /video/gop`` y ``POST /video/gop-encode`` (ex9).''')
s=s.replace('''(``services/video_histogram.py``). También usa ``_procesar_video``.
''','''(``services/video_histogram.py``). También usa ``_procesar_video``.

``/video/gop`` (ex9) devuelve un JSON (``VideoGopOut``) con el tipo
(I / P / B) y el tamaño de cada fotograma, y un resumen por tipo y por
GOP (``services/video_gop.py``). Usa ``_analizar_con_ffprobe``.
``/video/gop-encode`` (ex9) recodifica con libx264 con el ``g`` (GOP
máximo) y ``bf`` (B seguidos) pedidos y devuelve el MP4; usa
``_procesar_video``.
''')
s=s.replace('''from app.schemas import ChromaMode, VideoInfoOut, VideoTracksOut''','''from app.schemas import (ChromaMode, VideoGopOut, VideoInfoOut,
                         VideoTracksOut)''')
s=s.replace('''from services.video_histogram import draw_yuv_histogram
''','''from services.video_gop import SinFotogramasError, analyze_gop, encode_gop
from services.video_histogram import draw_yuv_histogram
''')
s=s.replace('''# Límites de ancho y alto.''','''RESPUESTA_MP4_GOP = {
    200: {
        "content": {"video/mp4": {}},
        "description": "El vídeo recodificado en MP4 (H.264 con el GOP "
                       "pedido + AAC si tiene audio).",
    },
}

# Límites de ancho y alto.''')
s=s.replace('''ALTO_MIN, ALTO_MAX = 16, 540
''','''ALTO_MIN, ALTO_MAX = 16, 540

# Ex9: rangos de -g y -bf. g = 1 es todo I; 600 son 25 s a 24 fps (más
# largo que el recorte de 20 s de BBB: un solo GOP). bf hasta 16, el
# máximo que admite libx264 (X264_BFRAME_MAX).
GOP_MIN, GOP_MAX = 1, 600
BF_MIN, BF_MAX = 0, 16
''')
s=s.replace('''        except SinPistasError:
            raise HTTPException(
                status_code=400,
                detail="El archivo no tiene ninguna pista.",
            )
''','''        except SinPistasError:
            raise HTTPException(
                status_code=400,
                detail="El archivo no tiene ninguna pista.",
            )
        except SinFotogramasError:
            raise HTTPException(
                status_code=400,
                detail="El archivo no tiene fotogramas de vídeo.",
            )
''')
s=s.replace('''y devuelven un JSON (``/video/info`` y ``/video/tracks``).''','''y devuelven un JSON (``/video/info``, ``/video/tracks`` y
    ``/video/gop``).''')
s=s.replace('''            leer, no tiene pista de vídeo (``/video/info``) o no tiene
            ninguna pista (``/video/tracks``); 500 si ffprobe no está
            instalado o el worker no responde.
    """
    datos''','''            leer, no tiene pista de vídeo (``/video/info``), no tiene
            ninguna pista (``/video/tracks``) o no tiene fotogramas de
            vídeo (``/video/gop``); 500 si ffprobe no está instalado o el
            worker no responde.
    """
    datos''')
s+='''

@router.post("/gop", response_model=VideoGopOut)
def gop_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo a analizar (MP4, "
                                                 "MKV, MOV...).")],
) -> dict:
    """Tipo (I / P / B) y tamaño de cada fotograma, y resumen del GOP.

    Devuelve ``sequence`` (un carácter por fotograma, en orden de
    presentación, p. ej. ``"IBBPBBP..."``), ``frames`` (``n``, ``type``,
    ``size`` en bytes, ``key_frame``, ``time`` en segundos) y ``summary``
    (número, tamaño medio y total de I, P y B; posiciones de los I y
    longitud de cada GOP). Ver ``services/video_gop.py``.

    Args:
        file: Vídeo subido (como mucho 100 MB).

    Returns:
        dict: Los datos, con la forma de ``VideoGopOut``.

    Raises:
        HTTPException: 400 si el archivo está vacío, ffprobe no lo puede
            leer o no tiene fotogramas de vídeo; 500 si ffprobe no está
            instalado o el worker no responde.
    """
    return _analizar_con_ffprobe(file, analyze_gop,
                                 "leer los fotogramas del vídeo")


@router.post("/gop-encode", response_class=Response,
             responses=RESPUESTA_MP4_GOP)
def gop_encode_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo a recodificar "
                                                 "(MP4, MKV, MOV...).")],
    g: Annotated[int, Form(ge=GOP_MIN, le=GOP_MAX,
                           description="Tamaño máximo del GOP en "
                                       "fotogramas: un I cada g "
                                       "(1..600).")],
    bf: Annotated[int, Form(ge=BF_MIN, le=BF_MAX,
                            description="Máximo de fotogramas B "
                                        "seguidos (0..16; 0 = sin B).")],
) -> Response:
    """Recodifica el vídeo con libx264 con GOP ``g`` y hasta ``bf``
    fotogramas B seguidos, y lo devuelve en MP4 (y, si tiene audio, AAC).

    Lleva ``-sc_threshold 0``: libx264 no mete I extra en los cambios de
    escena, así que los I salen solo cada ``g`` fotogramas. ``bf`` es un
    máximo: libx264 decide cuántos B pone en cada sitio.

    Args:
        file: Vídeo subido (como mucho 100 MB, pero tiene que
            recodificarse en menos de 30 s).
        g: GOP máximo, 1..600 (si no, 422).
        bf: B seguidos, 0..16 (si no, 422).

    Returns:
        Response: El MP4 (``video/mp4``).

    Raises:
        HTTPException: 400 si el archivo está vacío o no es un vídeo; 500
            si ffmpeg falla, no está instalado o el worker no responde.
    """
    return _procesar_video(
        file,
        lambda entrada, salida: encode_gop(entrada, salida, g, bf),
        "recodificar el vídeo con otro GOP",
    )
'''
open(p,"w").write(s)
EOF
grep -c "SinFotogramasError\|GOP_MAX\|RESPUESTA_MP4_GOP" app/routers/video.py; flake8 app services
```

<details><summary>resultado</summary>

```text
6
```

</details>

⏺ Ahora los tests del service y de los endpoints.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat > tests/test_video_gop.py <<'EOF'
"""Tests de services.video_gop (S2, ex9: explorador de GOP).

- **Con la salida de ffprobe simulada**: ``summarize_gop`` es una función
  pura y se prueba con JSON escritos a mano.
- **Con el comando parcheado**: se mira que ``-g``, ``-bf`` y
  ``-sc_threshold 0`` llegan a ffmpeg.
- **Con ffmpeg/ffprobe de verdad** (skip si no están): vídeos sintéticos
  (``testsrc``), nunca Big Buck Bunny.

Fuentes:
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - ``skipif`` + ``shutil.which``:
      https://docs.pytest.org/en/stable/how-to/skipping.html
"""

import json
import shutil
import subprocess
from unittest import mock

import pytest

from services.ffmpeg_runner import FFmpegError, ffmpeg_work_dir
from services.video_gop import (SinFotogramasError, analyze_gop,
                                encode_gop, summarize_gop)
from tests.helpers import generar_video

SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"

hay_ffmpeg = pytest.mark.skipif(
    shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None,
    reason="ffmpeg/ffprobe no está instalado")


def _frame(tipo: str, tamano: int, clave: int = 0,
           tiempo: str = "0.000000") -> dict:
    """Un fotograma como lo escribe ffprobe (números como texto)."""
    return {"pict_type": tipo, "pkt_size": str(tamano), "key_frame": clave,
            "best_effort_timestamp_time": tiempo}


# I B B P | I P (dos GOPs: 4 y 2).
FFPROBE_FRAMES = {"frames": [
    _frame("I", 1000, 1, "0.000000"),
    _frame("B", 100, 0, "0.041667"),
    _frame("B", 120, 0, "0.083333"),
    _frame("P", 400, 0, "0.125000"),
    _frame("I", 900, 1, "0.166667"),
    _frame("P", 300, 0, "0.208333"),
]}


def _proceso(returncode: int, stdout: str = "",
             stderr: str = "") -> subprocess.CompletedProcess:
    """Resultado falso de subprocess.run."""
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout=stdout, stderr=stderr)


# --- summarize_gop (sin ffprobe) ---------------------------------------------

def test_secuencia_y_fotogramas():
    """Secuencia en texto y cada fotograma con n, type, size, key_frame
    y time convertidos a número/bool."""
    r = summarize_gop(FFPROBE_FRAMES)
    assert r["sequence"] == "IBBPIP"
    assert r["frames"][0] == {"n": 0, "type": "I", "size": 1000,
                              "key_frame": True, "time": 0.0}
    assert r["frames"][3] == {"n": 3, "type": "P", "size": 400,
                              "key_frame": False, "time": 0.125}


def test_resumen_por_tipo_y_gops():
    """Cuenta, media y total de I/P/B; posiciones de I y longitudes."""
    resumen = summarize_gop(FFPROBE_FRAMES)["summary"]
    assert resumen["total_frames"] == 6
    assert resumen["total_size"] == 2820
    assert resumen["by_type"] == {
        "I": {"count": 2, "avg_size": 950.0, "total_size": 1900},
        "P": {"count": 2, "avg_size": 350.0, "total_size": 700},
        "B": {"count": 2, "avg_size": 110.0, "total_size": 220},
    }
    assert resumen["i_positions"] == [0, 4]
    assert resumen["gop_lengths"] == [4, 2]


def test_sin_b_la_media_es_none():
    """Un tipo que no aparece: count 0 y avg_size None."""
    datos = {"frames": [_frame("I", 10, 1), _frame("P", 5)]}
    b = summarize_gop(datos)["summary"]["by_type"]["B"]
    assert b == {"count": 0, "avg_size": None, "total_size": 0}


def test_campos_raros_o_que_faltan():
    """Sin pict_type -> "?"; sin tamaño -> 0; tiempo "N/A" -> None; los
    tipos de 2 letras ocupan 1 carácter; antes del primer I no hay GOP."""
    datos = {"frames": [{"key_frame": 0}, _frame("BI", 7),
                        {"pict_type": "I", "pkt_size": "N/A",
                         "best_effort_timestamp_time": "N/A"}]}
    r = summarize_gop(datos)
    assert r["sequence"] == "?BI"
    assert r["frames"][0]["type"] == "?"
    assert r["frames"][2]["size"] == 0
    assert r["frames"][2]["time"] is None
    assert r["summary"]["i_positions"] == [2]
    assert r["summary"]["gop_lengths"] == [1]


@pytest.mark.parametrize("datos", [{}, {"frames": []}, {"frames": None}])
def test_sin_fotogramas_lanza_error(datos):
    """Sin fotogramas -> SinFotogramasError (el router da 400)."""
    with pytest.raises(SinFotogramasError):
        summarize_gop(datos)


# --- Con subprocess parcheado ------------------------------------------------

def test_analyze_gop_llama_a_ffprobe_con_show_frames(tmp_path):
    """ffprobe en JSON, solo la primera pista de vídeo y solo los campos
    que hacen falta."""
    with mock.patch(SUBPROCESS_RUN, return_value=_proceso(
            0, stdout=json.dumps(FFPROBE_FRAMES))) as run:
        r = analyze_gop(tmp_path / "entrada")
    comando = run.call_args.args[0]
    assert comando[0] == "ffprobe"
    assert "-show_frames" in comando
    assert comando[comando.index("-select_streams") + 1] == "v:0"
    assert comando[comando.index("-show_entries") + 1] == (
        "frame=pict_type,pkt_size,key_frame,best_effort_timestamp_time")
    assert comando[comando.index("-print_format") + 1] == "json"
    assert comando[-1] == str(tmp_path / "entrada")
    assert r["sequence"] == "IBBPIP"


def test_analyze_gop_propaga_el_error_de_ffprobe(tmp_path):
    """ffprobe falla -> FFmpegError (el router da 400)."""
    with mock.patch(SUBPROCESS_RUN,
                    return_value=_proceso(1, stderr="Invalid data")):
        with pytest.raises(FFmpegError):
            analyze_gop(tmp_path / "entrada")


def test_encode_gop_comando(tmp_path):
    """libx264 con -g, -bf y -sc_threshold 0, y la salida al final."""
    with mock.patch(SUBPROCESS_RUN, return_value=_proceso(0)) as run:
        salida = encode_gop(tmp_path / "entrada", tmp_path / "s.mp4", 48, 2)
    comando = run.call_args.args[0]
    assert comando[0] == "ffmpeg"

    def valor(opcion):
        return comando[comando.index(opcion) + 1]

    assert valor("-c:v") == "libx264"
    assert valor("-g") == "48"
    assert valor("-bf") == "2"
    assert valor("-sc_threshold") == "0"
    assert valor("-pix_fmt") == "yuv420p"
    assert comando[-1] == str(tmp_path / "s.mp4")
    assert salida == tmp_path / "s.mp4"


# --- Con ffmpeg/ffprobe de verdad --------------------------------------------

def _recodificar_y_analizar(g: int, bf: int, segundos: int = 3) -> dict:
    """Genera un testsrc (10 fps), lo recodifica con g/bf y lo analiza."""
    with ffmpeg_work_dir() as carpeta:
        entrada = carpeta / "entrada"
        salida = carpeta / "salida.mp4"
        entrada.write_bytes(generar_video(64, 48, segundos=segundos,
                                          audio=False))
        encode_gop(entrada, salida, g, bf)
        return analyze_gop(salida)


@hay_ffmpeg
def test_g10_sin_b_de_verdad():
    """30 fotogramas, g=10, bf=0: I cada 10 y ningún B."""
    r = _recodificar_y_analizar(10, 0)
    resumen = r["summary"]
    assert resumen["total_frames"] == 30
    assert resumen["i_positions"] == [0, 10, 20]
    assert resumen["gop_lengths"] == [10, 10, 10]
    assert resumen["by_type"]["B"]["count"] == 0
    assert set(r["sequence"]) == {"I", "P"}
    assert all(f["key_frame"] == (f["type"] == "I") for f in r["frames"])
    assert resumen["total_size"] == sum(f["size"] for f in r["frames"])


@hay_ffmpeg
def test_con_b_de_verdad():
    """g=15, bf=2: I cada 15, hay B y nunca más de 2 seguidos."""
    r = _recodificar_y_analizar(15, 2)
    assert r["summary"]["i_positions"] == [0, 15]
    assert r["summary"]["by_type"]["B"]["count"] > 0
    assert "BBB" not in r["sequence"]
EOF
cat > tests/test_api_video_gop.py <<'EOF'
"""Tests de POST /video/gop y POST /video/gop-encode (S2, ex9).

- **Con ffmpeg/ffprobe de verdad** (fixture ``ffmpeg_de_verdad``): en
  local, los del Mac; dentro de ``docker compose run api pytest``, el
  worker por el volumen.
- **Con el service parcheado** (``monkeypatch``): para los errores.

Los vídeos son sintéticos (``testsrc``), nunca Big Buck Bunny.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - Subir archivos con TestClient (``files=``):
      https://www.python-httpx.org/quickstart/#sending-multipart-file-uploads
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
"""

import pytest

from services.ffmpeg_runner import FFmpegError, FFmpegTimeoutError
from services.video_gop import SinFotogramasError
from tests.helpers import generar_video

URL_GOP = "/video/gop"
URL_ENCODE = "/video/gop-encode"


def _subir(client, url: str, contenido: bytes, nombre: str = "video.mp4",
           **campos):
    """POST con un archivo y, si hay, campos de formulario."""
    return client.post(url, files={"file": (nombre, contenido,
                                            "video/mp4")},
                       data={k: str(v) for k, v in campos.items()})


# --- Con ffmpeg de verdad ----------------------------------------------------

def test_gop_de_un_video(client, ffmpeg_de_verdad):
    """Un testsrc de 1 s a 10 fps: 10 fotogramas, el primero I."""
    r = _subir(client, URL_GOP, generar_video(64, 48, audio=False))
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/json"
    datos = r.json()
    assert set(datos) == {"sequence", "frames", "summary"}
    assert len(datos["sequence"]) == len(datos["frames"]) == 10
    assert datos["sequence"][0] == "I"
    assert datos["frames"][0]["key_frame"] is True
    assert datos["summary"]["i_positions"][0] == 0
    assert set(datos["summary"]["by_type"]) == {"I", "P", "B"}


def test_encode_y_luego_gop(client, ffmpeg_de_verdad):
    """gop-encode con g=5, bf=0 y después /video/gop: I cada 5, sin B."""
    original = generar_video(64, 48, segundos=2)
    r = _subir(client, URL_ENCODE, original, g=5, bf=0)
    assert r.status_code == 200
    assert r.headers["content-type"] == "video/mp4"
    datos = _subir(client, URL_GOP, r.content).json()
    assert datos["summary"]["i_positions"] == [0, 5, 10, 15]
    assert datos["summary"]["gop_lengths"] == [5, 5, 5, 5]
    assert "B" not in datos["sequence"]


@pytest.mark.parametrize("url, campos", [(URL_GOP, {}),
                                         (URL_ENCODE, {"g": 12, "bf": 2})],
                         ids=["gop", "gop-encode"])
def test_archivo_que_no_es_video_da_400(client, ffmpeg_de_verdad, url,
                                        campos):
    """ffprobe/ffmpeg no lo pueden leer -> 400."""
    r = _subir(client, url, b"esto no es un video", nombre="x.txt",
               **campos)
    assert r.status_code == 400
    assert "no es un vídeo" in r.json()["detail"]


# --- Sin ffmpeg (validación y errores) ---------------------------------------

@pytest.mark.parametrize("url, campos", [(URL_GOP, {}),
                                         (URL_ENCODE, {"g": 12, "bf": 2})],
                         ids=["gop", "gop-encode"])
def test_archivo_vacio_da_400(client, url, campos):
    """Vacío -> 400 antes de llamar a ffmpeg."""
    r = _subir(client, url, b"", **campos)
    assert r.status_code == 400
    assert "vacío" in r.json()["detail"]


@pytest.mark.parametrize("campos", [
    {"g": 0, "bf": 2}, {"g": 601, "bf": 2}, {"g": 12, "bf": -1},
    {"g": 12, "bf": 17}, {"g": "doce", "bf": 2}, {"g": 12}, {"bf": 2},
], ids=["g0", "g601", "bf-1", "bf17", "g-texto", "sin-bf", "sin-g"])
def test_parametros_fuera_de_rango_dan_422(client, campos):
    """g fuera de 1..600 o bf fuera de 0..16 (o que falten) -> 422."""
    assert _subir(client, URL_ENCODE, b"video", **campos).status_code == 422


def test_falta_el_archivo_da_422(client):
    """Sin ``file`` -> 422 de FastAPI."""
    assert client.post(URL_GOP).status_code == 422


@pytest.mark.parametrize("error, codigo, texto", [
    (SinFotogramasError("sin fotogramas"), 400, "fotogramas de vídeo"),
    (FFmpegError("ffprobe falló"), 400, "no es un vídeo"),
    (FFmpegTimeoutError("timeout"), 500, "no responde"),
    (FileNotFoundError("ffprobe"), 500, "no está instalado"),
])
def test_errores_gop(client, monkeypatch, error, codigo, texto):
    """Errores de /video/gop: del archivo -> 400; nuestros -> 500."""
    def falla(entrada):
        raise error

    monkeypatch.setattr("app.routers.video.analyze_gop", falla)
    r = _subir(client, URL_GOP, b"video")
    assert r.status_code == codigo
    assert texto in r.json()["detail"]


def test_encode_pasa_g_y_bf_al_service(client, monkeypatch):
    """El service recibe "entrada"/"salida.mp4" y los g y bf pedidos, y
    la respuesta es lo que escribe en la salida."""
    vistos = []

    monkeypatch.setattr("app.routers.video.check_video", lambda e: None)

    def codificar(entrada, salida, g, bf):
        vistos.append((entrada.name, salida.name, g, bf))
        salida.write_bytes(b"mp4 falso")

    monkeypatch.setattr("app.routers.video.encode_gop", codificar)
    r = _subir(client, URL_ENCODE, b"video", nombre="../../x", g=250, bf=3)
    assert r.status_code == 200
    assert r.content == b"mp4 falso"
    assert vistos == [("entrada", "salida.mp4", 250, 3)]


def test_encode_si_ffmpeg_falla_da_500(client, monkeypatch):
    """El vídeo es válido pero la recodificación falla -> 500."""
    monkeypatch.setattr("app.routers.video.check_video", lambda e: None)

    def falla(entrada, salida, g, bf):
        raise FFmpegError("ffmpeg falló")

    monkeypatch.setattr("app.routers.video.encode_gop", falla)
    r = _subir(client, URL_ENCODE, b"video", g=12, bf=2)
    assert r.status_code == 500
    assert "otro GOP" in r.json()["detail"]


def test_aparecen_en_openapi(client):
    """/video/gop con su response_model y /video/gop-encode como MP4."""
    esquema = client.get("/openapi.json").json()
    gop = esquema["paths"][URL_GOP]["post"]["responses"]["200"]
    ref = gop["content"]["application/json"]["schema"]["$ref"]
    assert ref.endswith("/VideoGopOut")
    encode = esquema["paths"][URL_ENCODE]["post"]["responses"]["200"]
    assert "video/mp4" in encode["content"]
EOF
source .venv/bin/activate && python -m pytest tests/test_video_gop.py tests/test_api_video_gop.py --no-cov -q 2>&1 | tail -15; flake8 app services tests
```

<details><summary>resultado</summary>

```text
.................................                                        [100%]
33 passed in 0.43s
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && python -m pytest -v 2>&1 | grep -E "video_gop|TOTAL|Required|passed|failed" | tail -12
```

<details><summary>resultado</summary>

```text
tests/test_video_gop.py::test_sin_fotogramas_lanza_error[datos0] PASSED  [ 85%]
tests/test_video_gop.py::test_sin_fotogramas_lanza_error[datos1] PASSED  [ 85%]
tests/test_video_gop.py::test_sin_fotogramas_lanza_error[datos2] PASSED  [ 86%]
tests/test_video_gop.py::test_analyze_gop_llama_a_ffprobe_con_show_frames PASSED [ 86%]
tests/test_video_gop.py::test_analyze_gop_propaga_el_error_de_ffprobe PASSED [ 86%]
tests/test_video_gop.py::test_encode_gop_comando PASSED                  [ 86%]
tests/test_video_gop.py::test_g10_sin_b_de_verdad PASSED                 [ 86%]
tests/test_video_gop.py::test_con_b_de_verdad PASSED                     [ 86%]
services/video_gop.py            44      1    98%   95
TOTAL                          1092      6    99%
Required test coverage of 70% reached. Total coverage: 99.45%
======================= 575 passed, 1 skipped in 12.31s ========================
```

</details>

⏺ Todo verde (575 passed). Commits del código y paso a las pruebas reales.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && git add services/video_gop.py tests/test_video_gop.py && git commit -q -m "feat(services): read frame types and sizes and re-encode with a fixed GOP

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git add app/schemas.py app/routers/video.py tests/test_api_video_gop.py && git commit -q -m "feat(api): add POST /video/gop and POST /video/gop-encode

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline | head -2
source .venv/bin/activate; (uvicorn app.main:app --port 8000 > media/ex9_uvicorn.log 2>&1 &) ; sleep 3
B=http://localhost:8000
curl -s -o media/ex9_local_gop.json -w "gop original: HTTP %{http_code} %{size_download} B %{time_total}s\n" -F "file=@media/bbb_20s.mp4" $B/video/gop
python -c "import json;d=json.load(open('media/ex9_local_gop.json'));print(d['sequence'][:30],d['summary']['by_type'])"
curl -s -o media/ex9_local_g12bf2.mp4 -w "gop-encode g=12 bf=2: HTTP %{http_code} %{content_type} %{size_download} B %{time_total}s\n" -F "file=@media/bbb_20s.mp4" -F g=12 -F bf=2 $B/video/gop-encode
curl -s -w "\nHTTP %{http_code}\n" -F "file=@media/bbb_20s.mp4" -F g=0 -F bf=2 $B/video/gop-encode | cut -c1-200
curl -s -w "\nHTTP %{http_code}\n" -F "file=@media/bbb_20s.mp4" -F g=12 -F bf=20 $B/video/gop-encode | cut -c1-200
echo hola > media/no_video.txt
curl -s -w " HTTP %{http_code}\n" -F "file=@media/no_video.txt" $B/video/gop
curl -s -w " HTTP %{http_code}\n" -F "file=@media/no_video.txt" -F g=12 -F bf=2 $B/video/gop-encode
pkill -f "uvicorn app.main:app --port 8000"; sleep 1; lsof -i :8000 | head -2
```

<details><summary>resultado</summary>

```text
cedee89 feat(api): add POST /video/gop and POST /video/gop-encode
33f4810 feat(services): read frame types and sizes and re-encode with a fixed GOP
gop original: HTTP 200 32639 B 0.098303s
IPPPPPPPPPPPIPPPPPPPPPPPIPPPPP {'I': {'count': 40, 'avg_size': 15829.0, 'total_size': 633162}, 'P': {'count': 440, 'avg_size': 2289.1, 'total_size': 1007197}, 'B': {'count': 0, 'avg_size': None, 'total_size': 0}}
gop-encode g=12 bf=2: HTTP 200 video/mp4 1051475 B 0.248374s
{"detail":[{"type":"greater_than_equal","loc":["body","g"],"msg":"Input should be greater than or equal to 1","input":"0","ctx":{"ge":1}}]}
HTTP 422
{"detail":[{"type":"less_than_equal","loc":["body","bf"],"msg":"Input should be less than or equal to 16","input":"20","ctx":{"le":16}}]}
HTTP 422
{"detail":"El archivo no es un vídeo válido o está corrupto."} HTTP 400
{"detail":"El archivo no es un vídeo válido o está corrupto."} HTTP 400
```

</details>

⏺ Local OK y uvicorn parado. Ahora Docker y el experimento.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && docker compose up --build -d 2>&1 | tail -3 && sleep 5 && curl -s localhost:8000/health
```

<details><summary>resultado</summary>

```text
 Container practice1-ffmpeg-1 Started 
 Container practice1-api-1 Starting 
 Container practice1-api-1 Started 
{"status":"ok"}
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && mkdir -p results/s2/ex9 && B=http://localhost:8000
cp media/bbb_20s.mp4 media/ex9_original.mp4
for c in "g12_bf0 12 0" "g12_bf2 12 2" "g48_bf2 48 2" "g250_bf3 250 3"; do set -- $c
  curl -s -o media/ex9_$1.mp4 -w "encode $1: HTTP %{http_code} %{content_type} %{size_download} B %{time_total}s\n" -F "file=@media/bbb_20s.mp4" -F g=$2 -F bf=$3 $B/video/gop-encode
done
for n in original g12_bf0 g12_bf2 g48_bf2 g250_bf3; do
  curl -s -o media/ex9_$n.json -w "gop $n: HTTP %{http_code} %{size_download} B %{time_total}s\n" -F "file=@media/ex9_$n.mp4" $B/video/gop
done
curl -s -w " HTTP %{http_code}\n" -F "file=@media/no_video.txt" $B/video/gop
curl -s -w " HTTP %{http_code}\n" -F "file=@media/no_video.txt" -F g=12 -F bf=2 $B/video/gop-encode
curl -s -w " HTTP %{http_code}\n" -F "file=@media/bbb_20s.mp4" -F g=601 -F bf=2 $B/video/gop-encode | cut -c1-120
docker compose logs ffmpeg | tail -16
```

<details><summary>resultado</summary>

```text
encode g12_bf0 12 0: HTTP 422 application/json 161 B 0.040141s
encode g12_bf2 12 2: HTTP 422 application/json 161 B 0.014443s
encode g48_bf2 48 2: HTTP 422 application/json 161 B 0.014869s
encode g250_bf3 250 3: HTTP 422 application/json 161 B 0.011297s
gop original: HTTP 200 32639 B 0.235305s
gop g12_bf0: HTTP 000 0 B 0.000000s
gop g12_bf2: HTTP 000 0 B 0.000000s
gop g48_bf2: HTTP 000 0 B 0.000000s
gop g250_bf3: HTTP 000 0 B 0.000000s
{"detail":"El archivo no es un vídeo válido o está corrupto."} HTTP 400
{"detail":"El archivo no es un vídeo válido o está corrupto."} HTTP 400
{"detail":[{"type":"less_than_equal","loc":["body","g"],"msg":"Input should be less than or equal to 600","input":"601",
ffmpeg-1  | 2026-12-21T18:33:27Z [worker] arrancado, vigilando /data/jobs
ffmpeg-1  | 2026-12-21T18:33:37Z [worker] 848835bc5875418a8d45b4f1cad3fe7c empieza ffprobe (10 argumentos)
ffmpeg-1  | 2026-12-21T18:33:37Z [worker] 848835bc5875418a8d45b4f1cad3fe7c termina código=0
ffmpeg-1  | 2026-12-21T18:33:37Z [worker] 12389c4e7483454c9d3c34ca0c6ba8c3 empieza ffprobe (10 argumentos)
ffmpeg-1  | 2026-12-21T18:33:38Z [worker] 12389c4e7483454c9d3c34ca0c6ba8c3 termina código=1
ffmpeg-1  | 2026-12-21T18:33:38Z [worker] 25924a97b07d4b9ea282dc5e5c4da556 empieza ffmpeg (11 argumentos)
ffmpeg-1  | 2026-12-21T18:33:38Z [worker] 25924a97b07d4b9ea282dc5e5c4da556 termina código=183
```

</details>

⏺ El bucle falló por el word-splitting de zsh (`g` vacío → 422, que por cierto es lo correcto). Lo repito con `bash`.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && bash -c '
B=http://localhost:8000
for c in "g12_bf0 12 0" "g12_bf2 12 2" "g48_bf2 48 2" "g250_bf3 250 3"; do set -- $c
  curl -s -o media/ex9_$1.mp4 -w "encode $1: HTTP %{http_code} %{content_type} %{size_download} B %{time_total}s\n" -F "file=@media/bbb_20s.mp4" -F g=$2 -F bf=$3 $B/video/gop-encode
done
for n in original g12_bf0 g12_bf2 g48_bf2 g250_bf3; do
  curl -s -o media/ex9_$n.json -w "gop $n: HTTP %{http_code} %{size_download} B %{time_total}s\n" -F "file=@media/ex9_$n.mp4" $B/video/gop
done'
docker compose logs ffmpeg | tail -18
```

<details><summary>resultado</summary>

```text
encode g12_bf0: HTTP 200 video/mp4 1089664 B 2.339640s
encode g12_bf2: HTTP 200 video/mp4 1051697 B 2.627482s
encode g48_bf2: HTTP 200 video/mp4 843713 B 3.089633s
encode g250_bf3: HTTP 200 video/mp4 770979 B 3.094021s
gop original: HTTP 200 32639 B 0.574810s
gop g12_bf0: HTTP 200 32310 B 0.602578s
gop g12_bf2: HTTP 200 32289 B 0.612747s
gop g48_bf2: HTTP 200 32137 B 0.602962s
gop g250_bf3: HTTP 200 32075 B 0.587790s
ffmpeg-1  | 2026-12-21T18:33:48Z [worker] 38c6a0b3b5064960bf93c157336d8338 empieza ffmpeg (11 argumentos)
ffmpeg-1  | 2026-12-21T18:33:48Z [worker] 38c6a0b3b5064960bf93c157336d8338 termina código=0
ffmpeg-1  | 2026-12-21T18:33:49Z [worker] 8484d8929d274091baaf71546048b4c0 empieza ffmpeg (20 argumentos)
ffmpeg-1  | 2026-12-21T18:33:51Z [worker] 8484d8929d274091baaf71546048b4c0 termina código=0
ffmpeg-1  | 2026-12-21T18:33:51Z [worker] af108511f4254f5bb140f7d965f92285 empieza ffmpeg (11 argumentos)
ffmpeg-1  | 2026-12-21T18:33:52Z [worker] af108511f4254f5bb140f7d965f92285 termina código=0
ffmpeg-1  | 2026-12-21T18:33:52Z [worker] fc7d0f1dbc994d48a8263fcf7df71a82 empieza ffmpeg (20 argumentos)
ffmpeg-1  | 2026-12-21T18:33:54Z [worker] fc7d0f1dbc994d48a8263fcf7df71a82 termina código=0
ffmpeg-1  | 2026-12-21T18:33:55Z [worker] 5439b36e46514772bf492b50a3b6e1b3 empieza ffprobe (10 argumentos)
ffmpeg-1  | 2026-12-21T18:33:55Z [worker] 5439b36e46514772bf492b50a3b6e1b3 termina código=0
ffmpeg-1  | 2026-12-21T18:33:55Z [worker] aa1846f89fc54424a924a85d48382212 empieza ffprobe (10 argumentos)
ffmpeg-1  | 2026-12-21T18:33:55Z [worker] aa1846f89fc54424a924a85d48382212 termina código=0
ffmpeg-1  | 2026-12-21T18:33:56Z [worker] 01545742df4647929addbe0515aa6408 empieza ffprobe (10 argumentos)
ffmpeg-1  | 2026-12-21T18:33:56Z [worker] 01545742df4647929addbe0515aa6408 termina código=0
ffmpeg-1  | 2026-12-21T18:33:56Z [worker] 59cb4242456b4ca19148c43976d66c8c empieza ffprobe (10 argumentos)
ffmpeg-1  | 2026-12-21T18:33:57Z [worker] 59cb4242456b4ca19148c43976d66c8c termina código=0
ffmpeg-1  | 2026-12-21T18:33:57Z [worker] 7ee754feaaa7453cb3cae4139bc6904e empieza ffprobe (10 argumentos)
ffmpeg-1  | 2026-12-21T18:33:57Z [worker] 7ee754feaaa7453cb3cae4139bc6904e termina código=0
```

</details>

⏺ Experimento hecho en Docker (worker). Pruebo también los tests dentro de Docker y `/video/gop` con BBB entero para conocer el límite.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && curl -s -o media/ex9_bbb_full.json -w "gop bbb.mp4 completo: HTTP %{http_code} %{size_download} B %{time_total}s\n" -F "file=@media/bbb.mp4" localhost:8000/video/gop; head -c 200 media/ex9_bbb_full.json; echo; docker compose run --rm api pytest -q tests/test_video_gop.py tests/test_api_video_gop.py --no-cov 2>&1 | tail -3
```

<details><summary>resultado</summary>

```text
gop bbb.mp4 completo: HTTP 200 1006088 B 1.722061s
{"sequence":"IPPPPPPPPPPPIPPPPPPPPPPPIPPPPPPPPPPPIPPPPPPPPPPPIPPPPPPPPPPPIPPPPPPPPPPPIPPPPPPPPPPPIPPPPPPPPPPPIPPPPPPPPPPPIPPPPPPPPPPPIPPPPPPPPPPPIPPPPPPPPPPPIPPPPPPPPPPPIPPPPPPPPPPPIPPPPPPPPPPPIPPPPPP
 Container practice1-api-run-b978a5350e6b Created 
..........ss.....................                                        [100%]
31 passed, 2 skipped in 4.15s
```

</details>

⏺ Todo en Docker funciona (los 2 skip son los tests del service con ffmpeg local, como en ex8). Paro Docker, guardo los JSON y miro fotogramas.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && docker compose down 2>&1 | tail -1
source .venv/bin/activate && python - <<'EOF'
import json, os, shutil
nombres = ["original", "g12_bf0", "g12_bf2", "g48_bf2", "g250_bf3"]
for n in nombres:
    d = json.load(open(f"media/ex9_{n}.json"))
    shutil.copy(f"media/ex9_{n}.json", f"results/s2/ex9/{n}.json")
    s = d["summary"]; b = s["by_type"]
    mp4 = os.path.getsize(f"media/ex9_{n}.mp4")
    f = lambda t: "—" if b[t]["avg_size"] is None else f'{b[t]["avg_size"]:,.1f}'.replace(",", " ")
    gl = sorted(set(s["gop_lengths"]))
    print(f'| {n} | {mp4:,} B | {s["total_size"]:,} B | {s["total_frames"]} | {b["I"]["count"]} / {b["P"]["count"]} / {b["B"]["count"]} | {f("I")} | {f("P")} | {f("B")} | {gl} | `{d["sequence"][:30]}` |'.replace(",", " "))
EOF
ls -la results/s2/ex9; for n in g12_bf0 g250_bf3; do ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,profile,width,height,nb_frames,has_b_frames -of csv=p=0 media/ex9_$n.mp4; done
ffmpeg -v error -y -ss 10 -i media/ex9_g250_bf3.mp4 -frames:v 1 media/ex9_g250_bf3_t10.png; ffmpeg -v error -y -ss 10 -i media/ex9_g12_bf0.mp4 -frames:v 1 media/ex9_g12_bf0_t10.png
```

<details><summary>resultado</summary>

```text
 Network practice1_default Removed 
| original | 2 054 511 B | 1 640 359 B | 480 | 40 / 440 / 0 | 15 829.0 | 2 289.1 | — | [12] | `IPPPPPPPPPPPIPPPPPPPPPPPIPPPPP` |
| g12_bf0 | 1 089 664 B | 757 257 B | 480 | 40 / 440 / 0 | 11 315.4 | 692.4 | — | [12] | `IPPPPPPPPPPPIPPPPPPPPPPPIPPPPP` |
| g12_bf2 | 1 051 697 B | 717 024 B | 480 | 40 / 235 / 205 | 11 764.5 | 859.4 | 217.0 | [12] | `IBBPBBPBBPBPIPBPPBBPBBPPIBBPBB` |
| g48_bf2 | 843 713 B | 509 248 B | 480 | 10 / 240 / 230 | 11 904.0 | 1 416.3 | 218.7 | [48] | `IBBPBBPBBPBPBPBPPBBPBBPBBPBBPB` |
| g250_bf3 | 770 979 B | 435 826 B | 480 | 2 / 221 / 257 | 8 694.5 | 1 606.4 | 246.7 | [230  250] | `IBBBPBBPBPBPBPBPPBBBPBBPBBBPBB` |
total 320
drwxr-xr-x@ 7 juliocaballerocarrion  staff    224 Dec 21 19:34 .
drwxr-xr-x@ 3 juliocaballerocarrion  staff     96 Dec 21 19:33 ..
-rw-r--r--@ 1 juliocaballerocarrion  staff  32310 Dec 21 19:34 g12_bf0.json
-rw-r--r--@ 1 juliocaballerocarrion  staff  32289 Dec 21 19:34 g12_bf2.json
-rw-r--r--@ 1 juliocaballerocarrion  staff  32075 Dec 21 19:34 g250_bf3.json
-rw-r--r--@ 1 juliocaballerocarrion  staff  32137 Dec 21 19:34 g48_bf2.json
-rw-r--r--@ 1 juliocaballerocarrion  staff  32639 Dec 21 19:34 original.json
h264,High,320,180,0,480
h264,High,320,180,2,480
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex9_g250_bf3_t10.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex9_g12_bf0_t10.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

⏺ Los dos fotogramas (t = 10 s) se ven bien, el BBB normal. Miro el audio para anotar en la tabla qué incluye el tamaño del MP4.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && for n in original g12_bf0 g250_bf3; do echo -n "$n: "; ffprobe -v error -show_entries stream=codec_type,codec_name,bit_rate -of csv=p=0 media/ex9_$n.mp4 | tr '\n' ' '; echo; done; grep -n "histogram" README.md | head; tail -40 S2_RESULTS.md | head -15; tail -5 S2_RESULTS.md
```

<details><summary>resultado</summary>

```text
original: h264,video,656143 aac,audio,160874 
g12_bf0: h264,video,302902 aac,audio,128190 
g250_bf3: h264,video,174330 aac,audio,128190 
28:| `POST /video/histogram` | El vídeo (escalado a 640x360 sin deformar) con su histograma Y, U, V al lado (filtro `histogram`; siempre se mide en YUV, aunque la entrada sea RGB). Tiene que procesarse en < 30 s (~40 s de vídeo a 320x180) | vídeo (máx. 100 MB) | MP4 896x360 (H.264, sin audio) |
- V > 128 tira a rojo y V < 128 a verde.

BBB es poco saturado (cielo claro, nubes pastel, sombras grises), así que
la mayoría de píxeles tiene poco color. En la captura, el 88 % de U está
a menos de 16 de 128 y U solo usa 102–137 de su rango (16–240), mientras
que Y usa 85–229. Aun así se ven detalles:

- V tiene un pico en **146** (> 128): son las **nubes rosas** (algo de
  rojo).
- U tiene la moda en 119 (< 128): los árboles verde-amarillos.
- A los 17 s, U se va hacia **154**: es el **cielo azul** detrás del
  pájaro.

**Relación con la compresión.** Esto explica por qué el submuestreo de
croma del ex3 apenas se nota. U y V tienen mucha menos información que Y
|---|---|---|
| `media/no_video.txt` | local y Docker | 400 `El archivo no es un vídeo válido o está corrupto.` |
| archivo vacío | local y Docker | 400 `El archivo está vacío.` |
| sin `file` | local | 422 |
| vídeo demasiado largo (60 s) | Docker | 500 (timeout del worker) |
```

</details>

⏺ Ahora README, `S2_RESULTS.md` (solo datos) y `PROMPTS.md`.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 15,32p README.md; grep -n "histogram" README.md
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
| `POST /video/resize` | Cambia la resolución de un vídeo a `width`x`height` exactos (con ffmpeg; si la proporción cambia, se deforma) | vídeo (máx. 100 MB) + `width` (16..960, par) + `height` (16..540, par) | MP4 (H.264 + AAC) |
| `POST /video/chroma` | Recodifica un vídeo en H.264 con el submuestreo de croma elegido (mismos ajustes en los tres modos; 4:4:4 y 4:2:2 no se ven en muchos navegadores) | vídeo (máx. 100 MB) + `mode` (`4:4:4`, `4:2:2` o `4:2:0`) | MP4 (H.264 `yuv444p`/`yuv422p`/`yuv420p` + AAC) |
| `POST /video/info` | Lee un vídeo con ffprobe y devuelve sus datos principales: contenedor, duración, tamaño, bitrate; codec, profile, level, tamaño, fps, `pix_fmt` y fotogramas del vídeo; codec, frecuencia, canales y bitrate del audio (lo que ffprobe no dé sale `null`) | vídeo (máx. 100 MB) | JSON |
| `POST /video/bbb-container` | Recorta el vídeo a 20 s y lo empaqueta en un MP4 con 4 pistas: el vídeo original sin recodificar + audio AAC mono + MP3 estéreo 96 kb/s + AC3 192 kb/s (un solo comando de ffmpeg; el vídeo tiene que tener audio) | vídeo (máx. 100 MB) + `start` (segundos, >= 0, por defecto 0) | MP4 (4 pistas) |
| `POST /video/tracks` | Cuenta las pistas del archivo con ffprobe y da el tipo (video/audio/subtitle/data) y el códec de cada una, con idioma, título, canales o tamaño si aplica, y un resumen por tipo (`{"video": 1, "audio": 3}`) | vídeo (máx. 100 MB) | JSON |
| `POST /video/motion-vectors` | Dibuja sobre el vídeo la rejilla de macroblocks (16x16) y los vectores de movimiento que guardó el encoder (`codecview`; un bloque quieto sale como un punto). Solo códecs que exportan vectores (H.264, MPEG-2, MPEG-4 Part 2); tiene que procesarse en < 30 s (~20 s de vídeo a 320x180 va sobrado) | vídeo (máx. 100 MB) | MP4 (H.264, sin audio) |
| `POST /video/histogram` | El vídeo (escalado a 640x360 sin deformar) con su histograma Y, U, V al lado (filtro `histogram`; siempre se mide en YUV, aunque la entrada sea RGB). Tiene que procesarse en < 30 s (~40 s de vídeo a 320x180) | vídeo (máx. 100 MB) | MP4 896x360 (H.264, sin audio) |

La documentación interactiva (Swagger) está en **http://localhost:8000/docs**: desde ahí se puede probar todo sin escribir ningún comando.

## Arquitectura
28:| `POST /video/histogram` | El vídeo (escalado a 640x360 sin deformar) con su histograma Y, U, V al lado (filtro `histogram`; siempre se mide en YUV, aunque la entrada sea RGB). Tiene que procesarse en < 30 s (~40 s de vídeo a 320x180) | vídeo (máx. 100 MB) | MP4 896x360 (H.264, sin audio) |
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python3 - <<'EOF'
p="README.md"; s=open(p).read()
linea='| `POST /video/histogram` | El vídeo (escalado a 640x360 sin deformar) con su histograma Y, U, V al lado (filtro `histogram`; siempre se mide en YUV, aunque la entrada sea RGB). Tiene que procesarse en < 30 s (~40 s de vídeo a 320x180) | vídeo (máx. 100 MB) | MP4 896x360 (H.264, sin audio) |\n'
nuevo=linea+'''| `POST /video/gop` | Explorador de GOP: tipo (I/P/B) y tamaño de cada fotograma con `ffprobe -show_frames`, la secuencia como texto (`"IBBP..."`) y un resumen (número y tamaño medio de I, P y B, posiciones de los I y longitud de cada GOP) | vídeo (máx. 100 MB) | JSON |
| `POST /video/gop-encode` | Recodifica el vídeo con `libx264`, GOP máximo `g` y hasta `bf` fotogramas B seguidos, con `-sc_threshold 0` (los I salen solo cada `g`). Tiene que codificarse en < 30 s (20 s de BBB tardan ~3 s en Docker) | vídeo (máx. 100 MB) + `g` (1..600) + `bf` (0..16) | MP4 (H.264 + AAC) |
'''
assert linea in s; s=s.replace(linea,nuevo); open(p,"w").write(s)
EOF
git add README.md && git commit -q -m "docs: document POST /video/gop and /video/gop-encode in README

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline | head -1
```

<details><summary>resultado</summary>

```text
3cd423e docs: document POST /video/gop and /video/gop-encode in README
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> S2_RESULTS.md <<'EOF'

## Ejercicio 9 – Explorador de GOP

Endpoints:

- `POST /video/gop` (`file`): JSON con `sequence`, `frames` (`n`, `type`,
  `size`, `key_frame`, `time`) y `summary` (`total_frames`, `total_size`,
  `by_type` con `count` / `avg_size` / `total_size` de I, P y B,
  `i_positions`, `gop_lengths`).
- `POST /video/gop-encode` (`file` + `g` 1..600 + `bf` 0..16): MP4
  recodificado.

Comandos:

```text
ffprobe -v error -select_streams v:0 -show_frames -show_entries frame=pict_type,pkt_size,key_frame,best_effort_timestamp_time -print_format json entrada
ffmpeg -y -i entrada -map 0:v:0 -map 0:a:0? -c:v libx264 -g <g> -bf <bf> -sc_threshold 0 -pix_fmt yuv420p -c:a aac salida.mp4
```

Vídeo de prueba: `media/bbb_20s.mp4` (Big Buck Bunny, 20 s, 320x180,
24 fps, H.264 Constrained Baseline + AAC, 2 054 511 bytes). Todo hecho a
través de la API en Docker (`docker compose up`, el worker de FFmpeg
ejecuta ffmpeg y ffprobe):

```text
$ curl -F "file=@media/bbb_20s.mp4" -F g=12 -F bf=2 -o media/ex9_g12_bf2.mp4 http://localhost:8000/video/gop-encode
$ curl -F "file=@media/ex9_g12_bf2.mp4" -o results/s2/ex9/g12_bf2.json http://localhost:8000/video/gop
```

JSON completos (con la lista de fotogramas, ~32 KB cada uno):
`results/s2/ex9/original.json`, `g12_bf0.json`, `g12_bf2.json`,
`g48_bf2.json`, `g250_bf3.json`.

### Resultados

- *Tamaño MP4*: el archivo entero (vídeo + audio + contenedor).
- *Bytes de vídeo*: `summary.total_size`, la suma de `pkt_size` de los
  480 fotogramas.
- Tamaños medios en bytes. GOP: valores distintos de `gop_lengths`.

| Combinación | Tamaño MP4 | Bytes de vídeo | I / P / B | Media I | Media P | Media B | GOP | Primeros 30 fotogramas |
|---|---:|---:|---|---:|---:|---:|---|---|
| original (sin recodificar) | 2 054 511 B | 1 640 359 B | 40 / 440 / 0 | 15 829,0 | 2 289,1 | — | 12 | `IPPPPPPPPPPPIPPPPPPPPPPPIPPPPP` |
| `g=12, bf=0` | 1 089 664 B | 757 257 B | 40 / 440 / 0 | 11 315,4 | 692,4 | — | 12 | `IPPPPPPPPPPPIPPPPPPPPPPPIPPPPP` |
| `g=12, bf=2` | 1 051 697 B | 717 024 B | 40 / 235 / 205 | 11 764,5 | 859,4 | 217,0 | 12 | `IBBPBBPBBPBPIPBPPBBPBBPPIBBPBB` |
| `g=48, bf=2` | 843 713 B | 509 248 B | 10 / 240 / 230 | 11 904,0 | 1 416,3 | 218,7 | 48 | `IBBPBBPBBPBPBPBPPBBPBBPBBPBBPB` |
| `g=250, bf=3` | 770 979 B | 435 826 B | 2 / 221 / 257 | 8 694,5 | 1 606,4 | 246,7 | 250, 230 | `IBBBPBBPBPBPBPBPPBBBPBBPBBBPBB` |

Posiciones de los I: original y `g=12` → 0, 12, 24, … 468;
`g=48` → 0, 48, 96, … 432; `g=250` → 0, 250.

Audio (ffprobe): el original lleva AAC a 160 874 b/s; las versiones
recodificadas, AAC a 128 190 b/s (el encoder AAC de ffmpeg por defecto).
Bitrate del vídeo según ffprobe: original 656 143 b/s, `g=12, bf=0`
302 902 b/s, `g=250, bf=3` 174 330 b/s.

Tiempos en Docker (worker con 1 CPU): `/video/gop-encode` 2,3–3,1 s por
combinación; `/video/gop` 0,6 s. `/video/gop` con `media/bbb.mp4` entero
(10 min, 14 315 fotogramas): HTTP 200 en 1,7 s, JSON de ~1 MB.

### Explicación (Julio, sin IA)

_PENDIENTE: este párrafo lo escribe Julio sin IA._
EOF
python3 -c "import json;d=json.load(open('media/ex9_bbb_full.json'));print(d['summary']['total_frames'])"
```

<details><summary>resultado</summary>

```text
14315
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && git add S2_RESULTS.md results/s2/ex9/original.json results/s2/ex9/g12_bf0.json results/s2/ex9/g12_bf2.json results/s2/ex9/g48_bf2.json results/s2/ex9/g250_bf3.json && git commit -q -m "docs: add ex9 GOP explorer results

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline | head -1; grep -n "^## Ejercicio 8" -A8 PROMPTS.md | head -12
```

<details><summary>resultado</summary>

```text
1bb83f2 docs: add ex9 GOP explorer results
1794:## Ejercicio 8 – README + arquitectura
1795-
1796-Herramienta: Claude (Opus 5.5) en la app de Claude, con acceso a la carpeta
1797-del repo, en mi rama `Carrascal`.
1798-
1799-### Prompt
1800-
1801-Mi mensaje fue *"vamos ya con el 8"*. Igual que en el ex7, la IA dejó por
1802-escrito el encargo que iba a seguir (no es un mensaje mío, pero es lo que
--
3651:## Ejercicio 8 – Histograma YUV
3652-
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 3651,3680p PROMPTS.md
```

<details><summary>resultado</summary>

```text
## Ejercicio 8 – Histograma YUV

### Prompt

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
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> PROMPTS.md <<'EOF'

## Ejercicio 9 – Explorador de GOP

### Prompt

<!-- PROMPT_EX9 -->

### Log del agente

[agent_logs/ex9_gop.md](agent_logs/ex9_gop.md)

### Qué hizo la IA

- `services/video_gop.py`:
  - `analyze_gop` ejecuta `ffprobe -select_streams v:0 -show_frames -show_entries frame=pict_type,pkt_size,key_frame,best_effort_timestamp_time -print_format json`, con `run_ffprobe`.
  - `summarize_gop` es una función pura. Monta la secuencia (`"IBBP..."`), la lista de fotogramas y el resumen: número, tamaño medio y total de I, P y B; posiciones de los I; longitud de cada GOP.
  - `encode_gop` recodifica con `libx264 -g <g> -bf <bf> -sc_threshold 0`, con `run_ffmpeg`.
- `app/routers/video.py`:
  - `POST /video/gop` (`response_model=VideoGopOut`) reutiliza el flujo de solo ffprobe del ex6 (`_analizar_con_ffprobe`), con un 400 nuevo para "sin fotogramas de vídeo".
  - `POST /video/gop-encode` (`g` 1..600, `bf` 0..16, 422 fuera de rango) reutiliza `_procesar_video`.
  - Los modelos nuevos están en `app/schemas.py`.
- Tests: `tests/test_video_gop.py` (JSON a mano, comando parcheado y ffmpeg de verdad con `testsrc`) y `tests/test_api_video_gop.py` (endpoints, 400/422/500, OpenAPI).
- Experimento vía la API en Docker con `media/bbb_20s.mp4`: original, `g=12,bf=0`, `g=12,bf=2`, `g=48,bf=2` y `g=250,bf=3`. Los JSON están en `results/s2/ex9/` y la tabla en `S2_RESULTS.md`. Ahí solo hay datos: el párrafo de explicación queda marcado como PENDIENTE para Julio.
- Commits:
  - `feat(services): read frame types and sizes and re-encode with a fixed GOP`
  - `feat(api): add POST /video/gop and POST /video/gop-encode`
  - `docs: document POST /video/gop and /video/gop-encode in README`
  - `docs: add ex9 GOP explorer results`
  - y este (`docs: add S2 ex9 section to PROMPTS.md`).

### Decisiones

- **Tipos de fotograma por `pict_type`, no por `key_frame`.** Las posiciones de los I y los GOP salen de `pict_type == "I"`, que es lo que pide el enunciado. `key_frame` va en cada fotograma por si se quiere comparar. Con `-sc_threshold 0` y GOP cerrado (lo normal en libx264) coinciden: lo comprueba un test.
- **Orden de presentación.** `ffprobe -show_frames` da los fotogramas decodificados, en el orden en que se muestran. Por eso la secuencia sale `IBBP` y no `IPBB` (el orden del archivo). `n` es la posición en ese orden.
- **El último GOP cuenta hasta el final del vídeo** (con `g=250` salen 250 y 230). Si hubiera fotogramas antes del primer I, no contarían como GOP.
- **Tipos raros** (`?`, `SI`, `SP`, `BI`): salen en la secuencia (1 carácter por fotograma, la primera letra) y en la lista, pero el resumen solo tiene I, P y B. Ese resumen siempre tiene las tres claves, con `avg_size: null` si no hay ninguno de ese tipo.
- **Añadí `total_size` por tipo y en total** (no lo pedía el enunciado). El tamaño del MP4 incluye el audio, y el original lleva AAC a 160 kb/s mientras que lo recodificado va a 128 kb/s. Con la suma de `pkt_size` los vídeos se pueden comparar sin el audio. En la tabla salen las dos columnas.
- **Rangos de `/video/gop-encode`:**
  - `g` de 1 a 600: 1 es todo I; 600 son 25 s a 24 fps, más que el recorte de 20 s.
  - `bf` de 0 a 16: 16 es el máximo de libx264.
  - No se limita por tiempo: 20 s de BBB tardan unos 3 s en Docker.
- **El resto de la recodificación es como en el ex2**: CRF 23, preset medium, `yuv420p`, audio a AAC si lo hay (`-map 0:a:0?`). No se fija la calidad de otra forma, porque el enunciado solo pide cambiar `g` y `bf`.
- **No se añade gráfica**: el *Deliver* dice "JSON o gráfica" y van los JSON completos (unos 32 KB cada uno; no hizo falta quitar la lista de fotogramas).
- **No se cambia ningún límite.** `/video/gop` con BBB entero (14 315 fotogramas) tarda 1,7 s en Docker y devuelve un JSON de unos 1 MB.

### Qué tuve que arreglar a mano

### Cómo lo he verificado

```text
# --- Tests y estilo ---
$ python -m pytest -v
tests/test_api_video_gop.py ... 21 PASSED
tests/test_video_gop.py ... 12 PASSED
services/video_gop.py            44      1    98%   95
TOTAL                          1092      6    99%
Required test coverage of 70% reached. Total coverage: 99.45%
======================= 575 passed, 1 skipped in 12.31s ========================
$ flake8 app services tests
(sin errores)

# --- Local (uvicorn --port 8000, ffmpeg 9.1 del Mac) ---
$ curl -F "file=@media/bbb_20s.mp4" localhost:8000/video/gop
gop original: HTTP 200 32639 B 0.098303s
IPPPPPPPPPPPIPPPPPPPPPPPIPPPPP {'I': {'count': 40, 'avg_size': 15829.0, ...}, 'P': {'count': 440, 'avg_size': 2289.1, ...}, 'B': {'count': 0, 'avg_size': None, ...}}
$ curl -F "file=@media/bbb_20s.mp4" -F g=12 -F bf=2 localhost:8000/video/gop-encode
gop-encode g=12 bf=2: HTTP 200 video/mp4 1051475 B 0.248374s
$ curl ... -F g=0 -F bf=2 ...   {"detail":[{"type":"greater_than_equal","loc":["body","g"],...}]}  HTTP 422
$ curl ... -F g=12 -F bf=20 ... {"detail":[{"type":"less_than_equal","loc":["body","bf"],...}]}   HTTP 422
$ curl -F "file=@media/no_video.txt" .../video/gop          {"detail":"El archivo no es un vídeo válido o está corrupto."} HTTP 400
$ curl -F "file=@media/no_video.txt" -F g=12 -F bf=2 .../video/gop-encode   (mismo 400)
(uvicorn parado al acabar)

# --- Docker (docker compose up --build -d) ---
encode g12_bf0: HTTP 200 video/mp4 1089664 B 2.339640s
encode g12_bf2: HTTP 200 video/mp4 1051697 B 2.627482s
encode g48_bf2: HTTP 200 video/mp4 843713 B 3.089633s
encode g250_bf3: HTTP 200 video/mp4 770979 B 3.094021s
gop original: HTTP 200 32639 B 0.574810s
gop g12_bf0: HTTP 200 32310 B 0.602578s
gop g12_bf2: HTTP 200 32289 B 0.612747s
gop g48_bf2: HTTP 200 32137 B 0.602962s
gop g250_bf3: HTTP 200 32075 B 0.587790s
no_video.txt -> 400 en los dos endpoints; g=601 -> 422
gop bbb.mp4 completo: HTTP 200 1006088 B 1.722061s
$ docker compose logs ffmpeg | tail
[worker] 8484d8929d27... empieza ffmpeg (20 argumentos)   termina código=0   (gop-encode)
[worker] af108511f425... empieza ffmpeg (11 argumentos)   termina código=0   (check_video)
[worker] 5439b36e4651... empieza ffprobe (10 argumentos)  termina código=0   (/video/gop)
[worker] 12389c4e7483... empieza ffprobe (10 argumentos)  termina código=1   (no_video.txt)
$ docker compose run --rm api pytest -q tests/test_video_gop.py tests/test_api_video_gop.py --no-cov
31 passed, 2 skipped in 4.15s   (los 2 skip: tests del service con ffmpeg local; la imagen de la API no lo tiene)
$ docker compose down

# --- Salidas comprobadas ---
$ ffprobe -show_entries stream=codec_name,profile,width,height,has_b_frames,nb_frames
ex9_g12_bf0.mp4:  h264,High,320,180,0,480
ex9_g250_bf3.mp4: h264,High,320,180,2,480
Fotogramas de t = 10 s de g12_bf0 y g250_bf3 (media/ex9_*_t10.png), mirados con Read:
el prado con los árboles de BBB, se ven bien, sin artefactos visibles a 320x180.
```
EOF
git add PROMPTS.md && git commit -q -m "docs: add S2 ex9 section to PROMPTS.md

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git status --short && git log --oneline | head -5
```

<details><summary>resultado</summary>

```text
?? .coverage
651bf45 docs: add S2 ex9 section to PROMPTS.md
1bb83f2 docs: add ex9 GOP explorer results
3cd423e docs: document POST /video/gop and /video/gop-encode in README
cedee89 feat(api): add POST /video/gop and POST /video/gop-encode
33f4810 feat(services): read frame types and sizes and re-encode with a fixed GOP
```

</details>

⏺ ## Ejercicio 9 – Explorador de GOP: terminado

Los dos endpoints funcionan, en local y en Docker. Los tests pasan (575 passed, 1 skipped; cobertura 99,45 %) y `flake8` no da errores. El párrafo de explicación de `S2_RESULTS.md` está marcado como **PENDIENTE** para que lo escribas tú sin IA. No he escrito ninguna interpretación en el repo.

### 1. Lo hecho y los commits

- **`POST /video/gop`** (`services/video_gop.py`, con `run_ffprobe`). Devuelve en JSON:
  - `sequence`: el tipo de cada fotograma como texto.
  - `frames`: por cada uno, `n`, `type`, `size`, `key_frame` y `time`.
  - `summary`: número, tamaño medio y total de I, P y B, las posiciones de los I (`i_positions`) y la longitud de cada GOP (`gop_lengths`).
- **`POST /video/gop-encode`**: recodifica con `libx264 -g <g> -bf <bf> -sc_threshold 0` y devuelve el MP4. Acepta `g` de 1 a 600 y `bf` de 0 a 16; fuera de ese rango da 422.
- **Experimento**: lo hice a través de la API en Docker con `bbb_20s.mp4`. Los 5 JSON están en `results/s2/ex9/` y la tabla en `S2_RESULTS.md`.
- **Tests**: 33 nuevos, entre los dos archivos.
- **Commits**:
  - `33f4810 feat(services): read frame types and sizes and re-encode with a fixed GOP`
  - `cedee89 feat(api): add POST /video/gop and POST /video/gop-encode`
  - `3cd423e docs: document POST /video/gop and /video/gop-encode in README`
  - `1bb83f2 docs: add ex9 GOP explorer results`
  - `651bf45 docs: add S2 ex9 section to PROMPTS.md`

Los datos del experimento:

| Combinación | MP4 | Bytes de vídeo | I / P / B | Media I | Media P | Media B |
|---|---:|---:|---|---:|---:|---:|
| original | 2 054 511 | 1 640 359 | 40/440/0 | 15 829 | 2 289 | — |
| g=12, bf=0 | 1 089 664 | 757 257 | 40/440/0 | 11 315 | 692 | — |
| g=12, bf=2 | 1 051 697 | 717 024 | 40/235/205 | 11 765 | 859 | 217 |
| g=48, bf=2 | 843 713 | 509 248 | 10/240/230 | 11 904 | 1 416 | 219 |
| g=250, bf=3 | 770 979 | 435 826 | 2/221/257 | 8 695 | 1 606 | 247 |

### 2. Problemas y dudas

- **El audio cambia al recodificar**: el original lleva AAC a 160 kb/s y lo recodificado a 128 kb/s. Por eso el tamaño del MP4 no compara solo el vídeo. Añadí `total_size` (la suma de `pkt_size`, el tamaño de cada fotograma comprimido) para comparar solo el vídeo. No lo pedía el enunciado; está apuntado en *Decisiones*.
- **El original no es un punto de partida justo**: está en Constrained Baseline, sin B, y con otra calidad que libx264 con CRF 23. La comparación limpia es entre las recodificadas.
- **`bf` es un máximo**: con `bf=2` libx264 a veces pone 1 B o ninguno (se ve en `IBBPBBPBPBP…`).
- **Un tropiezo durante la prueba**: el primer bucle de `curl` dio 422 porque zsh no partía las variables y `g` llegaba vacío. Lo repetí con `bash`. Al menos sirvió para ver que la validación funciona.
- **Lo que no he hecho**: no he añadido ninguna gráfica (el *Deliver* acepta JSON) ni he cambiado ningún límite. `/video/gop` con BBB entero, 14 315 fotogramas, tarda 1,7 s en Docker.

### 3. EXPLÍCAMELO TODO

**Tipos de fotograma.** Un vídeo comprimido no guarda cada imagen entera, porque dos fotogramas seguidos son casi iguales (redundancia temporal).
- **I (Intra)**: se codifica solo, como un JPEG (DCT por bloques, cuantización y entropía). Es el más caro, pero se puede decodificar sin nada más.
- **P (Predicted)**: cada macroblock busca en un fotograma *anterior* ya decodificado el bloque que más se le parece. Guarda el **vector de movimiento** (lo que viste en el ex7) más el **residuo**, que es la diferencia, transformada y cuantizada. Si la escena se mueve poco, el residuo es casi cero y ocupa poquísimo.
- **B (Bi-predicted)**: puede usar un fotograma de *antes* y otro de *después*, y hasta promediarlos. Predice mejor, así que ocupa menos. A cambio, el encoder tiene que codificar primero el fotograma "de después". Por eso el orden en el archivo (decodificación: `I P B B`) no es el de presentación (`I B B P`). ffprobe con `-show_frames` te lo da en orden de presentación.

**GOP (Group of Pictures).** Es el trozo que va desde un I hasta el siguiente. Cada I (aquí IDR, porque el GOP es cerrado) es un punto donde se puede empezar a decodificar. Ahí es donde saltas al hacer *seek* y donde se recupera la imagen si se pierden datos: un error en un P se arrastra hasta el siguiente I.

**Los argumentos de FFmpeg.**
- `-g N`: como mucho N fotogramas entre dos I. Un GOP corto da más I (más bytes), pero *seek* más rápido y más resistencia a errores. Un GOP largo comprime más.
- `-bf N`: máximo de B seguidos. libx264 decide con `b-adapt` cuántos pone de verdad en cada sitio.
- `-sc_threshold 0`: libx264 detecta los cambios de escena y mete un I extra cuando hay un corte, porque predecir desde un plano distinto no sirve. Con 0 se desactiva: los I salen solo cada `g`. Así los GOP son fijos y las combinaciones se comparan sin que los cortes de BBB lo enreden.
- En ffprobe:
  - `-select_streams v:0`: solo el vídeo.
  - `-show_frames`: decodifica y da una entrada por fotograma.
  - `-show_entries frame=pict_type,pkt_size,…`: solo esos campos. `pkt_size` es lo que ocupa ese fotograma comprimido.

**Qué mirar en tu tabla (los datos, no la conclusión).** Compara:
- la media de I con la de P y la de B;
- cómo cambian los bytes de vídeo al pasar de `bf=0` a `bf=2` con el mismo `g`;
- qué pasa de `g=12` a `g=48` y a `g=250`;
- por qué la media de P *sube* cuando el GOP es más largo. Pista: está más lejos del último I, y hay menos P "baratos" justo detrás de un I limpio.

Eso es lo que te toca explicar a ti.

**Preguntas que te podría hacer el profe:**

1. *¿Por qué un B ocupa menos que un P?* Puede predecir desde un fotograma pasado y otro futuro, y promediar los dos. Así cubre zonas que se descubren (lo que aparece detrás de un objeto que se mueve) y reduce el ruido, con lo que el residuo es menor. Además, normalmente ningún otro fotograma se predice desde él, así que el encoder lo cuantiza más fuerte sin que el error se propague.
2. *Si un GOP largo comprime más, ¿por qué no usar siempre `g=250` o más?* Hay menos puntos de acceso aleatorio, el *seek* es más lento y un error de transmisión se arrastra más tiempo. En streaming además se necesitan I con regularidad para cortar segmentos (HLS/DASH, de 2 a 6 s) y para que un espectador nuevo pueda empezar a ver.
3. *¿Para qué sirve `-sc_threshold 0` y cuándo NO lo usarías?* Sirve para tener GOP fijos (experimentos, segmentos de streaming alineados). En una codificación normal es mejor dejar la detección de escena: en un corte, un P tendría que codificar casi toda la imagen como residuo y saldría más caro y peor que un I.

*Fin del turno · 319 s · 28 pasos · success*

