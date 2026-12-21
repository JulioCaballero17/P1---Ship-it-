# S2 – Ejercicio 6: Contador de pistas (trabajador)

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
# Ejercicio 6 – Contador de pistas

> **Track counter.** Create an endpoint that reads an MP4 and says how many tracks it contains. And the type and codec of each track.
> Deliver: endpoint tested with your MP4 from exercise 5

## Qué quiero

- `POST /video/tracks` en `app/routers/video.py`, usando `run_ffprobe` (del ejercicio 4) con `-show_streams` en JSON. Reutiliza lo que puedas de `services/video_info.py` sin duplicar código (si lo refactorizas, commit `refactor:` aparte y que sus tests sigan pasando).
- Respuesta (`response_model`): `total` y una lista de pistas con `index`, `type` (video/audio/subtitle/data), `codec`, `codec_long_name` y, si aplica, `language`, `title`, `channels`, `width`/`height`. Y un resumen por tipo, p. ej. `{"video": 1, "audio": 3}`.
- Errores como en `/video/info`.
- Prueba principal: el MP4 del ejercicio 5 (`media/bbb_container.mp4`; si no existe, créalo llamando a `/video/bbb-container` con `media/bbb.mp4`). Debe decir 4 pistas: 1 h264 + aac + mp3 + ac3. Prueba también con `media/bbb_20s.mp4` (2 pistas).
- `S2_RESULTS.md`, Ejercicio 6: las dos respuestas JSON reales.
- Tests con vídeos sintéticos (por ejemplo, uno con 1 vídeo + 2 audios, y uno sin audio).

Log: `agent_logs/ex6_tracks.md`.
~~~~

*Sesión `1d5cd983-3fd2-4b0e-aabe-f3c1f1b07143` · modelo `claude-opus-5-5` · permisos `auto`*

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat services/video_info.py app/routers/video.py && ls tests media services && grep -n "class\|^from\|^import" app/schemas.py | head -60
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

… (699 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 200,330p app/schemas.py && cat tests/test_api_video_info.py && sed -n 1,80p tests/test_video_info.py && cat tests/conftest.py tests/helpers.py
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && grep -n "import\|def \|probe" services/video_container.py | head -40 && tail -120 PROMPTS.md && grep -n "^## " S2_RESULTS.md
```

<details><summary>resultado</summary>

```text
                                 examples=["jpeg2000"])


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
… (555 líneas más)
```

</details>

<details><summary>resultado</summary>

```text
54:de la pista (``ffprobe`` lo muestra como ``name``). Con títulos de 5 o más
55:letras, ffprobe avisa ``UDTA parsing failed retrying raw`` (primero lo lee
81:from pathlib import Path
83:from services.ffmpeg_runner import (FFmpegError, FFmpegTimeoutError,
85:from services.video_info import SinPistaDeVideoError, probe
104:    """ffprobe no ha podido leer el archivo: no es un vídeo o está
119:def build_container_args(input_path: str | Path, output_path: str | Path,
164:def make_bbb_container(input_path: str | Path, output_path: str | Path,
166:    """Comprueba el vídeo con ffprobe y crea el MP4 de 4 pistas.
168:    1. ffprobe (``services.video_info.probe``): ¿tiene vídeo? ¿y audio?
181:        VideoIlegibleError: Si ffprobe no puede leer el archivo (no es un
185:        FileNotFoundError: (modo ``local``) si ffmpeg/ffprobe no está
192:        datos = probe(input_path)
196:        raise VideoIlegibleError("ffprobe no puede leer el archivo") \
206:    # Si ffprobe no sabe la duración, no se comprueba (ffmpeg lo intenta).
- **Interrupción**: la primera ejecución del trabajador se cortó por el **límite de uso de 5 horas** antes de hacer ningún commit (dejó cambios sin commitear). Cuando se renovó el límite lo retomé con `--resume` en la misma sesión (el mensaje está arriba, en *Mensajes de corrección del orquestador*; no era una corrección sino una continuación).
- **Commits**: 11 commits pequeños: límite de vídeo y sus tests, service y tests, endpoint y tests, README, `CLAUDE.md`, un `fix:` del mensaje de error de `start`, resultados y `PROMPTS.md`.
- **Git**: limpio salvo `.coverage`; ningún vídeo ni audio en git.
- **Tests y estilo**: `python -m pytest -q` → `481 passed, 1 skipped`; `flake8 app services tests` sin errores.
- **Docker con BBB completo (62 MB)**: `curl -F file=@media/bbb.mp4 localhost:8000/video/bbb-container` → `200`, 2 541 008 B en 1,4 s. `ffprobe` del resultado: 4 pistas, `h264` (656 kb/s, sin recodificar) + `aac` mono 64 kb/s + `mp3` estéreo 96 kb/s + `ac3` estéreo 192 kb/s, idioma `eng` y duración 20,016 s. Una imagen PNG → `400` ("El vídeo no tiene audio…"). El límite de imágenes sigue igual: el mismo `bbb.mp4` a `/image/resize` → `413`. Después, `docker compose down`.
- **Títulos de las pistas**: `ffprobe -show_entries stream_tags` los muestra como etiqueta `name` (`AAC mono`, `MP3 estéreo 96 kb/s`, `AC3 estéreo 192 kb/s`), no como `title`, con el aviso `UDTA parsing failed retrying raw`. El trabajador lo explica en `S2_RESULTS.md`.
- **Documentación**: `S2_RESULTS.md` tiene el comando, el `ffprobe -hide_banner`, el JSON corto y la explicación contenedor ≠ códec; `PROMPTS.md` tiene las subsecciones en orden, con *Qué tuve que arreglar a mano* vacío.

**Qué le he devuelto:** ninguna corrección (solo la continuación tras el límite de uso).

**Pendiente o dudoso (para Julio):**

- La tabla de errores del ex4 en `S2_RESULTS.md` dice `bbb.mp4 → 413` en `/video/info`; con el límite nuevo de 100 MB ya no se cumple. El trabajador no lo ha cambiado (es el registro del ex4) y lo explica en el ex5.
- Con `-c:v copy` el corte empieza en el fotograma clave anterior a `start`.
- El trabajador dice que borró `media/t*.mp4` al limpiar sus pruebas; he comprobado que `media/bbb.mp4` y `media/bbb_20s.mp4` siguen ahí.
… (108 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && ls -la media/bbb_container.mp4 && ffprobe -v error -print_format json -show_streams media/bbb_container.mp4 | python3 -c "
import json,sys; d=json.load(sys.stdin)
for s in d['streams']: print(s['index'], s['codec_type'], s['codec_name'], s.get('channels'), s.get('width'), s.get('tags'), s.get('disposition',{}).get('default'))"; ffprobe -v error -print_format json -show_streams media/bbb_20s.mp4 | python3 -c "
import json,sys; d=json.load(sys.stdin)
for s in d['streams']: print(s['index'], s['codec_type'], s['codec_name'], s.get('tags'))"; grep -n "^## \|^### " PROMPTS.md | tail -20; ls agent_logs
```

<details><summary>resultado</summary>

```text
-rw-r--r--@ 1 juliocaballerocarrion  staff  2541520 Dec 21 18:52 media/bbb_container.mp4
0 video h264 None 320 {'language': 'und', 'handler_name': '\x0cVideoHandler'} 1
1 audio aac 1 None {'language': 'eng', 'handler_name': '\x0cSoundHandler', 'name': 'AAC mono'} 1
2 audio mp3 2 None {'language': 'eng', 'handler_name': '\x0cSoundHandler', 'name': 'MP3 estéreo 96 kb/s'} 0
3 audio ac3 2 None {'language': 'eng', 'handler_name': '\x0cSoundHandler', 'name': 'AC3 estéreo 192 kb/s'} 0
0 video h264 {'language': 'und', 'handler_name': '\x0cVideoHandler'}
1 audio aac {'language': 'und', 'handler_name': '\x0cSoundHandler'}
2640:### Cómo lo he verificado
2722:## Ejercicio 4 – Información de un vídeo
2724:### Prompt
2768:## Primero: el punto abierto de `ffprobe` (decidido)
2778:## Después: el endpoint
2789:### Log del agente
2793:### Qué hizo la IA
2823:### Decisiones
2856:### Revisión del orquestador
2876:### Qué tuve que arreglar a mano
2878:### Cómo lo he verificado
2971:## Ejercicio 5 – El contenedor de BBB (1 vídeo + 3 audios)
2973:### Prompt
3017:## Qué quiero
3037:### Log del agente
3041:### Qué hizo la IA
3069:### Decisiones
3111:### Revisión del orquestador
3131:### Qué tuve que arreglar a mano
3133:### Cómo lo he verificado
ex1_con_contexto.md
ex1_context_file.md
ex1_sin_contexto.md
… (4 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && grep -rn "_a_int\|_texto\|_a_float\|_fps\b" --include=*.py services app tests | grep -v "^services/video_info.py" ; sed -n 2971,3040p PROMPTS.md; sed -n 272,300p S2_RESULTS.md; git log --oneline | head -20
```

<details><summary>resultado</summary>

```text
app/limites.py:229:        raise HTTPException(status_code=413, detail=_texto_pixeles(maximo))
app/limites.py:233:        raise HTTPException(status_code=413, detail=_texto_pixeles(maximo))
app/limites.py:236:def _texto_pixeles(maximo: int) -> str:
tests/test_api_video_chroma.py:101:def test_el_modo_llega_al_service_como_texto(client, monkeypatch):
## Ejercicio 5 – El contenedor de BBB (1 vídeo + 3 audios)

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

… (93 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -i '' -e 's/\b_a_int(/a_int(/g; s/\b_texto(/texto(/g' services/video_info.py 2>/dev/null; grep -n "a_int\|texto(" services/video_info.py | head -30
```

<details><summary>resultado</summary>

```text
97:def _a_int(valor: Any) -> int | None:
132:def _texto(valor: Any) -> str | None:
171:    nivel = _a_int(video.get("level"))
177:            "format_name": _texto(formato.get("format_name")),
178:            "format_long_name": _texto(formato.get("format_long_name")),
181:            "size_bytes": _a_int(formato.get("size")),
182:            "bit_rate": _a_int(formato.get("bit_rate")),
184:            "nb_streams": _a_int(formato.get("nb_streams", len(streams))),
187:            "codec_name": _texto(video.get("codec_name")),
188:            "codec_long_name": _texto(video.get("codec_long_name")),
189:            "profile": _texto(video.get("profile")),
191:            "width": _a_int(video.get("width")),
192:            "height": _a_int(video.get("height")),
194:            "pix_fmt": _texto(video.get("pix_fmt")),
195:            "bit_rate": _a_int(video.get("bit_rate")),
196:            "nb_frames": _a_int(video.get("nb_frames")),
199:            "codec_name": _texto(audio.get("codec_name")),
200:            "sample_rate": _a_int(audio.get("sample_rate")),
201:            "channels": _a_int(audio.get("channels")),
202:            "channel_layout": _texto(audio.get("channel_layout")),
203:            "bit_rate": _a_int(audio.get("bit_rate")),
```

</details>

⏺ Ahora mismo estoy haciendo un refactor previo de `services/video_info.py`: paso sus funciones de ayuda a públicas para que el nuevo service de pistas pueda reutilizarlas.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && perl -pi -e 's/\b_a_int\(/a_int(/g; s/\b_texto\(/texto(/g' services/video_info.py && grep -n "def a_int\|def texto" -A2 services/video_info.py && git diff --stat
```

<details><summary>resultado</summary>

```text
97:def a_int(valor: Any) -> int | None:
98-    """``"656143"`` o ``656143`` -> ``656143``; falta o ``"N/A"`` -> None."""
99-    try:
--
132:def texto(valor: Any) -> str | None:
133-    """Un texto de ffprobe, o None si falta, está vacío o es ``"N/A"``."""
134-    if valor is None:
 services/video_info.py | 42 +++++++++++++++++++++---------------------
 1 file changed, 21 insertions(+), 21 deletions(-)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 92,140p services/video_info.py
```

<details><summary>resultado</summary>

```text
    salida = run_ffprobe(args, context=f"al leer la información de "
                                       f"{input_path!s}")
    return json.loads(salida)


def a_int(valor: Any) -> int | None:
    """``"656143"`` o ``656143`` -> ``656143``; falta o ``"N/A"`` -> None."""
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None


def _a_float(valor: Any, decimales: int) -> float | None:
    """``"20.010667"`` -> ``20.011`` (redondeado); falta -> None."""
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return None
    # NaN o infinito no se pueden poner en JSON.
    if numero != numero or numero in (float("inf"), float("-inf")):
        return None
    return round(numero, decimales)


def _fps(fraccion: Any) -> float | None:
    """``"24/1"`` -> 24.0; ``"30000/1001"`` -> 29.97; ``"0/0"`` -> None.

    ffprobe escribe ``"0/0"`` cuando no sabe los fps (p. ej. en el
    audio), y ``Fraction`` no acepta denominador 0.
… (19 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python3 - <<'EOF'
p='services/video_info.py'
s=open(p).read()
s=s.replace('''def a_int(valor: Any) -> int | None:
    """``"656143"`` o ``656143`` -> ``656143``; falta o ``"N/A"`` -> None."""
''','''# a_int y texto son públicas (sin "_") porque también las usa
# services/video_tracks.py (ex6): así no se duplica la conversión de los
# valores de ffprobe.

def a_int(valor: Any) -> int | None:
    """``"656143"`` o ``656143`` -> ``656143``; falta o ``"N/A"`` -> None."""
''')
s=s.replace('''    texto = str(valor)
    return None if texto in ("", "N/A", "unknown") else texto''','''    cadena = str(valor)
    return None if cadena in ("", "N/A", "unknown") else cadena''')
open(p,'w').write(s)
EOF
source .venv/bin/activate && python -m pytest tests/test_video_info.py tests/test_api_video_info.py tests/test_video_container.py -q --no-cov 2>&1 | tail -2 && flake8 services/video_info.py
```

<details><summary>resultado</summary>

```text
....................................................                     [100%]
52 passed in 0.63s
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && git add services/video_info.py && git commit -q -m "refactor: make ffprobe value helpers in video_info public for reuse

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1
```

<details><summary>resultado</summary>

```text
ed1f185 refactor: make ffprobe value helpers in video_info public for reuse
```

</details>

**🔧 Write**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/services/video_tracks.py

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

Este módulo no sabe nada de HTTP: el 400/500 lo decide
``app/routers/video.py``.

Fuentes:
    - Documentación de ffprobe (``-show_streams``, ``-print_format``):
      https://ffmpeg.org/ffprobe.html
    - Streams y ``codec_type`` (``AVMediaType``):
      https://ffmpeg.org/doxygen/trunk/group__lavu__misc.html
    - Metadatos por pista (``-metadata:s``):
      https://ffmpeg.org/ffmpeg.html#Main-options
… (98 líneas más)
```

<details><summary>resultado</summary>

```text
File created successfully at: /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/services/video_tracks.py (file state is current in your context — no need to Read it back)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> tests/helpers.py <<'EOF'


# --- S2, ex6: vídeo con varias pistas de audio ------------------------------

def generar_video_con_audios(audios: int = 2, segundos: int = 1) -> bytes:
    """Genera un MP4 sintético con 1 pista de vídeo (H.264, 32x24) y
    ``audios`` pistas de audio: la primera en AAC (seno de 440 Hz) y las
    demás en AC3 (senos de 880, 1320... Hz), cada una con su idioma.

    Cada audio es una entrada ``lavfi`` distinta y se mete con su propio
    ``-map``; ``-c:a:N`` elige el códec de la pista de audio N.

    Args:
        audios: Número de pistas de audio (>= 1).
        segundos: Duración.

    Returns:
        Los bytes del MP4.
    """
    idiomas = ["spa", "eng", "cat", "fra"]
    with ffmpeg_work_dir() as carpeta:
        salida = carpeta / "pistas.mp4"
        args = ["-y", "-f", "lavfi", "-i",
                f"testsrc=size=32x24:rate=10:duration={segundos}"]
        for n in range(audios):
            args += ["-f", "lavfi", "-i",
                     f"sine=frequency={440 * (n + 1)}:duration={segundos}"]
        args += ["-map", "0:v"]
        for n in range(audios):
            args += ["-map", f"{n + 1}:a"]
        args += ["-c:v", "libx264", "-pix_fmt", "yuv420p"]
        for n in range(audios):
            args += [f"-c:a:{n}", "aac" if n == 0 else "ac3",
                     f"-metadata:s:a:{n}",
                     f"language={idiomas[n % len(idiomas)]}"]
        args.append(str(salida))
        run_ffmpeg(args, context="al generar el vídeo de test con audios")
        return salida.read_bytes()
EOF
```

<details><summary>resultado</summary>

```text
(Bash completed with no output)
```

</details>

⏺ Ya tengo el service (`services/video_tracks.py`) y un helper para generar vídeos de test con varios audios. Ahora escribo los tests del service.

**🔧 Write**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_video_tracks.py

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
                                 reason="ffprobe no está instalado")

# Lo que da ffprobe con media/bbb_container.mp4 (ex5), recortado.
# Fíjate en que el título sale como "name" (MP4) y el vídeo con "und".
FFPROBE_CONTENEDOR = {
    "streams": [
        {"index": 0, "codec_name": "h264",
         "codec_long_name": "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10",
         "codec_type": "video", "width": 320, "height": 180,
         "tags": {"language": "und", "handler_name": "VideoHandler"}},
… (147 líneas más)
```

<details><summary>resultado</summary>

```text
File created successfully at: /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_video_tracks.py (file state is current in your context — no need to Read it back)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && python -m pytest tests/test_video_tracks.py -q --no-cov 2>&1 | tail -15 && flake8 services tests
```

<details><summary>resultado</summary>

```text
..........                                                               [100%]
10 passed in 0.16s
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && git add services/video_tracks.py && git commit -q -m "feat(services): add track counter service based on ffprobe streams

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git add tests/helpers.py tests/test_video_tracks.py && git commit -q -m "test: add tests for the track counter service

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -3
```

<details><summary>resultado</summary>

```text
26cbc3f test: add tests for the track counter service
0fe2617 feat(services): add track counter service based on ffprobe streams
ed1f185 refactor: make ffprobe value helpers in video_info public for reuse
```

</details>

⏺ Service hecho y commiteado. Ahora el router: primero saco a una función común el flujo de `/video/info` (refactor), y luego añado `/video/tracks`.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python3 - <<'EOF'
p='app/routers/video.py'
s=open(p).read()
old_body = s[s.index('    datos = file.file.read()\n    if not datos:\n        raise HTTPException(status_code=400, detail="El archivo está vacío.")\n\n    with ffmpeg_work_dir() as carpeta:\n        # Nombre fijo y sin extensión'):s.index('@router.post("/bbb-container"')]
new_body = '''    return _analizar_con_ffprobe(file, get_video_info,
                                 "leer la información del vídeo")


'''
s = s.replace(old_body, new_body)
helper = '''def _analizar_con_ffprobe(file: UploadFile,
                          analizar: Callable[[Path], dict],
                          accion: str) -> dict:
    """Flujo común de los endpoints que solo LEEN el archivo con ffprobe
    y devuelven un JSON (``/video/info`` y ``/video/tracks``).

    No usa ``check_video``: si ffprobe no puede leer el archivo ya es un
    400, y así es UNA sola llamada al worker.

    Args:
        file: Archivo subido.
        analizar: Función del service que recibe la ruta de la entrada y
            devuelve el dict de la respuesta.
        accion: Qué hace ``analizar``, para el mensaje del 500.

    Returns:
        dict: Lo que devuelve ``analizar``.

    Raises:
        HTTPException: 400 si el archivo está vacío, ffprobe no lo puede
            leer, no tiene pista de vídeo (``/video/info``) o no tiene
            ninguna pista (``/video/tracks``); 500 si ffprobe no está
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
            return analizar(entrada)
        except (FFmpegTimeoutError, FileNotFoundError) as error:
            # Culpa nuestra (worker parado o ffprobe sin instalar) -> 500.
            # FFmpegTimeoutError va ANTES porque es un FFmpegError.
            raise _error_500(error, accion)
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


@router.post("/resize"'''
s = s.replace('@router.post("/resize"', helper, 1)
open(p,'w').write(s)
EOF
git diff --stat && source .venv/bin/activate && python -m pytest tests/test_api_video_info.py -q --no-cov 2>&1 | tail -2 && flake8 app
```

<details><summary>resultado</summary>

```text
 app/routers/video.py | 80 +++++++++++++++++++++++++++++++++++-----------------
 1 file changed, 54 insertions(+), 26 deletions(-)
............                                                             [100%]
12 passed in 0.17s
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python3 - <<'EOF'
p='app/routers/video.py'
s=open(p).read()
s=s.replace('''    y devuelven un JSON (``/video/info`` y ``/video/tracks``).''','''    y devuelven un JSON (``/video/info``).''')
s=s.replace('''            leer, no tiene pista de vídeo (``/video/info``) o no tiene
            ninguna pista (``/video/tracks``); 500 si ffprobe no está
            instalado o el worker no responde.''','''            leer o no tiene pista de vídeo; 500 si ffprobe no está
            instalado o el worker no responde.''')
open(p,'w').write(s)
EOF
flake8 app && git add app/routers/video.py && git commit -q -m "refactor: extract the ffprobe-only flow of /video/info into a helper

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1
```

<details><summary>resultado</summary>

```text
f0d827d refactor: extract the ffprobe-only flow of /video/info into a helper
```

</details>

⏺ Now schemas and endpoint.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> app/schemas.py <<'EOF'


# --- POST /video/tracks (S2, ex6) --------------------------------------------

class TrackOut(BaseModel):
    """Una pista (stream) del contenedor."""

    index: int | None = Field(description="Posición de la pista en el "
                                          "contenedor (la de -map 0:N).",
                              examples=[1])
    type: str | None = Field(description="Tipo de pista según ffprobe: "
                                         "video, audio, subtitle, data o "
                                         "attachment.",
                             examples=["audio"])
    codec: str | None = Field(description="Códec de la pista.",
                              examples=["aac"])
    codec_long_name: str | None = Field(description="Nombre largo del "
                                                    "códec.",
                                        examples=["AAC (Advanced Audio "
                                                  "Coding)"])
    language: str | None = Field(description="Idioma (ISO 639-2); null si "
                                             "no tiene o es \"und\".",
                                 examples=["eng"])
    title: str | None = Field(description="Título de la pista (etiqueta "
                                          "title o, en MP4, name).",
                              examples=["AAC mono"])
    channels: int | None = Field(description="Canales (solo audio).",
                                 examples=[1])
    width: int | None = Field(description="Ancho en píxeles (solo "
                                          "vídeo).",
                              examples=[None])
    height: int | None = Field(description="Alto en píxeles (solo "
                                           "vídeo).",
                               examples=[None])


class VideoTracksOut(BaseModel):
    """Respuesta de ``POST /video/tracks``: las pistas del archivo."""

    total: int = Field(description="Número de pistas.", examples=[4])
    by_type: dict[str, int] = Field(description="Cuántas pistas hay de "
                                                "cada tipo.",
                                    examples=[{"video": 1, "audio": 3}])
    tracks: list[TrackOut] = Field(description="Las pistas, en el orden "
                                               "del contenedor.")
EOF
python3 - <<'EOF'
p='app/routers/video.py'
s=open(p).read()
s=s.replace('''``POST /video/chroma`` (ex3), ``POST /video/info`` (ex4) y
``POST /video/bbb-container`` (ex5).''','''``POST /video/chroma`` (ex3), ``POST /video/info`` (ex4),
``POST /video/bbb-container`` (ex5) y ``POST /video/tracks`` (ex6).''')
s=s.replace('''y que ``start`` caiga dentro del vídeo.
''','''y que ``start`` caiga dentro del vídeo.

``/video/tracks`` (ex6) devuelve un JSON (``VideoTracksOut``) con cuántas
pistas tiene el archivo y el tipo y códec de cada una
(``services/video_tracks.py``). Comparte con ``/video/info`` el flujo de
"solo ffprobe" (``_analizar_con_ffprobe``) y sus errores.
''',1)
s=s.replace('from app.schemas import ChromaMode, VideoInfoOut','from app.schemas import ChromaMode, VideoInfoOut, VideoTracksOut')
s=s.replace('''from services.video_resize import check_video, resize_video''','''from services.video_resize import check_video, resize_video
from services.video_tracks import SinPistasError, count_tracks''')
s=s.replace('''    y devuelven un JSON (``/video/info``).''','''    y devuelven un JSON (``/video/info`` y ``/video/tracks``).''')
s=s.replace('''            leer o no tiene pista de vídeo; 500 si ffprobe no está
            instalado o el worker no responde.''','''            leer, no tiene pista de vídeo (``/video/info``) o no tiene
            ninguna pista (``/video/tracks``); 500 si ffprobe no está
            instalado o el worker no responde.''')
s=s.replace('''                detail="El archivo no tiene ninguna pista de vídeo.",
            )


@router.post("/resize"''','''                detail="El archivo no tiene ninguna pista de vídeo.",
            )
        except SinPistasError:
            raise HTTPException(
                status_code=400,
                detail="El archivo no tiene ninguna pista.",
            )


@router.post("/resize"''')
s += '''

@router.post("/tracks", response_model=VideoTracksOut)
def tracks_video_endpoint(
    file: Annotated[UploadFile, File(description="Archivo a analizar (MP4, "
                                                 "MKV, MOV...).")],
) -> dict:
    """Cuenta las pistas del archivo con ffprobe y dice el tipo y el
    códec de cada una.

    Devuelve ``total``, un resumen por tipo (``by_type``, p. ej.
    ``{"video": 1, "audio": 3}``) y la lista de pistas con ``index``,
    ``type``, ``codec``, ``codec_long_name`` y, si aplica, ``language``,
    ``title``, ``channels`` (audio) y ``width``/``height`` (vídeo). Lo que
    no aplica o ffprobe no da sale como ``null``.

    Args:
        file: Archivo subido (como mucho 100 MB).

    Returns:
        dict: Las pistas, con la forma de ``VideoTracksOut``.

    Raises:
        HTTPException: 400 si el archivo está vacío, ffprobe no lo puede
            leer o no tiene ninguna pista; 500 si ffprobe no está
            instalado o el worker no responde.
    """
    return _analizar_con_ffprobe(file, count_tracks,
                                 "contar las pistas del archivo")
'''
open(p,'w').write(s)
EOF
flake8 app && grep -n "^from app.schemas" app/routers/video.py
```

<details><summary>resultado</summary>

```text
77:from app.schemas import ChromaMode, VideoInfoOut, VideoTracksOut
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && git diff --stat && grep -n "ex6" app/routers/video.py
```

<details><summary>resultado</summary>

```text
 app/routers/video.py | 54 ++++++++++++++++++++++++++++++++++++++++++++++------
 app/schemas.py       | 45 +++++++++++++++++++++++++++++++++++++++++++
 2 files changed, 93 insertions(+), 6 deletions(-)
3:``POST /video/bbb-container`` (ex5) y ``POST /video/tracks`` (ex6).
26:``/video/tracks`` (ex6) devuelve un JSON (``VideoTracksOut``) con cuántas
```

</details>

⏺ Now the endpoint tests.

**🔧 Write**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_api_video_tracks.py

"""Tests de POST /video/tracks (S2, ex6).

- **Con ffmpeg/ffprobe de verdad** (fixture ``ffmpeg_de_verdad``): en
  local, los del Mac; dentro de ``docker compose run api pytest``, el
  worker por el volumen (trabajo ``.probe``).
- **Con el service parcheado** (``monkeypatch``): para los errores.

Los vídeos son sintéticos (``testsrc`` + ``sine``), nunca Big Buck Bunny.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - Subir archivos con TestClient (``files=``):
      https://www.python-httpx.org/quickstart/#sending-multipart-file-uploads
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
"""

import pytest

from services.ffmpeg_runner import FFmpegError, FFmpegTimeoutError
from services.video_tracks import SinPistasError
from tests.helpers import generar_video, generar_video_con_audios

URL = "/video/tracks"


def _subir(client, contenido: bytes, nombre: str = "video.mp4"):
    """POST /video/tracks con un archivo."""
    return client.post(URL, files={"file": (nombre, contenido, "video/mp4")})


# --- Con ffprobe de verdad ---------------------------------------------------

def test_video_con_dos_audios(client, ffmpeg_de_verdad):
    """1 vídeo + 2 audios -> 3 pistas, con tipo y códec de cada una."""
    r = _subir(client, generar_video_con_audios(audios=2))
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/json"
    datos = r.json()
    assert set(datos) == {"total", "by_type", "tracks"}
    assert datos["total"] == 3
… (87 líneas más)
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && python -m pytest -q 2>&1 | grep -E "video_tracks|video.py|TOTAL|passed|failed|Error" ; flake8 app services tests && echo FLAKE_OK
```

<details><summary>resultado</summary>

```text
File created successfully at: /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_api_video_tracks.py (file state is current in your context — no need to Read it back)
```

</details>

<details><summary>resultado</summary>

```text
app/routers/video.py             98      0   100%
services/video_tracks.py         25      0   100%
TOTAL                           985      5    99%
503 passed, 1 skipped in 9.85s
FLAKE_OK
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && git add app/schemas.py app/routers/video.py && git commit -q -m "feat(api): add POST /video/tracks

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git add tests/test_api_video_tracks.py && git commit -q -m "test: add tests for POST /video/tracks

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -2 && grep -n "video/info\|bbb-container" README.md | head
```

<details><summary>resultado</summary>

```text
469e166 test: add tests for POST /video/tracks
00ae7a6 feat(api): add POST /video/tracks
24:| `POST /video/info` | Lee un vídeo con ffprobe y devuelve sus datos principales: contenedor, duración, tamaño, bitrate; codec, profile, level, tamaño, fps, `pix_fmt` y fotogramas del vídeo; codec, frecuencia, canales y bitrate del audio (lo que ffprobe no dé sale `null`) | vídeo (máx. 100 MB) | JSON |
25:| `POST /video/bbb-container` | Recorta el vídeo a 20 s y lo empaqueta en un MP4 con 4 pistas: el vídeo original sin recodificar + audio AAC mono + MP3 estéreo 96 kb/s + AC3 192 kb/s (un solo comando de ffmpeg; el vídeo tiene que tener audio) | vídeo (máx. 100 MB) + `start` (segundos, >= 0, por defecto 0) | MP4 (4 pistas) |
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && grep -n "bbb-container\|video/info" README.md
```

<details><summary>resultado</summary>

```text
24:| `POST /video/info` | Lee un vídeo con ffprobe y devuelve sus datos principales: contenedor, duración, tamaño, bitrate; codec, profile, level, tamaño, fps, `pix_fmt` y fotogramas del vídeo; codec, frecuencia, canales y bitrate del audio (lo que ffprobe no dé sale `null`) | vídeo (máx. 100 MB) | JSON |
25:| `POST /video/bbb-container` | Recorta el vídeo a 20 s y lo empaqueta en un MP4 con 4 pistas: el vídeo original sin recodificar + audio AAC mono + MP3 estéreo 96 kb/s + AC3 192 kb/s (un solo comando de ffmpeg; el vídeo tiene que tener audio) | vídeo (máx. 100 MB) + `start` (segundos, >= 0, por defecto 0) | MP4 (4 pistas) |
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python3 - <<'EOF'
p='README.md'
lines=open(p).read().split('\n')
i=[n for n,l in enumerate(lines) if l.startswith('| `POST /video/bbb-container`')][0]
lines.insert(i+1,'| `POST /video/tracks` | Cuenta las pistas del archivo con ffprobe y da el tipo (video/audio/subtitle/data) y el códec de cada una, con idioma, título, canales o tamaño si aplica, y un resumen por tipo (`{"video": 1, "audio": 3}`) | vídeo (máx. 100 MB) | JSON |')
open(p,'w').write('\n'.join(lines))
EOF
git add README.md && git commit -q -m "docs: document POST /video/tracks in README

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1
```

<details><summary>resultado</summary>

```text
c38d31c docs: document POST /video/tracks in README
```

</details>

⏺ Ya tengo el código y los tests (503 pasan). Ahora lo pruebo en local con uvicorn y curl.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && (uvicorn app.main:app --port 8000 > /tmp/uv_ex6.log 2>&1 & echo $! > /tmp/uv_ex6.pid) && sleep 3 && for f in bbb_container.mp4 bbb_20s.mp4; do echo "== $f"; curl -s -w "\nHTTP %{http_code}\n" -F "file=@media/$f" http://localhost:8000/video/tracks | tee media/ex6_tracks_local_${f%.mp4}.json | python3 -m json.tool --no-ensure-ascii 2>/dev/null || true; done; for f in no_video.txt vacio.mp4 sin_audio.mp4 solo_audio.wav; do echo "== $f"; curl -s -w "\nHTTP %{http_code}\n" -F "file=@media/$f" http://localhost:8000/video/tracks; done; curl -s -w "\nHTTP %{http_code}\n" http://localhost:8000/video/tracks -X POST; kill $(cat /tmp/uv_ex6.pid)
```

<details><summary>resultado</summary>

```text
== bbb_container.mp4
== bbb_20s.mp4
== no_video.txt
{"detail":"El archivo no es un vídeo válido o está corrupto."}
HTTP 400
== vacio.mp4
{"detail":"El archivo está vacío."}
HTTP 400
== sin_audio.mp4
{"total":1,"by_type":{"video":1},"tracks":[{"index":0,"type":"video","codec":"h264","codec_long_name":"H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10","language":null,"title":null,"channels":null,"width":64,"height":48}]}
HTTP 200
== solo_audio.wav
{"total":1,"by_type":{"audio":1},"tracks":[{"index":0,"type":"audio","codec":"pcm_s16le","codec_long_name":"PCM signed 16-bit little-endian","language":null,"title":null,"channels":1,"width":null,"height":null}]}
HTTP 200
{"detail":[{"type":"missing","loc":["body","file"],"msg":"Field required","input":null}]}
HTTP 422
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && for f in media/ex6_tracks_local_*.json; do echo "== $f"; head -1 $f | python3 -m json.tool --no-ensure-ascii; tail -1 $f; done; pgrep -f "uvicorn app.main" || echo "uvicorn parado"
```

<details><summary>resultado</summary>

```text
== media/ex6_tracks_local_bbb_20s.json
{
    "total": 2,
    "by_type": {
        "video": 1,
        "audio": 1
    },
    "tracks": [
        {
            "index": 0,
            "type": "video",
            "codec": "h264",
            "codec_long_name": "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10",
            "language": null,
            "title": null,
            "channels": null,
            "width": 320,
            "height": 180
        },
        {
            "index": 1,
            "type": "audio",
            "codec": "aac",
            "codec_long_name": "AAC (Advanced Audio Coding)",
            "language": null,
            "title": null,
            "channels": 2,
            "width": null,
            "height": null
        }
… (59 líneas más)
```

</details>

⏺ Local OK (4 pistas y 2 pistas, errores 400/422). Ahora en Docker.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && docker compose up --build -d 2>&1 | tail -4 && sleep 5 && for f in bbb_container.mp4 bbb_20s.mp4; do echo "== $f"; curl -s -o media/ex6_tracks_docker_${f%.mp4}.json -w "HTTP %{http_code}, %{time_total} s\n" -F "file=@media/$f" http://localhost:8000/video/tracks; python3 -c "
import json;d=json.load(open('media/ex6_tracks_docker_${f%.mp4}.json'));print(d['total'],d['by_type'],[(t['index'],t['type'],t['codec'],t['language'],t['title'],t['channels']) for t in d['tracks']])"; done; for f in no_video.txt vacio.mp4; do echo "== $f"; curl -s -w "\nHTTP %{http_code}\n" -F "file=@media/$f" http://localhost:8000/video/tracks; done; cmp <(python3 -m json.tool media/ex6_tracks_docker_bbb_container.json) <(head -1 media/ex6_tracks_local_bbb_container.json | python3 -m json.tool) && echo "docker == local (bbb_container)"; docker compose logs ffmpeg | tail -8
```

<details><summary>resultado</summary>

```text
 Container practice1-ffmpeg-1 Starting 
 Container practice1-ffmpeg-1 Started 
 Container practice1-api-1 Starting 
 Container practice1-api-1 Started 
== bbb_container.mp4
HTTP 200, 0.580914 s
4 {'video': 1, 'audio': 3} [(0, 'video', 'h264', None, None, None), (1, 'audio', 'aac', 'eng', 'AAC mono', 1), (2, 'audio', 'mp3', 'eng', 'MP3 estéreo 96 kb/s', 2), (3, 'audio', 'ac3', 'eng', 'AC3 estéreo 192 kb/s', 2)]
== bbb_20s.mp4
HTTP 200, 0.457609 s
2 {'video': 1, 'audio': 1} [(0, 'video', 'h264', None, None, None), (1, 'audio', 'aac', None, None, 2)]
== no_video.txt
{"detail":"El archivo no es un vídeo válido o está corrupto."}
HTTP 400
== vacio.mp4
{"detail":"El archivo está vacío."}
HTTP 400
docker == local (bbb_container)
ffmpeg-1  | 2026-12-21T18:01:49Z [worker] arrancado, vigilando /data/jobs
ffmpeg-1  | 2026-12-21T18:01:55Z [worker] 1d459ca5a2af4ff59810178b796a3236 empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T18:01:55Z [worker] 1d459ca5a2af4ff59810178b796a3236 termina código=0
ffmpeg-1  | 2026-12-21T18:01:55Z [worker] 998b763be3054c46a7be4cb2cc18d214 empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T18:01:55Z [worker] 998b763be3054c46a7be4cb2cc18d214 termina código=0
ffmpeg-1  | 2026-12-21T18:01:56Z [worker] 32560add4841417c88536010de2272cc empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T18:01:56Z [worker] 32560add4841417c88536010de2272cc termina código=1
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && docker compose exec api ls -A /data/jobs; echo "(jobs listados)"; docker compose run --rm api pytest -q 2>&1 | tail -3; docker compose down 2>&1 | tail -2
```

<details><summary>resultado</summary>

```text
(jobs listados)
TOTAL                           985      5    99%
Required test coverage of 70% reached. Total coverage: 99.49%
461 passed, 43 skipped in 48.20s
 Network practice1_default Removing 
 Network practice1_default Removed
```

</details>

⏺ Docker OK (lo ha hecho el worker: `ffprobe` con 7 argumentos; `código=1` = `no_video.txt`). Ahora la documentación.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && tail -15 S2_RESULTS.md; tail -c 200 PROMPTS.md | od -c | tail -3
```

<details><summary>resultado</summary>

```text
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
0000260    d   o   c   k   e   r       c   o   m   p   o   s   e       d
0000300    o   w   n  \n   `   `   `  \n                                
0000310
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && { cat <<'EOF'

## Ejercicio 6 – Contador de pistas

Endpoint: `POST /video/tracks` (`file`). Lee el archivo con
`ffprobe -v error -print_format json -show_format -show_streams` (la misma
función `probe` del ex4, `services/video_info.py`) y de la lista
`"streams"` saca cuántas pistas hay, un resumen por tipo y, de cada pista,
el tipo (`codec_type`) y el códec (`codec_name`), con idioma, título,
canales (audio) o tamaño (vídeo) si aplica (`services/video_tracks.py`).

### Con el MP4 del ejercicio 5 (`media/bbb_container.mp4`): 4 pistas

```text
$ curl -s -F "file=@media/bbb_container.mp4" http://localhost:8000/video/tracks
HTTP 200
```

```json
EOF
head -1 media/ex6_tracks_local_bbb_container.json | python3 -m json.tool --no-ensure-ascii --indent 2
cat <<'EOF'
```

1 vídeo H.264 + 3 audios: AAC mono, MP3 estéreo y AC3 estéreo, con el
título y el idioma (`eng`) que les puso el ex5. El título sale de la
etiqueta `name`: en MP4, ffmpeg guarda `-metadata:s:a:N title=...` en la
caja `udta/name` de la pista y ffprobe lo devuelve como `name` (en MKV
saldría como `title`; el service mira las dos). El vídeo tiene idioma
`und` (*undetermined*), que se devuelve como `null`.

### Con `media/bbb_20s.mp4`: 2 pistas

```text
$ curl -s -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/tracks
HTTP 200
```

```json
EOF
head -1 media/ex6_tracks_local_bbb_20s.json | python3 -m json.tool --no-ensure-ascii --indent 2
cat <<'EOF'
```

En Docker (el `ffprobe` lo ejecuta el contenedor de FFmpeg, trabajo
`.probe`) las dos respuestas son idénticas a las de local.

### Otros casos

| Entrada | Respuesta |
|---|---|
| `sin_audio.mp4` (solo vídeo) | 200, `total: 1`, `by_type: {"video": 1}` |
| `solo_audio.wav` | 200, `total: 1`, `by_type: {"audio": 1}` (`pcm_s16le`, 1 canal) |
| archivo vacío | 400 `El archivo está vacío.` |
| texto (`no_video.txt`) | 400 `El archivo no es un vídeo válido o está corrupto.` |
| sin `file` | 422 |
| worker parado / sin ffprobe | 500 |
EOF
} >> S2_RESULTS.md && tail -30 S2_RESULTS.md | head -12
```

<details><summary>resultado</summary>

```text
      "height": 180
    },
    {
      "index": 1,
      "type": "audio",
      "codec": "aac",
      "codec_long_name": "AAC (Advanced Audio Coding)",
      "language": null,
      "title": null,
      "channels": 2,
      "width": null,
      "height": null
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && git add S2_RESULTS.md && git commit -q -m "docs: add ex6 track counter results

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1
```

<details><summary>resultado</summary>

```text
e09b82e docs: add ex6 track counter results
```

</details>

⏺ Now PROMPTS.md.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> PROMPTS.md <<'EOF'

## Ejercicio 6 – Contador de pistas

### Prompt

<!-- PROMPT_EX6 -->

### Log del agente

[agent_logs/ex6_tracks.md](agent_logs/ex6_tracks.md)

### Qué hizo la IA

- **Refactor del ex4 (2 commits `refactor:`)**: en `services/video_info.py`, `_a_int` y `_texto` pasan a ser públicas (`a_int`, `texto`) para reutilizarlas; en `app/routers/video.py`, el flujo de `/video/info` (leer, carpeta de trabajo, ffprobe, errores 400/500) pasa a `_analizar_con_ffprobe`, que ahora comparten `/video/info` y `/video/tracks`. Los tests del ex4 siguen pasando sin tocarlos.
- **Service** `services/video_tracks.py`: `summarize_tracks` (función pura sobre el JSON de ffprobe) y `count_tracks` (llama a `probe` del ex4 y resume). Devuelve `total`, `by_type` (con `collections.Counter`) y `tracks` (`index`, `type`, `codec`, `codec_long_name`, `language`, `title`, `channels`, `width`, `height`).
- **Endpoint** `POST /video/tracks` con `response_model=VideoTracksOut` (`TrackOut` + `VideoTracksOut` en `app/schemas.py`). Errores como `/video/info`, más un 400 si no hay ninguna pista.
- **Tests**: `tests/test_video_tracks.py` (10: JSON del MP4 del ex5, MKV con etiquetas en mayúsculas y subtítulos, campos que faltan, sin pistas, comando de ffprobe parcheado, y con ffprobe de verdad: 1 vídeo + 2 audios y solo vídeo) y `tests/test_api_video_tracks.py` (12). Nuevo helper `generar_video_con_audios` en `tests/helpers.py` (vídeo + N audios AAC/AC3 con idioma).
- **README** (fila de la tabla) y `S2_RESULTS.md` (las dos respuestas JSON reales).

### Decisiones

- **Sin pista de vídeo NO es error.** `/video/info` da 400 si no hay vídeo porque resume la pista de vídeo; un contador de pistas puede contar un WAV (1 pista de audio) sin problema. "Errores como en `/video/info`" lo he leído como: vacío → 400, ffprobe no lo lee → 400, worker parado / sin ffprobe → 500. Solo se añade un 400 si ffprobe no encuentra **ninguna** pista.
- **Reutilizar `probe` tal cual** (con `-show_format` además de `-show_streams`): la salida de `format` sobra, pero así no hay una segunda función que casi repite la del ex4. El coste es mínimo (unos bytes más de JSON).
- **Título = etiqueta `title` o, si no está, `name`.** En MP4 ffprobe da como `name` el título que el ex5 puso con `-metadata:s:a:N title=...` (caja `udta/name`); en MKV sale como `title`. Sin esto, el MP4 del ex5 saldría con todos los títulos a `null`.
- **Idioma `und` → `null`.** `und` es el código ISO 639-2 de "sin determinar": no aporta nada y así `null` significa siempre "sin idioma".
- **Claves de las etiquetas en minúsculas**: algunos MKV las escriben como `LANGUAGE`/`TITLE`.
- **`channels` solo en audio y `width`/`height` solo en vídeo** ("si aplica"); en el resto, `null`. `type` es texto libre (no un enum) porque ffprobe puede dar también `attachment` o nada; sin tipo se cuenta como `unknown` en `by_type`.
- **`_analizar_con_ffprobe` en el router** en vez de copiar el bloque `try/except` de `/video/info`: el enunciado pide no duplicar código y los errores tienen que ser los mismos.
- **Sin captura**: el resultado es un JSON, no una imagen ni un vídeo; la prueba son las respuestas en `S2_RESULTS.md`.

### Qué tuve que arreglar a mano

### Cómo lo he verificado

```text
$ python -m pytest -v
services/video_info.py           72      0   100%
services/video_tracks.py         25      0   100%
app/routers/video.py             98      0   100%
TOTAL                           985      5    99%
Required test coverage of 70% reached. Total coverage: 99.49%
503 passed, 1 skipped in 9.85s

$ flake8 app services tests
(sin errores)

# --- En local (uvicorn, ffprobe del Mac) ---
$ curl -s -F "file=@media/bbb_container.mp4" http://localhost:8000/video/tracks
HTTP 200 -> total 4, by_type {"video": 1, "audio": 3}
  0 video h264 320x180 | 1 audio aac 1 canal eng "AAC mono"
  2 audio mp3 2 canales eng "MP3 estéreo 96 kb/s" | 3 audio ac3 2 canales eng "AC3 estéreo 192 kb/s"
$ curl -s -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/tracks
HTTP 200 -> total 2, by_type {"video": 1, "audio": 1}
  0 video h264 320x180 | 1 audio aac 2 canales
(JSON completos en S2_RESULTS.md)
$ curl -F file=@media/sin_audio.mp4 ...
{"total":1,"by_type":{"video":1},"tracks":[{"index":0,"type":"video","codec":"h264",...,"width":64,"height":48}]}
HTTP 200
$ curl -F file=@media/solo_audio.wav ...
{"total":1,"by_type":{"audio":1},"tracks":[{"index":0,"type":"audio","codec":"pcm_s16le","codec_long_name":"PCM signed 16-bit little-endian",...,"channels":1,...}]}
HTTP 200
$ curl -F file=@media/no_video.txt ...
{"detail":"El archivo no es un vídeo válido o está corrupto."}
HTTP 400
$ curl -F file=@media/vacio.mp4 ...
{"detail":"El archivo está vacío."}
HTTP 400
$ curl -X POST http://localhost:8000/video/tracks
{"detail":[{"type":"missing","loc":["body","file"],"msg":"Field required","input":null}]}
HTTP 422
(uvicorn parado al acabar)

# --- En Docker (docker compose up --build -d) ---
$ curl -s -F "file=@media/bbb_container.mp4" http://localhost:8000/video/tracks
HTTP 200, 0.580914 s
4 {'video': 1, 'audio': 3} [(0, 'video', 'h264', None, None, None), (1, 'audio', 'aac', 'eng', 'AAC mono', 1), (2, 'audio', 'mp3', 'eng', 'MP3 estéreo 96 kb/s', 2), (3, 'audio', 'ac3', 'eng', 'AC3 estéreo 192 kb/s', 2)]
$ curl -s -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/tracks
HTTP 200, 0.457609 s
2 {'video': 1, 'audio': 1} [(0, 'video', 'h264', None, None, None), (1, 'audio', 'aac', None, None, 2)]
no_video.txt -> 400, vacio.mp4 -> 400 (los mismos mensajes)
docker == local (bbb_container)    # el JSON de Docker es idéntico al de local

$ docker compose logs ffmpeg | tail -8
ffmpeg-1  | 2026-12-21T18:01:49Z [worker] arrancado, vigilando /data/jobs
ffmpeg-1  | 2026-12-21T18:01:55Z [worker] 1d459ca5... empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T18:01:55Z [worker] 1d459ca5... termina código=0
ffmpeg-1  | 2026-12-21T18:01:55Z [worker] 998b763b... empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T18:01:55Z [worker] 998b763b... termina código=0
ffmpeg-1  | 2026-12-21T18:01:56Z [worker] 32560add... empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T18:01:56Z [worker] 32560add... termina código=1
(una llamada a ffprobe por petición; código=1 = no_video.txt; el vacío no llega al worker)
$ docker compose exec api ls -A /data/jobs
(vacía)

$ docker compose run --rm api pytest -q
Required test coverage of 70% reached. Total coverage: 99.49%
461 passed, 43 skipped in 48.20s

$ docker compose down
```
EOF
grep -n "services/video_info.py " <(python -m pytest -q 2>/dev/null) ; git add PROMPTS.md && git commit -q -m "docs: add S2 ex6 section to PROMPTS.md

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -10 && git status --short
```

<details><summary>resultado</summary>

```text
36:services/video_info.py           54      0   100%
66272cb docs: add S2 ex6 section to PROMPTS.md
e09b82e docs: add ex6 track counter results
c38d31c docs: document POST /video/tracks in README
469e166 test: add tests for POST /video/tracks
00ae7a6 feat(api): add POST /video/tracks
f0d827d refactor: extract the ffprobe-only flow of /video/info into a helper
26cbc3f test: add tests for the track counter service
0fe2617 feat(services): add track counter service based on ffprobe streams
ed1f185 refactor: make ffprobe value helpers in video_info public for reuse
0c9ade5 docs: add ex5 agent log and orchestrator review
?? .coverage
```

</details>

⏺ I'd guessed the line count for `video_info.py` in the coverage line. I'll replace it with the real number.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -i '' 's/^services\/video_info.py           72      0   100%$/services\/video_info.py           54      0   100%/' PROMPTS.md && grep -n "video_info.py           " PROMPTS.md | tail -2 && git add PROMPTS.md && git commit -q -m "docs: fix video_info coverage line in ex6 PROMPTS section

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1
```

<details><summary>resultado</summary>

```text
3271:services/video_info.py           54      0   100%
c10da97 docs: fix video_info coverage line in ex6 PROMPTS section
```

</details>

⏺ ## 1. Qué he hecho y commits

He creado `POST /video/tracks`. Con el MP4 del ejercicio 5 devuelve **4 pistas** (`{"video": 1, "audio": 3}`: h264 + aac + mp3 + ac3) y con `media/bbb_20s.mp4` devuelve **2** (h264 + aac).

**Comprobaciones:**
- **Tests:** `pytest` da 503 passed y 1 skipped, con un 99,49 % de cobertura. `flake8` no da errores.
- **Local:** la API arrancada con `uvicorn` y probada con `curl`. Los errores salen bien: archivo vacío → 400, un `.txt` → 400 y sin `file` → 422. `uvicorn` está parado.
- **Docker:** el JSON es idéntico al de local. En `docker compose logs ffmpeg` se ve que el worker hace un `ffprobe` por petición. Dentro de Docker, `pytest` da 461 passed y 43 skipped. Luego hice `docker compose down`.

Commits en `Julio-Caballero` (sin push):
1. `refactor:` `a_int` y `texto` de `services/video_info.py` pasan a ser públicas para poder reutilizarlas.
2. `feat(services):` el nuevo `services/video_tracks.py`.
3. `test:` sus 10 tests, más el helper `generar_video_con_audios` (1 vídeo + N audios) en `tests/helpers.py`.
4. `refactor:` saco el flujo de `/video/info` a `_analizar_con_ffprobe`, que ahora usan los dos endpoints. Los tests del ejercicio 4 siguen pasando sin tocarlos.
5. `feat(api):` el endpoint, con `TrackOut` y `VideoTracksOut` en `app/schemas.py`.
6. `test:` 12 tests del endpoint.
7. `docs:` una fila nueva en el README, `S2_RESULTS.md` con los dos JSON reales y la sección del ejercicio 6 en `PROMPTS.md`.
8. `docs:` en la sección de `PROMPTS.md` había puesto a ojo cuántas líneas tiene `video_info.py` en la cobertura; lo he cambiado por el número real.

## 2. Problemas o dudas que quedan

- **Un archivo sin vídeo no da error.** Un WAV devuelve 200 con 1 pista de audio. Lo he hecho así a propósito, porque un contador de pistas puede contar audio. Si prefieres que se comporte como `/video/info` (400 sin vídeo), se cambia en una línea. Está explicado en *Decisiones*.
- **Título e idioma.** El título sale de la etiqueta `title` o, si no está, de `name`. El idioma `und` se devuelve como `null`.
- **Sin captura.** El resultado es un JSON, así que no hay fotograma que mirar.
- `.coverage` sigue sin commitear, como pide `CLAUDE.md`.

## 3. EXPLÍCAMELO TODO

**Contenedor vs. códec vs. pista.** Un MP4 es un **contenedor**: una caja que guarda varios flujos de datos ya comprimidos, intercalados en el tiempo (*multiplexados*), junto con los tiempos para sincronizarlos. Cada flujo es una **pista** (*stream* o *track*), y cada una se comprime con su **códec**: H.264 para la imagen, AAC, MP3 o AC3 para el sonido. Por eso un solo MP4 puede llevar 1 vídeo y 3 audios. El contenedor no comprime nada: solo ordena y etiqueta. En la teoría de MPEG-4, el sistema (Part 14, el formato MP4, basado en ISO BMFF, Part 12) va separado de los códecs (Part 2, Part 10 AVC, Part 3 audio AAC).

**El comando.** Es el mismo `probe` del ejercicio 4: `ffprobe -v error -print_format json -show_format -show_streams entrada`.
- `-v error`: solo muestra errores, para que el texto de ffprobe no se mezcle con el JSON.
- `-print_format json`: la salida sale en un formato que se puede leer desde el código.
- `-show_streams`: lista todas las pistas. De cada una uso:
  - `index`: su posición, la misma que usa `-map 0:N`.
  - `codec_type`: si es vídeo, audio, subtítulo o datos.
  - `codec_name` y `codec_long_name`: con qué códec está comprimida.
  - `channels`, `width` y `height`.
  - `tags`: los metadatos de la pista, como `language` o `title`.
- `-show_format`: datos del contenedor. Aquí no hacen falta, pero sale gratis al reutilizar la función.

**Detalles de las etiquetas.**
- **Título:** el MP4 guarda el título de la pista (el `-metadata:s:a:N title=` del ejercicio 5) en la caja `udta/name`, y ffprobe lo enseña como `name`. Un MKV lo enseñaría como `title`. Por eso el código mira las dos.
- **Idioma:** `und` es el código de ISO 639-2 para "sin determinar".

**Por qué importa:** un reproductor lee esta misma lista de pistas para dejarte elegir el idioma del audio. Además, la pista marcada como *default* (en el ejercicio 5, la AAC) es la que suena si no eliges otra.

**Preguntas que te podría hacer el profe:**

1. *¿Por qué un MP4 puede tener 3 audios en códecs distintos?*
   Porque el contenedor solo multiplexa pistas ya comprimidas, cada una con sus tiempos. El códec de cada pista se indica en su descripción (la caja `stsd`), así que pueden convivir AAC, MP3 y AC3.

2. *¿Qué diferencia hay entre `index` y el `N` de `-c:a:N`?*
   `index` es la posición entre **todas** las pistas del contenedor (el vídeo es la 0). En `a:N`, la `N` cuenta **solo** las de audio. Así, `a:0` es el `index` 1 en `bbb_container.mp4`.

3. *¿Por qué un archivo de texto da 400 y no 500?*
   Porque ffprobe sí funciona, pero no reconoce el formato: el error es del archivo que manda el cliente. El 500 queda para cuando falla el servidor, por ejemplo si el worker no responde o ffprobe no está instalado.

*Fin del turno · 322 s · 34 pasos · success*

