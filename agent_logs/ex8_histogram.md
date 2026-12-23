# S2 – Ejercicio 8: Histograma YUV (trabajador)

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
# Ejercicio 8 – Histograma YUV

> **YUV histogram.** Create an endpoint that outputs a video showing the YUV histogram. Hint: FFmpeg histogram filter.
> Deliver: endpoint + a screenshot of the result

## Qué quiero

- `POST /video/histogram` en `app/routers/video.py`, service `services/video_histogram.py`. Entrada: el vídeo; salida: MP4 (H.264, `yuv420p`) donde se ve **el vídeo original y, al lado o debajo, su histograma YUV** (filtro `histogram`, modo `levels`, con las tres componentes Y, U y V). Si combinar las dos cosas (`split` + `histogram` + `scale`/`pad` + `hstack`/`vstack`) da problemas, como mínimo el vídeo del histograma solo, explicándolo.
- Ten en cuenta que `histogram` trabaja en el formato de píxel de entrada: asegúrate de que lo que se dibuja son Y, U, V (no R, G, B) y explícalo. Dimensiones pares para `yuv420p`.
- Errores como en los demás. Que funcione en Docker.
- **Captura del resultado**: extrae un fotograma representativo (con color, no del título negro) a `screenshots/s2/ex8_histogram.png`, míralo con Read y comprueba que se ven el vídeo y las tres gráficas. En `S2_RESULTS.md`, Ejercicio 8: la captura, el comando y cómo se lee el histograma (qué significa la forma de Y, por qué U y V están concentradas alrededor de 128 en un vídeo poco saturado…).
- Tests.

Log: `agent_logs/ex8_histogram.md`.
~~~~

*Sesión `8b1cfc8e-aedc-4a28-adcb-54f35284b639` · modelo `claude-opus-5-5` · permisos `auto`*

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat app/routers/video.py && ls services tests && git log --oneline | head -5
```

<details><summary>resultado</summary>

```text
"""Router de vídeo (S2 – MPEG-4 Lab): ``POST /video/resize`` (ex2),
``POST /video/chroma`` (ex3), ``POST /video/info`` (ex4),
``POST /video/bbb-container`` (ex5), ``POST /video/tracks`` (ex6) y
``POST /video/motion-vectors`` (ex7).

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
… (551 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat services/video_motion.py tests/test_video_motion.py tests/test_api_video_motion.py && sed -n 1,80p tests/conftest.py && cat tests/helpers.py | head -80
```

<details><summary>resultado</summary>

```text
"""Dibujar los macroblocks y los vectores de movimiento de un vídeo con
FFmpeg vía ``run_ffmpeg``. S2, ex7.

La salida es un MP4 (H.264 ``yuv420p``, sin audio) con el mismo tamaño que
la entrada y, encima de cada fotograma:

- **Vectores de movimiento** (flechas): los que el ENCODER guardó en el
  vídeo original. No se calculan: el decoder de H.264 los exporta como
  *side data* de cada fotograma (``-flags2 +export_mvs``) y el filtro
  ``codecview`` los pinta (``mv=pf+bf+bb``). Un vector cero (bloque que no
  se mueve) sale como un punto en el centro del bloque.
- **Macroblocks** (rejilla): el decoder exporta también los parámetros
  de codificación de cada bloque (``-export_side_data +venc_params``, el
  QP de cada macroblock con su posición y tamaño) y ``codecview`` dibuja
  el borde de cada bloque (``block=1``). En H.264 el decoder de FFmpeg los
  exporta por **macroblock de 16x16**, así que la rejilla es la de los
  macroblocks reales del vídeo, pero NO la partición interna de cada
  uno (16x8, 8x8, 4x4...): eso FFmpeg no lo exporta.

Las dos opciones de decoder van ANTES de ``-i``: son opciones de entrada
(se aplican al decodificar ese archivo). Si van después, ffmpeg las toma
como opciones de salida (del encoder) y no pasa nada: no salen flechas.

Qué entradas sirven: solo los códecs cuyo decoder exporta vectores (H.264,
MPEG-1/2, MPEG-4 Part 2...). Con otros (HEVC, VP9, AV1) ffmpeg no falla
pero no salen flechas. Big Buck Bunny es H.264 Constrained Baseline:
**no tiene fotogramas B**, así que solo hay vectores hacia delante de los
P (``pf``); ``bf`` y ``bb`` se dejan para que también salgan con vídeos que
sí tengan B. En los fotogramas I no hay vectores (todo es intra).

… (517 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 80,400p tests/helpers.py; sed -n 80,200p tests/conftest.py; ffmpeg -version | head -1; ffmpeg -h filter=histogram 2>/dev/null | head -60
```

<details><summary>resultado</summary>

```text
    Args:
        mp4: Bytes del vídeo.

    Returns:
        ``(ancho, alto)`` en píxeles.
    """
    with ffmpeg_work_dir() as carpeta:
        entrada = carpeta / "video"
        fotograma = carpeta / "fotograma.png"
        entrada.write_bytes(mp4)
        run_ffmpeg(["-y", "-i", str(entrada), "-frames:v", "1",
                    str(fotograma)], context="al sacar un fotograma")
        with Image.open(fotograma) as img:
            return img.size


def tiene_audio(mp4: bytes) -> bool:
    """Dice si el vídeo tiene audio: ffmpeg falla si se le pide el primer
    stream de audio (``-map 0:a:0``, SIN ``?``) y no existe.

    Args:
        mp4: Bytes del vídeo.

    Returns:
        ``True`` si tiene al menos un stream de audio.
    """
    with ffmpeg_work_dir() as carpeta:
        entrada = carpeta / "video"
        entrada.write_bytes(mp4)
        try:
… (228 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat ffmpeg/Dockerfile | grep -v '^#' ; grep -n "Ejercicio" S2_RESULTS.md PROMPTS.md; ls screenshots/s2 agent_logs; ls media
```

<details><summary>resultado</summary>

```text
FROM alpine:3.24

RUN apk add --no-cache ffmpeg

RUN addgroup -g 1000 ffmpeg \
    && adduser -D -H -u 1000 -G ffmpeg -s /sbin/nologin ffmpeg \
    && mkdir -p /data \
    && chown ffmpeg:ffmpeg /data

COPY --chmod=0755 worker.sh /usr/local/bin/worker.sh

WORKDIR /data

USER 1000:1000

ENTRYPOINT ["ffmpeg"]

CMD ["-version"]
S2_RESULTS.md:3:## Ejercicio 3 – Chroma subsampling
S2_RESULTS.md:146:## Ejercicio 4 – Información de un vídeo
S2_RESULTS.md:272:## Ejercicio 5 – El contenedor de BBB (1 vídeo + 3 audios)
S2_RESULTS.md:449:## Ejercicio 6 – Contador de pistas
S2_RESULTS.md:583:## Ejercicio 7 – Macroblocks y motion vectors
PROMPTS.md:7:## Ejercicio 1 – FastAPI + Docker
PROMPTS.md:12:# P1 "Ship it! JPEG as a Service" – Ejercicio 1: FastAPI + Docker
PROMPTS.md:98:## Ejercicio 1 – FastAPI + Docker
PROMPTS.md:185:## Ejercicio 2 – FFmpeg en su propio contenedor
PROMPTS.md:190:# P1 "Ship it! JPEG as a Service" – Ejercicio 2: FFmpeg en su propio contenedor
PROMPTS.md:284:## Ejercicio 2 – FFmpeg en su propio contenedor
PROMPTS.md:360:## Ejercicio 3 – Migrar el S1
… (155 líneas más)
```

</details>

⏺ Let me prototype the filter graph locally.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && F='[0:v:0]format=yuv420p|yuv422p|yuv444p,split=2[v][h];[v]scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2,setsar=1[izq];[h]histogram=display_mode=stack:level_height=108:scale_height=12:components=7[der];[izq][der]hstack=inputs=2,format=yuv420p[out]'; time ffmpeg -v error -y -i bbb_20s.mp4 -filter_complex "$F" -map "[out]" -c:v libx264 -crf 18 -pix_fmt yuv420p -an ex8_hist.mp4 && ffprobe -v error -show_entries stream=width,height,pix_fmt,codec_name -of compact ex8_hist.mp4 && ffmpeg -v error -y -ss 12 -i ex8_hist.mp4 -frames:v 1 ex8_f12.png
```

<details><summary>resultado</summary>

```text
ffmpeg -v error -y -i bbb_20s.mp4 -filter_complex "$F" -map "[out]" -c:v  -cr  4.29s user 0.15s system 653% cpu 0.679 total
stream|codec_name=h264|width=896|height=360|pix_fmt=yuv420p
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex8_f12.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && ffmpeg -v error -y -f lavfi -i "color=c=red:size=64x48:rate=10:duration=1" -c:v ffv1 -pix_fmt gbrp red_gbrp.mkv && for H in "histogram" "format=yuv420p|yuv422p|yuv444p,histogram"; do ffmpeg -v error -y -i red_gbrp.mkv -vf "$H" -frames:v 1 -f rawvideo -pix_fmt gray - | python3 -c "
import sys,numpy as np
d=np.frombuffer(sys.stdin.buffer.read(),np.uint8).reshape(-1,256)
print(d.shape,[int(d[212*k:212*k+200].mean(0).argmax()) for k in range(3)])"; done; ffmpeg -v verbose -y -i bbb_20s.mp4 -t 0.1 -filter_complex '[0:v:0]format=yuv420p|yuv422p|yuv444p,split=2[v][h];[h]histogram[o]' -map '[o]' -f null - 2>&1 | grep -iE "auto_scale|histogram|format" | head
```

<details><summary>resultado</summary>

```text
(636, 256) [254, 0, 0]
(636, 256) [81, 90, 240]
  libavformat    63. 16.100 / 63. 16.100
[vost#0:0/wrapped_avframe @ 0x750acb8000] Created video stream from complex filtergraph 0:[histogram:default]
```

</details>

**🔧 Write**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/services/video_histogram.py

"""Vídeo con su histograma YUV al lado, con FFmpeg vía ``run_ffmpeg``.
S2, ex8.

La salida es un MP4 (H.264 ``yuv420p``, sin audio) de **896x360**:

- a la izquierda (640x360), el vídeo original escalado sin deformar (si
  no es 16:9, con bandas negras);
- a la derecha (256x360), el histograma de cada fotograma, con las tres
  componentes una debajo de otra: **Y** (luma) arriba, **U** (Cb) en
  medio y **V** (Cr) abajo. Cada gráfica tiene 256 columnas, una por
  valor (0..255), y la altura de cada columna es cuántos píxeles tienen
  ese valor (escala lineal, normalizada al máximo). Debajo de cada una
  hay una barra que dice qué color es cada valor.

Grafo de filtros (``-filter_complex``)::

    [0:v:0] format=yuv420p|yuv422p|yuv444p, split=2 [v][h];
    [v] scale=640:360:...:force_divisible_by=2, pad=640:360:..., setsar=1
        [izq];
    [h] histogram=display_mode=stack:level_height=108:scale_height=12:
        components=7 [der];
    [izq][der] hstack=inputs=2, format=yuv420p [out]

**Por qué el ``format`` del principio.** ``histogram`` no convierte nada:
dibuja los planos del formato de píxel que le llega. Si le llega YUV
(``yuv420p``, lo normal en H.264, como Big Buck Bunny) dibuja Y, U y V;
pero si le llega RGB (p. ej. un vídeo ``gbrp`` en FFV1 o ``libx264rgb``)
dibuja G, B y R. ``format=yuv420p|yuv422p|yuv444p`` le obliga a recibir
YUV de 8 bits: si la entrada ya está en uno de esos tres formatos se
queda tal cual (los histogramas de U y V cuentan las muestras de croma
REALES, sin interpolar); si no, ffmpeg la convierte al más parecido. Con
un vídeo rojo en RGB, sin el ``format`` salen tres picos de RGB; con él,
Y=81, U=90, V=240, los valores de BT.601 del rojo (probado en el ex8).

**Por qué ``split`` antes de ``scale``.** El histograma se calcula sobre
el fotograma ORIGINAL (sus píxeles reales), no sobre el escalado: escalar
interpola y cambiaría un poco las cuentas.

**Tamaños.** ``hstack`` necesita la misma altura en las dos entradas. El
histograma en modo ``stack`` mide 256 de ancho y
… (100 líneas más)
```

<details><summary>resultado</summary>

```text
File created successfully at: /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/services/video_histogram.py (file state is current in your context — no need to Read it back)
```

</details>

⏺ Before writing it up, I'll check two claims in the docstring: that `histogram` outputs yuv444p, and that `hstack` fails without `setsar`.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && ffmpeg -v error -y -i bbb_20s.mp4 -t 0.1 -vf "format=yuv420p,histogram" -c:v rawvideo -f nut h.nut && ffprobe -v error -show_entries stream=pix_fmt,width,height -of compact h.nut; ffmpeg -v error -y -f lavfi -i testsrc=size=64x48:duration=1 -vf setsar=4/3 -c:v libx264 -pix_fmt yuv420p sar.mp4; ffmpeg -v error -y -i sar.mp4 -filter_complex '[0:v]format=yuv420p,split[v][h];[v]scale=640:360:force_original_aspect_ratio=decrease:force_divisible_by=2,pad=640:360:(ow-iw)/2:(oh-ih)/2[izq];[h]histogram=level_height=108[der];[izq][der]hstack' -f null - ; echo "sin setsar: $?"
```

<details><summary>resultado</summary>

```text
stream|width=256|height=636|pix_fmt=yuv444p
stream
sin setsar: 0
```

</details>

⏺ `histogram` → yuv444p is confirmed. `hstack` does **not** fail without `setsar`, so I'll fix that sentence.

**🔧 Edit**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/services/video_histogram.py
--- antes
``setsar=1`` deja los píxeles cuadrados (si no, ``hstack`` se queja
cuando la entrada tiene otro SAR).
+++ después
``setsar=1`` deja los píxeles cuadrados: si la entrada tiene otro SAR
(píxeles no cuadrados), ``pad`` lo conserva, el MP4 lo heredaría y el
reproductor estiraría todo, histograma incluido.
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && rm media/h.nut media/sar.mp4 && grep -n "VideoTracksOut\|^from\|^import" app/routers/video.py | head; grep -n "motion" README.md | head
```

<details><summary>resultado</summary>

```text
The file /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/services/video_histogram.py has been updated successfully. (file state is current in your context — no need to Read it back)
```

</details>

<details><summary>resultado</summary>

```text
27:``/video/tracks`` (ex6) devuelve un JSON (``VideoTracksOut``) con cuántas
74:from collections.abc import Callable
75:from pathlib import Path
76:from typing import Annotated
78:from fastapi import (APIRouter, Depends, File, Form, HTTPException,
80:from fastapi.responses import Response
82:from app.limites import limitar_concurrencia
83:from app.schemas import ChromaMode, VideoInfoOut, VideoTracksOut
84:from services.ffmpeg_runner import (FFmpegError, FFmpegTimeoutError,
86:from services.video_chroma import change_video_chroma
27:| `POST /video/motion-vectors` | Dibuja sobre el vídeo la rejilla de macroblocks (16x16) y los vectores de movimiento que guardó el encoder (`codecview`; un bloque quieto sale como un punto). Solo códecs que exportan vectores (H.264, MPEG-2, MPEG-4 Part 2); tiene que procesarse en < 30 s (~20 s de vídeo a 320x180 va sobrado) | vídeo (máx. 100 MB) | MP4 (H.264, sin audio) |
```

</details>

⏺ Now the router.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python3 - <<'EOF'
p='app/routers/video.py'
s=open(p).read()
s=s.replace('''``POST /video/bbb-container`` (ex5), ``POST /video/tracks`` (ex6) y
``POST /video/motion-vectors`` (ex7).''','''``POST /video/bbb-container`` (ex5), ``POST /video/tracks`` (ex6),
``POST /video/motion-vectors`` (ex7) y ``POST /video/histogram`` (ex8).''')
s=s.replace('''(``_procesar_video``).

Límites''','''(``_procesar_video``).

``/video/histogram`` (ex8) devuelve un MP4 (H.264, sin audio, 896x360) con
el vídeo a la izquierda y su histograma Y, U, V a la derecha
(``services/video_histogram.py``). También usa ``_procesar_video``.

Límites''',1)
s=s.replace('''from services.video_info import''','''from services.video_histogram import draw_yuv_histogram
from services.video_info import''')
s=s.replace('''# Límites de ancho y alto.''','''RESPUESTA_MP4_HISTOGRAMA = {
    200: {
        "content": {"video/mp4": {}},
        "description": "MP4 (H.264 yuv420p, sin audio, 896x360): el vídeo "
                       "a la izquierda y su histograma Y, U, V a la "
                       "derecha.",
    },
}

# Límites de ancho y alto.''')
s+='''

@router.post("/histogram", response_class=Response,
             responses=RESPUESTA_MP4_HISTOGRAMA)
def histogram_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo del que dibujar "
                                                 "el histograma YUV (MP4, "
                                                 "MKV, MOV...).")],
) -> Response:
    """Devuelve un MP4 con el vídeo a la izquierda y, a la derecha, el
    histograma de cada fotograma: Y (luma) arriba, U (Cb) en medio y V
    (Cr) abajo (filtro ``histogram`` de ffmpeg).

    El vídeo se pasa siempre a YUV de 8 bits antes de medir, así que lo
    que se dibuja son Y, U y V aunque la entrada esté en RGB. Salida de
    tamaño fijo, 896x360 (vídeo escalado a 640x360 sin deformar + 256 de
    histograma). Ver ``services/video_histogram.py``.

    Args:
        file: Vídeo subido (como mucho 100 MB, pero tiene que procesarse
            en menos de 30 s).

    Returns:
        Response: El MP4 (``video/mp4``).

    Raises:
        HTTPException: 400 si el archivo está vacío o no es un vídeo; 500
            si ffmpeg falla, no está instalado o el worker no responde.
    """
    return _procesar_video(file, draw_yuv_histogram,
                           "dibujar el histograma YUV")
'''
open(p,'w').write(s)
EOF
grep -n "histogram" app/routers/video.py | head -20
```

<details><summary>resultado</summary>

```text
4:``POST /video/motion-vectors`` (ex7) y ``POST /video/histogram`` (ex8).
37:``/video/histogram`` (ex8) devuelve un MP4 (H.264, sin audio, 896x360) con
38:el vídeo a la izquierda y su histograma Y, U, V a la derecha
39:(``services/video_histogram.py``). También usa ``_procesar_video``.
94:from services.video_histogram import draw_yuv_histogram
145:                       "a la izquierda y su histograma Y, U, V a la "
541:@router.post("/histogram", response_class=Response,
543:def histogram_endpoint(
545:                                                 "el histograma YUV (MP4, "
549:    histograma de cada fotograma: Y (luma) arriba, U (Cb) en medio y V
550:    (Cr) abajo (filtro ``histogram`` de ffmpeg).
555:    histograma). Ver ``services/video_histogram.py``.
568:    return _procesar_video(file, draw_yuv_histogram,
569:                           "dibujar el histograma YUV")
```

</details>

⏺ Now the tests. First a helper for solid-color videos in any codec and pixel format:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> tests/helpers.py <<'EOF'


# --- S2, ex8: vídeo de un solo color ---------------------------------------

def generar_video_de_color(color: str = "red", ancho: int = 64,
                           alto: int = 48, codec: str = "libx264",
                           pix_fmt: str = "yuv420p",
                           extension: str = "mp4") -> bytes:
    """Genera un vídeo de 1 s de un solo color (fuente ``color``), con el
    códec y el formato de píxel pedidos. Un color plano da un histograma
    con UN pico por componente, fácil de comprobar.

    Para un vídeo en RGB: ``codec="ffv1", pix_fmt="gbrp",
    extension="mkv"`` (FFV1 sin pérdidas, planos G, B, R).

    Args:
        color: Nombre o ``#RRGGBB`` de ffmpeg.
        ancho: Ancho en píxeles.
        alto: Alto en píxeles.
        codec: Encoder de vídeo.
        pix_fmt: Formato de píxel.
        extension: Extensión de la salida (elige el contenedor).

    Returns:
        Los bytes del vídeo.
    """
    with ffmpeg_work_dir() as carpeta:
        salida = carpeta / f"color.{extension}"
        run_ffmpeg(["-y", "-f", "lavfi", "-i",
                    f"color=c={color}:size={ancho}x{alto}:rate=10:"
                    "duration=1",
                    "-c:v", codec, "-pix_fmt", pix_fmt, str(salida)],
                   context="al generar el vídeo de test de un color")
        return salida.read_bytes()
EOF
```

<details><summary>resultado</summary>

```text
(Bash completed with no output)
```

</details>

**🔧 Write**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_video_histogram.py

"""Tests de services.video_histogram (S2, ex8: histograma YUV).

Como ``test_video_motion.py``:

- **Con ``subprocess.run`` parcheado**: comprueban EXACTAMENTE qué comando
  de ffmpeg se monta.
- **Con ffmpeg de verdad** (skip si no está instalado): vídeos sintéticos
  de UN solo color (``generar_video_de_color``), nunca Big Buck Bunny. Un
  color plano tiene un solo valor de Y, U y V, así que cada gráfica del
  histograma es UNA columna: mirando en qué columna está se sabe qué
  componente se ha dibujado (YUV o RGB).

Valores de referencia (BT.601, rango limitado, que es lo que usa ffmpeg
al pasar de RGB a YUV): rojo puro -> Y=81, U=90, V=240; gris #808080 ->
Y=126, U=V=128.

Fuentes:
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - ``skipif`` + ``shutil.which``:
      https://docs.pytest.org/en/stable/how-to/skipping.html
    - Filtro ``histogram``: https://ffmpeg.org/ffmpeg-filters.html#histogram
    - Conversión RGB -> YCbCr (BT.601):
      https://en.wikipedia.org/wiki/YCbCr#ITU-R_BT.601_conversion
"""

import shutil
import subprocess
from pathlib import Path
from unittest import mock

import numpy as np
import pytest

from services.ffmpeg_runner import FFmpegError
from services.video_histogram import (ALTO_ESCALA, ALTO_GRAFICA,
                                      ALTO_SALIDA, ANCHO_SALIDA,
                                      ANCHO_VIDEO, FILTRO_HISTOGRAMA,
                                      draw_yuv_histogram)
from tests.helpers import (fotograma_gris, generar_video,
… (180 líneas más)
```

**🔧 Write**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_api_video_histogram.py

"""Tests de POST /video/histogram (S2, ex8).

Como ``test_api_video_motion.py``:

- **Con ffmpeg de verdad** (fixture ``ffmpeg_de_verdad``): en local, el
  ffmpeg instalado; dentro de ``docker compose run api pytest``, el worker
  por el volumen. Vídeos sintéticos, nunca Big Buck Bunny.
- **Con el service parcheado** (``monkeypatch``): para los errores 500.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - Subir archivos con TestClient (``files=``):
      https://www.python-httpx.org/quickstart/#sending-multipart-file-uploads
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
"""

import pytest

from services.ffmpeg_runner import FFmpegError, FFmpegTimeoutError
from tests.helpers import (generar_video, generar_video_de_color,
                           tamano_del_video, tiene_audio)
from tests.test_video_histogram import ROJO_YUV, _cerca, picos

URL = "/video/histogram"


def _subir(client, contenido: bytes, nombre: str = "video.mp4"):
    """POST /video/histogram con un archivo."""
    return client.post(URL, files={"file": (nombre, contenido, "video/mp4")})


# --- Con ffmpeg de verdad ----------------------------------------------------

def test_devuelve_mp4_con_el_histograma(client, ffmpeg_de_verdad):
    """Vídeo rojo -> 200, MP4 de 896x360 sin audio y con los picos de
    Y, U, V del rojo."""
    r = _subir(client, generar_video_de_color("red"))
    assert r.status_code == 200
    assert r.headers["content-type"] == "video/mp4"
    assert r.content[4:8] == b"ftyp"
… (52 líneas más)
```

<details><summary>resultado</summary>

```text
File created successfully at: /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_video_histogram.py (file state is current in your context — no need to Read it back)
```

</details>

<details><summary>resultado</summary>

```text
File created successfully at: /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_api_video_histogram.py (file state is current in your context — no need to Read it back)
```

</details>

⏺ Importing from another test module is messy, so I'll move `picos` and `_cerca` into `helpers.py`.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python3 - <<'EOF'
t='tests/test_video_histogram.py'
s=open(t).read()
start=s.index('def picos(')
end=s.index('# --- Comando (sin ffmpeg)')
bloque=s[start:end]
s=s[:start]+s[end:]
s=s.replace('''from services.video_histogram import (ALTO_ESCALA, ALTO_GRAFICA,
                                      ALTO_SALIDA, ANCHO_SALIDA,
                                      ANCHO_VIDEO, FILTRO_HISTOGRAMA,
                                      draw_yuv_histogram)
from tests.helpers import (fotograma_gris, generar_video,
                           generar_video_de_color, tamano_del_video,
                           tiene_audio)''','''from services.video_histogram import (ALTO_ESCALA, ALTO_GRAFICA,
                                      ALTO_SALIDA, ANCHO_SALIDA,
                                      ANCHO_VIDEO, FILTRO_HISTOGRAMA,
                                      draw_yuv_histogram)
from tests.helpers import (ROJO_YUV, cerca, fotograma_gris, generar_video,
                           generar_video_de_color, picos_yuv,
                           tamano_del_video, tiene_audio)''')
s=s.replace('''# Valores YUV (BT.601, rango limitado) de los colores de los tests.
ROJO_YUV = (81, 90, 240)
GRIS_YUV = (126, 128, 128)''','''# Gris #808080 en YUV (BT.601, rango limitado). El rojo, en helpers.py.
GRIS_YUV = (126, 128, 128)''')
s=s.replace('_cerca(picos(salida)','cerca(picos_yuv(salida)').replace('), picos(salida)','), picos_yuv(salida)')
open(t,'w').write(s)
bloque=bloque.replace('def picos(','def picos_yuv(').replace('def _cerca(','def cerca(')
h='tests/helpers.py'
hs=open(h).read()
hs=hs.replace('from services.ffmpeg_runner import FFmpegError, ffmpeg_work_dir, run_ffmpeg','from services.ffmpeg_runner import FFmpegError, ffmpeg_work_dir, run_ffmpeg\nfrom services.video_histogram import ALTO_ESCALA, ALTO_GRAFICA, ANCHO_VIDEO')
hs=hs.rstrip('\n')+'''


# Rojo puro en YUV (BT.601, rango limitado, como convierte ffmpeg).
# Fuente: https://en.wikipedia.org/wiki/YCbCr#ITU-R_BT.601_conversion
ROJO_YUV = (81, 90, 240)


'''+bloque.rstrip('\n')+'\n'
open(h,'w').write(hs)
a='tests/test_api_video_histogram.py'
s=open(a).read()
s=s.replace('''from tests.helpers import (generar_video, generar_video_de_color,
                           tamano_del_video, tiene_audio)
from tests.test_video_histogram import ROJO_YUV, _cerca, picos''','''from tests.helpers import (ROJO_YUV, cerca, generar_video,
                           generar_video_de_color, picos_yuv,
                           tamano_del_video, tiene_audio)''')
s=s.replace('_cerca(picos(r.content)','cerca(picos_yuv(r.content)').replace('), picos(r.content)','), picos_yuv(r.content)')
open(a,'w').write(s)
EOF
grep -n "picos\|cerca\|ROJO" tests/*.py | grep -v "^tests/helpers.py:.*\"\"\"" ; flake8 app services tests
```

<details><summary>resultado</summary>

```text
Exit code 1
tests/helpers.py:277:ROJO_YUV = (81, 90, 240)
tests/helpers.py:280:def picos_yuv(mp4: bytes) -> list[int]:
tests/helpers.py:304:def cerca(obtenido: list[int], esperado: tuple[int, ...],
tests/test_api_video_histogram.py:20:from tests.helpers import (ROJO_YUV, cerca, generar_video,
tests/test_api_video_histogram.py:21:                           generar_video_de_color, picos_yuv,
tests/test_api_video_histogram.py:35:    """Vídeo rojo -> 200, MP4 de 896x360 sin audio y con los picos de
tests/test_api_video_histogram.py:42:    assert cerca(picos_yuv(r.content), ROJO_YUV), picos_yuv(r.content)
tests/test_video_histogram.py:40:from tests.helpers import (ROJO_YUV, cerca, fotograma_gris, generar_video,
tests/test_video_histogram.py:41:                           generar_video_de_color, picos_yuv,
tests/test_video_histogram.py:135:    """Rojo en yuv420p -> picos en Y=81, U=90, V=240."""
tests/test_video_histogram.py:137:    assert cerca(picos_yuv(salida), ROJO_YUV), picos_yuv(salida)
tests/test_video_histogram.py:148:    assert cerca(picos_yuv(salida), ROJO_YUV), picos_yuv(salida)
tests/test_video_histogram.py:156:    assert cerca(picos_yuv(salida), GRIS_YUV), picos_yuv(salida)
tests/test_video_histogram.py:173:    y con los picos de YUV bien."""
tests/test_video_histogram.py:178:    assert cerca(picos_yuv(salida), ROJO_YUV), picos_yuv(salida)
tests/helpers.py:305:12: E127 continuation line over-indented for visual indent
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -i '' '305s/^            margen/         margen/' tests/helpers.py && sed -n 270,315p tests/helpers.py && flake8 app services tests && python -m pytest tests/test_video_histogram.py tests/test_api_video_histogram.py --no-cov -q 2>&1 | tail -15
```

<details><summary>resultado</summary>

```text
Exit code 1
                    "-c:v", codec, "-pix_fmt", pix_fmt, str(salida)],
                   context="al generar el vídeo de test de un color")
        return salida.read_bytes()


# Rojo puro en YUV (BT.601, rango limitado, como convierte ffmpeg).
# Fuente: https://en.wikipedia.org/wiki/YCbCr#ITU-R_BT.601_conversion
ROJO_YUV = (81, 90, 240)


def picos_yuv(mp4: bytes) -> list[int]:
    """Columna más alta de cada una de las 3 gráficas (Y, U, V) del
    primer fotograma: el valor (0..255) más frecuente de cada componente.

    El histograma ocupa las columnas ``ANCHO_VIDEO..ANCHO_VIDEO+255``; la
    gráfica k va de la fila ``k*(108+12)`` a ``k*(108+12)+107`` (debajo
    está su barra de escala, que no se mira).

    Args:
        mp4: Bytes del vídeo que devuelve ``draw_yuv_histogram``.

    Returns:
        ``[pico_Y, pico_U, pico_V]``.
    """
    gris = fotograma_gris(mp4, 0).astype(float)
    histograma = gris[:, ANCHO_VIDEO:ANCHO_VIDEO + 256]
    resultado = []
    for k in range(3):
        inicio = k * (ALTO_GRAFICA + ALTO_ESCALA)
… (11 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -i '' '305s/^           margen/          margen/' tests/helpers.py && sed -i '' 's/^# --- S2, ex8: vídeo de un solo color ---------------------------------------$/# --- S2, ex8: vídeo de un solo color e histograma -------------------------/' tests/helpers.py && flake8 app services tests && python -m pytest tests/test_video_histogram.py tests/test_api_video_histogram.py --no-cov -q 2>&1 | tail -15
```

<details><summary>resultado</summary>

```text
    @hay_ffmpeg
    def test_real_video_a_la_izquierda_con_bandas(tmp_path):
        """Entrada 4:3 (64x48) -> se escala a 480x360 y se centra en los
        640x360: en el centro está el rojo (Y = 81) y en los laterales,
        negro (Y = 16)."""
        salida = _histograma(tmp_path, generar_video_de_color("red"))
        gris = fotograma_gris(salida, 0).astype(int)
>       assert abs(gris[180, 320] - 81) <= 3
E       assert np.int64(5) <= 3
E        +  where np.int64(5) = abs((np.int64(76) - 81))

tests/test_video_histogram.py:166: AssertionError
=========================== short test summary info ============================
FAILED tests/test_video_histogram.py::test_real_video_a_la_izquierda_con_bandas
1 failed, 20 passed in 1.17s
```

</details>

**🔧 Edit**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_video_histogram.py
--- antes
    640x360: en el centro está el rojo (Y = 81) y en los laterales,
    negro (Y = 16)."""
    salida = _histograma(tmp_path, generar_video_de_color("red"))
    gris = fotograma_gris(salida, 0).astype(int)
    assert abs(gris[180, 320] - 81) <= 3
    assert gris[180, 30] <= 20 and gris[180, 610] <= 20
+++ después
    640x360: en el centro está el rojo y en los laterales, negro.

    OJO: ``fotograma_gris`` saca ``gray``, que es de rango COMPLETO
    (0..255), y ffmpeg estira la Y de rango limitado (16..235): el rojo
    (Y = 81) sale como (81 - 16) * 255 / 219 = 76 y el negro (16), 0."""
    salida = _histograma(tmp_path, generar_video_de_color("red"))
    gris = fotograma_gris(salida, 0).astype(int)
    assert abs(gris[180, 320] - 76) <= 3
    assert gris[180, 30] <= 5 and gris[180, 610] <= 5
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && flake8 app services tests && echo FLAKE_OK && python -m pytest -v 2>&1 | tail -25
```

<details><summary>resultado</summary>

```text
The file /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_video_histogram.py has been updated successfully.

You may not have seen this part of the file. Its first lines and the lines around your edit:
1	"""Tests de services.video_histogram (S2, ex8: histograma YUV).
2	
3	Como ``test_video_motion.py``:
...
159	@hay_ffmpeg
160	def test_real_video_a_la_izquierda_con_bandas(tmp_path):
161	    """Entrada 4:3 (64x48) -> se escala a 480x360 y se centra en los
[your edit]
167	    salida = _histograma(tmp_path, generar_video_de_color("red"))
168	    gris = fotograma_gris(salida, 0).astype(int)
[your edit]
171	
172	
173	@hay_ffmpeg
```

</details>

<details><summary>resultado</summary>

```text
FLAKE_OK
app/routers/video.py            108      0   100%
app/schemas.py                   80      0   100%
services/__init__.py              0      0   100%
services/battle.py               99      0   100%
services/chroma.py               11      0   100%
services/color.py                15      0   100%
services/dct.py                  37      0   100%
services/dwt.py                  23      0   100%
services/ffmpeg_runner.py       125      2    98%   413-415
services/metrics.py              51      0   100%
services/mini_jpeg.py            49      0   100%
services/resize.py                8      0   100%
services/rle.py                  20      0   100%
services/video_chroma.py         12      0   100%
services/video_container.py      35      0   100%
services/video_histogram.py      14      0   100%
services/video_info.py           54      0   100%
services/video_motion.py          7      0   100%
services/video_resize.py          9      0   100%
services/video_tracks.py         25      0   100%
services/zigzag.py               31      0   100%
-----------------------------------------------------------
TOTAL                          1016      5    99%
Required test coverage of 70% reached. Total coverage: 99.51%
======================= 542 passed, 1 skipped in 11.96s ========================
```

</details>

⏺ All 542 tests pass and flake8 is clean. I'll check how ex7 was split into commits so I can match it.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && git log --oneline -25 --stat | grep -v "^ .*|" | head -30
```

<details><summary>resultado</summary>

```text
8be6889 docs: add ex7 agent log and orchestrator review
 2 files changed, 2771 insertions(+), 1 deletion(-)
34de0a0 docs: add S2 ex7 section to PROMPTS.md
 1 file changed, 165 insertions(+)
c081546 docs: soften unverified version claim in ex7 results
 1 file changed, 3 insertions(+), 2 deletions(-)
61512c9 docs: add ex7 motion vector results and screenshots
 5 files changed, 130 insertions(+)
9a39662 docs: state measured duration limit of /video/motion-vectors
 1 file changed, 2 insertions(+), 1 deletion(-)
b37891c docs: document POST /video/motion-vectors in README
 1 file changed, 1 insertion(+)
5c1f346 fix: encode motion vector video at CRF 18 to avoid ghost dots
 2 files changed, 10 insertions(+), 3 deletions(-)
421f92c feat(api): add POST /video/motion-vectors
 2 files changed, 149 insertions(+), 1 deletion(-)
437ffed feat(services): draw macroblocks and motion vectors with codecview
 3 files changed, 338 insertions(+)
8eb9644 docs: record first ex7 ffmpeg command before testing
 1 file changed, 12 insertions(+)
945b486 docs: add ex6 agent log and orchestrator review
 2 files changed, 1579 insertions(+), 1 deletion(-)
c10da97 docs: fix video_info coverage line in ex6 PROMPTS section
 1 file changed, 1 insertion(+), 1 deletion(-)
66272cb docs: add S2 ex6 section to PROMPTS.md
 1 file changed, 100 insertions(+)
e09b82e docs: add ex6 track counter results
 1 file changed, 134 insertions(+)
c38d31c docs: document POST /video/tracks in README
 1 file changed, 1 insertion(+)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && git add services/video_histogram.py tests/test_video_histogram.py tests/helpers.py && git commit -q -m "feat(services): draw YUV histogram next to the video with ffmpeg

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git add app/routers/video.py tests/test_api_video_histogram.py && git commit -q -m "feat(api): add POST /video/histogram

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -2 && git status --short
```

<details><summary>resultado</summary>

```text
a4001fc feat(api): add POST /video/histogram
c6a10fa feat(services): draw YUV histogram next to the video with ffmpeg
?? .coverage
```

</details>

⏺ Now local verification with uvicorn and real curls.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && (uvicorn app.main:app --port 8000 > media/ex8_uvicorn.log 2>&1 &) ; sleep 3; curl -s localhost:8000/health; echo; time curl -s -o media/ex8_hist_local.mp4 -w "HTTP %{http_code}  %{content_type}  %{size_download} bytes\n" -F "file=@media/bbb_20s.mp4" localhost:8000/video/histogram; ffprobe -v error -show_entries stream=codec_name,profile,width,height,pix_fmt,nb_frames:format=duration -of default=nw=1 media/ex8_hist_local.mp4; echo "--- errores"; curl -s -w "  HTTP %{http_code}\n" -F "file=@media/no_video.txt" localhost:8000/video/histogram; curl -s -w "  HTTP %{http_code}\n" -F "file=@media/vacio.mp4" localhost:8000/video/histogram; curl -s -w "  HTTP %{http_code}\n" -X POST localhost:8000/video/histogram | cut -c1-120
```

<details><summary>resultado</summary>

```text
{"status":"ok"}
HTTP 200  video/mp4  2458087 bytes
curl -s -o media/ex8_hist_local.mp4 -w  -F "file=@media/bbb_20s.mp4"   0.00s user 0.01s system 1% cpu 0.715 total
codec_name=h264
profile=High
width=896
height=360
pix_fmt=yuv420p
nb_frames=480
duration=20.000000
--- errores
{"detail":"El archivo no es un vídeo válido o está corrupto."}  HTTP 400
{"detail":"El archivo está vacío."}  HTTP 400
{"detail":[{"type":"missing","loc":["body","file"],"msg":"Field required","input":null}]}  HTTP 422
```

</details>

⏺ Now I'll extract a few frames and look at them, starting with the title (t=1) to compare against colored frames.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && for t in 1 6 12 17; do ffmpeg -v error -y -ss $t -i ex8_hist_local.mp4 -frames:v 1 ex8_local_$t.png; done; ls -la ex8_local_*.png; pkill -f "uvicorn app.main:app --port 8000"; sleep 1; curl -s localhost:8000/health || echo "uvicorn parado"
```

<details><summary>resultado</summary>

```text
-rw-r--r--@ 1 juliocaballerocarrion  staff   29829 Dec 21 19:24 ex8_local_1.png
-rw-r--r--@ 1 juliocaballerocarrion  staff  367221 Dec 21 19:24 ex8_local_12.png
-rw-r--r--@ 1 juliocaballerocarrion  staff  194032 Dec 21 19:24 ex8_local_17.png
-rw-r--r--@ 1 juliocaballerocarrion  staff  209624 Dec 21 19:24 ex8_local_6.png
uvicorn parado
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex8_local_1.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex8_local_6.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex8_local_17.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && for t in 1 6 17; do ffmpeg -v error -ss $t -i bbb_20s.mp4 -frames:v 1 -f rawvideo -pix_fmt yuv420p - | python3 -c "
import sys,numpy as np
d=np.frombuffer(sys.stdin.buffer.read(),np.uint8)
Y=d[:320*180];U=d[320*180:320*180+160*90];V=d[320*180+160*90:]
f=lambda a:f'media={a.mean():.0f} moda={np.bincount(a).argmax()} min={a.min()} max={a.max()} p5-p95={np.percentile(a,5):.0f}-{np.percentile(a,95):.0f}'
print('t=$t');print(' Y',f(Y));print(' U',f(U), ' |U-128|<=16: %.0f%%'%(100*(abs(U.astype(int)-128)<=16).mean()));print(' V',f(V),' |V-128|<=16: %.0f%%'%(100*(abs(V.astype(int)-128)<=16).mean()))"; done
```

<details><summary>resultado</summary>

```text
t=1
 Y media=59 moda=60 min=28 max=66 p5-p95=47-65
 U media=126 moda=125 min=120 max=130 p5-p95=125-129  |U-128|<=16: 100%
 V media=128 moda=131 min=118 max=133 p5-p95=125-131  |V-128|<=16: 100%
t=6
 Y media=171 moda=203 min=41 max=237 p5-p95=85-229
 U media=120 moda=119 min=44 max=153 p5-p95=102-137  |U-128|<=16: 88%
 V media=129 moda=146 min=77 max=154 p5-p95=102-149  |V-128|<=16: 57%
t=17
 Y media=150 moda=157 min=15 max=229 p5-p95=77-214
 U media=133 moda=154 min=46 max=157 p5-p95=98-155  |U-128|<=16: 46%
 V media=127 moda=120 min=81 max=177 p5-p95=111-148  |V-128|<=16: 87%
```

</details>

⏺ The numbers back up the explanation: at t=6, 90% of Y is spread over 85–229, but U only covers 102–137 and V 102–149. Now Docker:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && docker compose up --build -d 2>&1 | tail -4 && sleep 5 && curl -s localhost:8000/health && echo && time curl -s -o media/ex8_hist_docker.mp4 -w "HTTP %{http_code}  %{content_type}  %{size_download} bytes\n" -F "file=@media/bbb_20s.mp4" localhost:8000/video/histogram; ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,nb_frames -of default=nw=1 media/ex8_hist_docker.mp4; curl -s -w "  HTTP %{http_code}\n" -F "file=@media/no_video.txt" localhost:8000/video/histogram; curl -s -w "  HTTP %{http_code}\n" -F "file=@media/vacio.mp4" localhost:8000/video/histogram; docker compose logs ffmpeg | tail -6; docker compose exec ffmpeg ffmpeg -version | head -1
```

<details><summary>resultado</summary>

```text
 Container practice1-ffmpeg-1 Starting 
 Container practice1-ffmpeg-1 Started 
 Container practice1-api-1 Starting 
 Container practice1-api-1 Started 
{"status":"ok"}
HTTP 200  video/mp4  2454495 bytes
curl -s -o media/ex8_hist_docker.mp4 -w  -F "file=@media/bbb_20s.mp4"   0.00s user 0.01s system 0% cpu 10.740 total
codec_name=h264
width=896
height=360
pix_fmt=yuv420p
nb_frames=480
{"detail":"El archivo no es un vídeo válido o está corrupto."}  HTTP 400
{"detail":"El archivo está vacío."}  HTTP 400
ffmpeg-1  | 2026-12-21T18:24:30Z [worker] ba57e01d5adf4891ad93ecb7ffc57cf2 empieza ffmpeg (11 argumentos)
ffmpeg-1  | 2026-12-21T18:24:30Z [worker] ba57e01d5adf4891ad93ecb7ffc57cf2 termina código=0
ffmpeg-1  | 2026-12-21T18:24:31Z [worker] e28b77cfac524ed5abc0a39830c9c23a empieza ffmpeg (15 argumentos)
ffmpeg-1  | 2026-12-21T18:24:40Z [worker] e28b77cfac524ed5abc0a39830c9c23a termina código=0
ffmpeg-1  | 2026-12-21T18:24:41Z [worker] ce7b960558db4ed5947d1a846edebc66 empieza ffmpeg (11 argumentos)
ffmpeg-1  | 2026-12-21T18:24:41Z [worker] ce7b960558db4ed5947d1a846edebc66 termina código=183
ffmpeg version 8.1.4 Copyright (c) 2000-2026 the FFmpeg developers
```

</details>

⏺ It works in Docker: 10.7 s for 20 s of video on the worker's single CPU. That means the 30 s timeout limits the duration, so I'll measure where it breaks and also run the tests inside Docker.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && for s in 40 60; do ffmpeg -v error -y -i media/bbb.mp4 -t $s -c copy media/bbb_${s}s.mp4; /usr/bin/time -p curl -s -o /dev/null -w "${s}s: HTTP %{http_code}  %{time_total}s\n" -F "file=@media/bbb_${s}s.mp4" localhost:8000/video/histogram 2>/dev/null; done; docker compose run --rm api pytest -q tests/test_video_histogram.py tests/test_api_video_histogram.py --no-cov 2>&1 | tail -3
```

<details><summary>resultado</summary>

```text
40s: HTTP 200  21.280052s
60s: HTTP 500  30.491066s
 Container practice1-api-run-e4a022f1ff30 Created 
.....sssssss.........                                                    [100%]
14 passed, 7 skipped in 6.35s
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && docker compose logs ffmpeg | tail -4; docker compose down 2>&1 | tail -1; ffmpeg -v error -y -ss 6 -i media/ex8_hist_docker.mp4 -frames:v 1 screenshots/s2/ex8_histogram.png && ls -la screenshots/s2/ex8_histogram.png
```

<details><summary>resultado</summary>

```text
ffmpeg-1  | 2026-12-21T18:25:45Z [worker] 1411deea14aa4263b786fb86240e78a9 empieza ffmpeg (11 argumentos)
ffmpeg-1  | 2026-12-21T18:25:45Z [worker] 1411deea14aa4263b786fb86240e78a9 termina código=183
ffmpeg-1  | 2026-12-21T18:25:45Z [worker] 81cd43a85f0a48a7a3e52c304b28985a empieza ffmpeg (11 argumentos)
ffmpeg-1  | 2026-12-21T18:25:45Z [worker] 81cd43a85f0a48a7a3e52c304b28985a termina código=183
 Network practice1_default Removed 
-rw-r--r--@ 1 juliocaballerocarrion  staff  209489 Dec 21 19:25 screenshots/s2/ex8_histogram.png
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/screenshots/s2/ex8_histogram.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

⏺ The screenshot shows the video plus all three graphs. Now the docs. First I'll look at the format of the ex7 sections:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 583,620p S2_RESULTS.md; echo ......; tail -n +3405 PROMPTS.md | grep -n "^##" ; awk 'NR>=3405' PROMPTS.md | sed -n '/^## Ejercicio 7 – Macroblocks and motion vectors/,$p' | head -5; grep -n "^## Ejercicio 7" PROMPTS.md
```

<details><summary>resultado</summary>

```text
## Ejercicio 7 – Macroblocks y motion vectors

### Primer comando de la IA

Escrito antes de probar nada ni de mirar la ayuda de ffmpeg (se deja tal
cual; lo que estaba mal se explica en *Qué estaba mal*):

```bash
ffmpeg -flags2 +export_mvs -debug vis_mb_type -i media/bbb_20s.mp4 \
  -vf codecview=mv=pf+bf+bb -c:v libx264 -an media/bbb_mv.mp4
```

### Qué estaba mal

Versiones: **ffmpeg 9.1** en el Mac y **ffmpeg 8.1.4** en el contenedor
(Alpine 3.24). Las dos tienen lo mismo para este ejercicio
(`codecview` con `block`, `-flags2 +export_mvs`,
`-export_side_data +venc_params`).

1. **`-debug vis_mb_type` ya no existe.** El primer comando no llega a
   arrancar:

   ```text
   [h264] [Eval] Undefined constant or missing '(' in 'vis_mb_type'
   [h264] Unable to parse "debug" option value "vis_mb_type"
   [h264] Error setting option debug to value vis_mb_type.
   Error applying decoder options: Invalid argument
   Exiting with exit code -22
   ```

… (22 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n '3405,3410p;3469,3480p;3555,3600p' PROMPTS.md; tail -20 PROMPTS.md; tail -30 S2_RESULTS.md
```

<details><summary>resultado</summary>

```text
## Ejercicio 7 – Macroblocks y motion vectors

### Prompt

~~~~markdown
# S2 "MPEG-4 Lab" – instrucciones comunes (léelas antes del ejercicio)
~~~~

### Log del agente

[agent_logs/ex7_motion_vectors.md](agent_logs/ex7_motion_vectors.md)

### Qué hizo la IA

- **Paso 0**: apuntó en `S2_RESULTS.md` su primer comando sin probar nada
  (`-flags2 +export_mvs -debug vis_mb_type ... -vf codecview=mv=pf+bf+bb`)
  y lo commiteó solo.
- **Probar y arreglar**: el primer comando falla (`vis_mb_type` ya no
- El trabajador no ha comprobado la versión exacta en la que ffmpeg quitó `-debug vis_mb_type`.

### Qué tuve que arreglar a mano

### Cómo lo he verificado

```text
# --- Primer comando (tal cual) ---
$ ffmpeg -version | head -1                      # Mac
ffmpeg version 9.1 Copyright (c) 2000-2026 the FFmpeg developers
$ docker compose run --rm --entrypoint sh ffmpeg -c 'ffmpeg -version | head -1'
ffmpeg version 8.1.4 Copyright (c) 2000-2026 the FFmpeg developers
… (84 líneas más)
```

</details>

⏺ I'll add the README row (ex7 did the same), then S2_RESULTS and PROMPTS.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python3 - <<'EOF'
p='README.md'
s=open(p).read()
linea=[l for l in s.splitlines() if l.startswith('| `POST /video/motion-vectors`')][0]
nueva='| `POST /video/histogram` | El vídeo (escalado a 640x360 sin deformar) con su histograma Y, U, V al lado (filtro `histogram`; siempre se mide en YUV, aunque la entrada sea RGB). Tiene que procesarse en < 30 s (~40 s de vídeo a 320x180) | vídeo (máx. 100 MB) | MP4 896x360 (H.264, sin audio) |'
s=s.replace(linea, linea+'\n'+nueva)
open(p,'w').write(s)
EOF
git diff --stat; source .venv/bin/activate; python -m pytest tests/test_video_histogram.py tests/test_api_video_histogram.py --no-cov -q 2>&1 | tail -2
```

<details><summary>resultado</summary>

```text
 README.md | 1 +
 1 file changed, 1 insertion(+)
.....................                                                    [100%]
21 passed in 1.18s
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && git add README.md && git commit -q -m "docs: document POST /video/histogram in README

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && cat >> S2_RESULTS.md <<'EOF'

## Ejercicio 8 – Histograma YUV

`POST /video/histogram` (`app/routers/video.py`, service
`services/video_histogram.py`). Entrada: un vídeo. Salida: MP4 de
**896x360** (H.264 High, `yuv420p`, sin audio). A la izquierda está el
vídeo (640x360) y a la derecha, para **cada fotograma**, su histograma
**Y, U, V** (256x360).

### Captura

`screenshots/s2/ex8_histogram.png`: segundo 6 de `media/bbb_20s.mp4`
(nubes rosas y árboles), sacado de la salida de **Docker**.

![](screenshots/s2/ex8_histogram.png)

### Comando

```bash
curl -F "file=@media/bbb_20s.mp4" -o media/ex8_hist_docker.mp4 \
  http://localhost:8000/video/histogram
```

Lo que ejecuta el worker (`FILTRO_HISTOGRAMA`, aquí en varias líneas):

```bash
ffmpeg -y -i entrada -filter_complex "
  [0:v:0]format=yuv420p|yuv422p|yuv444p,split=2[v][h];
  [v]scale=640:360:force_original_aspect_ratio=decrease:force_divisible_by=2,
     pad=640:360:(ow-iw)/2:(oh-ih)/2,setsar=1[izq];
  [h]histogram=display_mode=stack:level_height=108:scale_height=12:components=7[der];
  [izq][der]hstack=inputs=2,format=yuv420p[out]" \
  -map "[out]" -c:v libx264 -crf 18 -pix_fmt yuv420p -an salida.mp4
```

| Pieza | Qué hace |
|---|---|
| `format=yuv420p\|yuv422p\|yuv444p` | Hace que `histogram` reciba YUV de 8 bits. Si la entrada ya es uno de esos tres formatos (BBB es `yuv420p`), no se toca y U/V se cuentan con las muestras de croma reales. Si no, se convierte (ver abajo). |
| `split=2[v][h]` | Duplica el vídeo: una copia para mostrarlo y otra para medirlo. El histograma se mide **antes** de escalar, así cuenta los píxeles originales y no los interpolados. |
| `scale=...:force_original_aspect_ratio=decrease:force_divisible_by=2` | Hace que el vídeo quepa en 640x360 sin deformarlo, con un tamaño par. |
| `pad=640:360:(ow-iw)/2:(oh-ih)/2` | Lo centra y rellena con negro si no es 16:9. |
| `setsar=1` | Deja los píxeles cuadrados en la salida. |
| `histogram=display_mode=stack` | Pone las 3 gráficas una **debajo** de otra (`parade` las pondría en fila, y `overlay` las pintaría una encima de otra). |
| `level_height=108:scale_height=12` | Cada gráfica mide 108 px de alto, más una barra de 12 px. En total, 3 x (108 + 12) = **360**, el mismo alto que el vídeo. `hstack` lo necesita. |
| `components=7` | Máscara de bits: 1 (Y) + 2 (U) + 4 (V) = 7. El 8 sería el alfa. |
| `hstack=inputs=2` | Pone el vídeo y el histograma uno al lado del otro: 640 + 256 = 896. |
| `format=yuv420p` (al final) | `histogram` saca `yuv444p` (comprobado con ffprobe), y se pasa a 4:2:0 para que lo reproduzca cualquier navegador. |
| `-map "[out]"`, `-an` | La salida es solo lo que sale del grafo, sin audio (como en el ex7). |
| `-c:v libx264 -crf 18` | Las barras son líneas de 1 px: con más calidad se emborronan menos (el mismo motivo que en el ex7). |

### Por qué lo que se dibuja es Y, U, V y no R, G, B

`histogram` **no convierte nada**: dibuja los planos del formato de píxel
que le llega. Prueba con un vídeo rojo puro guardado en RGB (FFV1 `gbrp`),
leyendo en qué columna está el pico de cada gráfica:

| Filtro | Picos de las 3 gráficas |
|---|---|
| `histogram` (sin `format` delante) | 254, 0, 0 → son los planos RGB |
| `format=yuv420p\|yuv422p\|yuv444p,histogram` | **81, 90, 240** → Y, Cb y Cr del rojo en BT.601 (rango limitado) |

Con BBB (H.264 `yuv420p`) daría igual, porque ya es YUV. Pero con el
`format` delante el endpoint dibuja YUV con cualquier entrada. Lo
comprueban `test_real_entrada_rgb_tambien_dibuja_yuv` y
`test_real_rojo_dibuja_y_u_v`.

Las barras de escala bajo cada gráfica también lo dicen:

- la de Y va de negro a blanco;
- la de U va de verde-amarillo a azul-violeta (Cb = diferencia de azul);
- la de V va de verde a rojo-rosa (Cr = diferencia de rojo).

Si fueran R, G y B, las barras serían rojo, verde y azul.

### Cómo se lee el histograma

- **Eje X** (256 columnas): el valor de la componente, de 0 a 255, de
  izquierda a derecha.
- **Altura de cada columna**: cuántos píxeles del fotograma tienen ese
  valor. Es una escala lineal, normalizada al pico más alto de esa
  gráfica, así que solo se comparan formas, no alturas entre gráficas.
- El histograma cambia en **cada fotograma**: en el vídeo se ve moverse al
  cambiar el plano.

Medidas reales de `bbb_20s.mp4` (fotograma decodificado en `yuv420p` y
contado con numpy; p5–p95 es el rango donde cae el 90 % central):

| t | Escena | Y: media / moda / p5–p95 | U: p5–p95 (en 128 ± 16) | V: p5–p95 (en 128 ± 16) |
|---|---|---|---|---|
| 1 s | título, casi negro | 59 / 60 / 47–65 | 125–129 (100 %) | 125–131 (100 %) |
| 6 s | nubes rosas + árboles (captura) | 171 / 203 / 85–229 | 102–137 (88 %) | 102–149 (57 %) |
| 17 s | pájaro, cielo azul | 150 / 157 / 77–214 | 98–155 (46 %) | 111–148 (87 %) |

**Forma de Y (luma = brillo).** En la captura (6 s), Y está muy cargada
a la **derecha**, con un pico alto hacia 200–230: es el cielo y las nubes,
casi blancos, que ocupan media imagen. Hay una cola larga y baja hacia la
izquierda, que son los árboles, más oscuros y con mucha textura (muchos
valores distintos, pocos píxeles en cada uno). La forma de Y es la
exposición de la imagen:

- cargada a la izquierda = imagen oscura. En el título (1 s), todo Y cae
  en 47–65 y es un pico estrecho;
- cargada a la derecha = imagen clara;
- estrecha = poco contraste;
- ancha = mucho contraste.

Y nunca baja de 16 ni sube de 235 (mín. 15, máx. 237 por el redondeo del
encoder): es **rango limitado** (`tv`), donde 16 es el negro y 235 el
blanco.

**Por qué U y V se concentran alrededor de 128.** U = Cb (azul menos luma)
y V = Cr (rojo menos luma) son **diferencias de color**, con un offset de
128. Un gris (R = G = B) da U = V = 128 exactos (lo comprueba
`test_real_gris_tiene_u_y_v_en_128`). Cuanto más lejos de 128, más
saturado está el color:

- U > 128 tira a azul y U < 128 a amarillo;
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
(un histograma estrecho quiere decir poca varianza): guardarlas a 1/4
de resolución (4:2:0) pierde poco. Y Y, que es la que tiene el detalle y
el rango, se queda entera.

### Límite de duración (Docker, worker con 1 CPU)

Hay que recodificar 896x360 a 24 fps, y el worker espera como mucho 30 s
(`FFMPEG_TIMEOUT`):

| Entrada (320x180) | Resultado | Tiempo total de la petición |
|---|---|---|
| `bbb_20s.mp4` (20 s) | 200 | 10,7 s |
| primeros 40 s de `bbb.mp4` | 200 | 21,3 s |
| primeros 60 s de `bbb.mp4` | **500** (timeout) | 30,5 s |

En local (Mac, todos los núcleos) los 20 s tardan 0,7 s.

### Errores

| Caso | Dónde | Respuesta |
|---|---|---|
| `media/no_video.txt` | local y Docker | 400 `El archivo no es un vídeo válido o está corrupto.` |
| archivo vacío | local y Docker | 400 `El archivo está vacío.` |
| sin `file` | local | 422 |
| vídeo demasiado largo (60 s) | Docker | 500 (timeout del worker) |
EOF
git add S2_RESULTS.md screenshots/s2/ex8_histogram.png && git commit -q -m "docs: add ex8 YUV histogram results and screenshot

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1
```

<details><summary>resultado</summary>

```text
a420102 docs: add ex8 YUV histogram results and screenshot
```

</details>

⏺ Now `PROMPTS.md`. I'll grab the real verbose output of the new tests to include there:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && python -m pytest -v 2>&1 | grep -E "histogram|TOTAL|Required|passed" | sed 's/  */ /g'
```

<details><summary>resultado</summary>

```text
tests/test_api_video_histogram.py::test_devuelve_mp4_con_el_histograma PASSED [ 20%]
tests/test_api_video_histogram.py::test_entrada_con_audio_sale_sin_audio PASSED [ 20%]
tests/test_api_video_histogram.py::test_archivo_que_no_es_video_da_400[texto] PASSED [ 20%]
tests/test_api_video_histogram.py::test_archivo_que_no_es_video_da_400[ceros] PASSED [ 21%]
tests/test_api_video_histogram.py::test_archivo_vacio_da_400 PASSED [ 21%]
tests/test_api_video_histogram.py::test_falta_el_archivo_da_422 PASSED [ 21%]
tests/test_api_video_histogram.py::test_errores_al_dibujar_dan_500[error0-ffmpeg fall\xf3 al dibujar el histograma YUV] PASSED [ 21%]
tests/test_api_video_histogram.py::test_errores_al_dibujar_dan_500[error1-no responde] PASSED [ 21%]
tests/test_api_video_histogram.py::test_errores_al_dibujar_dan_500[error2-no est\xe1 instalado] PASSED [ 22%]
tests/test_video_histogram.py::test_comando_exacto PASSED [ 86%]
tests/test_video_histogram.py::test_filtro_pasa_a_yuv_antes_del_histograma PASSED [ 86%]
tests/test_video_histogram.py::test_alturas_cuadran_para_hstack PASSED [ 86%]
tests/test_video_histogram.py::test_devuelve_la_ruta_como_path PASSED [ 86%]
tests/test_video_histogram.py::test_lanza_error_si_ffmpeg_falla PASSED [ 87%]
tests/test_video_histogram.py::test_real_mp4_896x360_sin_audio PASSED [ 87%]
tests/test_video_histogram.py::test_real_rojo_dibuja_y_u_v PASSED [ 87%]
tests/test_video_histogram.py::test_real_entrada_rgb_tambien_dibuja_yuv PASSED [ 87%]
tests/test_video_histogram.py::test_real_gris_tiene_u_y_v_en_128 PASSED [ 87%]
tests/test_video_histogram.py::test_real_video_a_la_izquierda_con_bandas PASSED [ 88%]
tests/test_video_histogram.py::test_real_tamano_impar_en_444 PASSED [ 88%]
tests/test_video_histogram.py::test_real_cada_fotograma_tiene_su_histograma PASSED [ 88%]
services/video_histogram.py 14 0 100%
TOTAL 1016 5 99%
Required test coverage of 70% reached. Total coverage: 99.51%
======================= 542 passed, 1 skipped in 11.87s ========================
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> PROMPTS.md <<'EOF'

## Ejercicio 8 – Histograma YUV

### Prompt

<!-- PROMPT_EX8 -->

### Log del agente

[agent_logs/ex8_histogram.md](agent_logs/ex8_histogram.md)

### Qué hizo la IA

- **Service** `services/video_histogram.py` (`draw_yuv_histogram`): una sola
  llamada a `run_ffmpeg` con un `-filter_complex` que hace:
  1. `format=yuv420p|yuv422p|yuv444p`, para que el histograma se mida
     siempre en YUV;
  2. `split`;
  3. a un lado, el vídeo con `scale` + `pad` a 640x360 sin deformar;
  4. al otro, `histogram` en modo `stack` con Y, U y V, que mide
     256x360;
  5. `hstack`;
  6. `format=yuv420p`.

  Sale un MP4 H.264 de 896x360, sin audio.
- **Endpoint** `POST /video/histogram` en `app/routers/video.py`. Usa el
  mismo flujo que `/video/resize` y `/video/motion-vectors`
  (`_procesar_video`): 400 si está vacío o no es un vídeo, 500 si ffmpeg
  falla o el worker no responde.
- **Tests**:
  - `tests/test_video_histogram.py` (12): el comando exacto con
    `subprocess.run` parcheado, y con ffmpeg de verdad. Con vídeos de un
    solo color mira en qué columna está el pico de cada gráfica: rojo →
    Y=81, U=90, V=240, también con la entrada en RGB (FFV1 `gbrp`); gris
    → U=V=128. También comprueba un tamaño impar en 4:4:4 y las bandas
    negras.
  - `tests/test_api_video_histogram.py` (9).
  - Helpers nuevos en `tests/helpers.py`: `generar_video_de_color`,
    `picos_yuv`, `cerca` y `ROJO_YUV`.
- **Docs**:
  - Fila en `README.md`.
  - `S2_RESULTS.md`, Ejercicio 8: la captura, el comando con una tabla de
    cada pieza, la prueba de YUV contra RGB, cómo leer el histograma con
    medidas reales de 3 fotogramas de BBB, el límite de duración en
    Docker y los errores.
  - Captura `screenshots/s2/ex8_histogram.png`.
- Commits:
  - `feat(services): draw YUV histogram next to the video with ffmpeg`
  - `feat(api): add POST /video/histogram`
  - `docs: document POST /video/histogram in README`
  - `docs: add ex8 YUV histogram results and screenshot`
  - y este (`docs: add S2 ex8 section to PROMPTS.md`).

### Decisiones

- **Vídeo y histograma lado a lado (`hstack`), con salida de tamaño fijo
  896x360.** El histograma en modo `stack` mide 256 de ancho y
  3 x (`level_height` + `scale_height`) de alto. Con 108 + 12 salen
  exactamente 360, la altura del vídeo a 640x360 (16:9, como BBB), así
  que `hstack` no necesita escalar el histograma (escalarlo emborronaría
  las barras de 1 px). Lo descartado:
  - debajo (`vstack` con `parade`): habría que igualar anchos de 768;
  - el histograma a la altura nativa del vídeo (180): 3 gráficas de 48
    px no se leen.
- **El vídeo se escala a 640x360 aunque sea más pequeño (BBB es
  320x180).** Así las gráficas tienen un tamaño legible y la salida es
  siempre igual. `pad` añade bandas negras si no es 16:9, en vez de
  deformarlo.
- **`format=yuv420p|yuv422p|yuv444p` antes de `histogram`, y no un
  formato fijo.** Con una lista, ffmpeg no toca la entrada si ya está en
  uno de esos formatos, así que las muestras de U/V son las reales, sin
  interpolar ni promediar. Si es RGB o de 10 bits, la convierte. Probado:
  sin el `format`, un vídeo RGB da los picos de RGB (254, 0, 0); con él,
  los de YUV (81, 90, 240).
- **`split` antes de `scale`**: el histograma cuenta los píxeles del
  fotograma original, no los del escalado.
- **Sin audio (`-an`)**, como en el ex7: el resultado es una
  visualización.
- **`-crf 18`**: mismo motivo que en el ex7. Son líneas finas de 1 px.
- **Escala lineal** (`levels_mode` por defecto) y colores por defecto
  (blanco sobre negro). Así la barra de escala de debajo de cada gráfica
  sale en color y deja ver qué componente es (Y gris, U verde→violeta,
  V verde→rojo).
- **No se cambia ningún límite.** En Docker, 40 s de BBB tardan 21 s y
  60 s dan 500 por el timeout de 30 s. Queda documentado en el docstring,
  el README y `S2_RESULTS.md`.
- **Corregido antes de commitear**: el primer docstring decía que
  `hstack` falla sin `setsar=1`. Lo probé, no falla, y lo cambié por el
  motivo real: sin `setsar`, el MP4 heredaría un SAR no cuadrado y el
  reproductor estiraría todo.

### Qué tuve que arreglar a mano

### Cómo lo he verificado

```text
# --- Prototipo y prueba YUV contra RGB (ffmpeg 9.1 en el Mac) ---
$ ffmpeg -h filter=histogram | grep -E "level_height|display_mode|components"
   level_height      <int>   set level height (from 50 to 2048) (default 200)
   display_mode      <int>   set display mode (from 0 to 2) (default stack)
   components        <int>   set color components to display (from 1 to 15) (default 7)
$ ffmpeg -f lavfi -i color=c=red:size=64x48:rate=10:duration=1 -c:v ffv1 -pix_fmt gbrp red_gbrp.mkv
picos con "histogram"                                     -> [254, 0, 0]   (RGB)
picos con "format=yuv420p|yuv422p|yuv444p,histogram"      -> [81, 90, 240] (YUV)
$ ffprobe ... (format=yuv420p,histogram)  -> width=256 height=636 pix_fmt=yuv444p

# --- Tests y estilo ---
$ python -m pytest -v
tests/test_api_video_histogram.py ... 9 PASSED
tests/test_video_histogram.py ... 12 PASSED
services/video_histogram.py 14 0 100%
TOTAL 1016 5 99%
Required test coverage of 70% reached. Total coverage: 99.51%
======================= 542 passed, 1 skipped in 11.87s ========================
$ flake8 app services tests
(sin errores)

# --- Local (uvicorn --port 8000) ---
$ curl -F "file=@media/bbb_20s.mp4" -o media/ex8_hist_local.mp4 localhost:8000/video/histogram
HTTP 200  video/mp4  2458087 bytes       (0,7 s)
$ ffprobe ... media/ex8_hist_local.mp4
codec_name=h264 profile=High width=896 height=360 pix_fmt=yuv420p nb_frames=480 duration=20.000000
$ curl -F "file=@media/no_video.txt" ...   {"detail":"El archivo no es un vídeo válido o está corrupto."}  HTTP 400
$ curl -F "file=@media/vacio.mp4" ...      {"detail":"El archivo está vacío."}  HTTP 400
$ curl -X POST localhost:8000/video/histogram    {"detail":[{"type":"missing",...}]}  HTTP 422
(uvicorn parado al acabar)

# --- Docker (docker compose up --build -d; worker con ffmpeg 8.1.4) ---
$ curl -F "file=@media/bbb_20s.mp4" -o media/ex8_hist_docker.mp4 localhost:8000/video/histogram
HTTP 200  video/mp4  2454495 bytes       (10,7 s)
$ ffprobe ... media/ex8_hist_docker.mp4
codec_name=h264 width=896 height=360 pix_fmt=yuv420p nb_frames=480
no_video.txt -> 400, vacío -> 400 (mismos mensajes)
40 s de bbb.mp4 -> HTTP 200 en 21,3 s ; 60 s -> HTTP 500 en 30,5 s (timeout)
$ docker compose logs ffmpeg | tail
[worker] ... empieza ffmpeg (11 argumentos)    termina código=0    (check_video)
[worker] ... empieza ffmpeg (15 argumentos)    termina código=0    (el histograma, 9 s)
[worker] ... empieza ffmpeg (11 argumentos)    termina código=183  (no_video.txt)
$ docker compose run --rm api pytest -q tests/test_video_histogram.py tests/test_api_video_histogram.py --no-cov
14 passed, 7 skipped in 6.35s     (los 7 skip: tests del service con ffmpeg real; la imagen de la API no tiene ffmpeg)
$ docker compose down

# --- Fotogramas mirados con Read ---
media/ex8_local_1.png   título oscuro: Y estrecha a la izquierda, U y V = un pico fino en 128
media/ex8_local_6.png   nubes + árboles: Y cargada a la derecha, U/V estrechas, V con pico > 128
media/ex8_local_17.png  pájaro y cielo azul: U desplazada a la derecha (azul)
screenshots/s2/ex8_histogram.png  (t = 6 s, salida de Docker): vídeo + las 3 gráficas con sus barras de escala
```
EOF
git add PROMPTS.md && git commit -q -m "docs: add S2 ex8 section to PROMPTS.md

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -6 && git status --short
```

<details><summary>resultado</summary>

```text
60e9bce docs: add S2 ex8 section to PROMPTS.md
a420102 docs: add ex8 YUV histogram results and screenshot
10fcb52 docs: document POST /video/histogram in README
a4001fc feat(api): add POST /video/histogram
c6a10fa feat(services): draw YUV histogram next to the video with ffmpeg
8be6889 docs: add ex7 agent log and orchestrator review
?? .coverage
```

</details>

⏺ Julio, el ejercicio 8 está hecho: `POST /video/histogram` devuelve un MP4 con el vídeo a la izquierda y su histograma Y, U, V a la derecha, y funciona en local y en Docker. Los tests pasan (542 pasan, 1 skip, cobertura 99,5 %), flake8 no da errores y he mirado los fotogramas de la salida con Read.

## 1. Qué he hecho

- **Service** `services/video_histogram.py`: una sola llamada a `run_ffmpeg` con un `-filter_complex`. La salida es siempre de 896x360 (H.264 `yuv420p`, sin audio).
- **Endpoint** `POST /video/histogram` en `app/routers/video.py`. Usa el mismo flujo que los demás: 400 si el archivo está vacío o no es un vídeo, 422 si falta el archivo, 500 si ffmpeg falla o el worker no responde.
- **Tests**: 12 del service y 9 del endpoint. Usan vídeos de un solo color y miran en qué columna sale el pico de cada gráfica:
  - rojo da Y=81, U=90, V=240, también si la entrada está en RGB;
  - gris da U=V=128.
- **Captura** `screenshots/s2/ex8_histogram.png`: el segundo 6 de BBB (nubes rosas y árboles), sacado de la salida de Docker.
- **Docs**:
  - `S2_RESULTS.md` (Ejercicio 8): la captura, el comando, una tabla con cada pieza del filtro, cómo se lee el histograma con medidas reales de 3 fotogramas, el límite de duración y los errores.
  - Una fila nueva en `README.md`.
  - La sección de `PROMPTS.md`, con *Qué tuve que arreglar a mano* vacío.

**Commits:** `c6a10fa` feat(services), `a4001fc` feat(api), `10fcb52` docs README, `a420102` docs resultados y captura, `60e9bce` docs PROMPTS. No he hecho push ni he cambiado de rama.

## 2. Problemas o dudas que quedan

- **Límite de duración en Docker:** 20 s de BBB tardan 10,7 s y 40 s tardan 21 s. Con 60 s se pasa de los 30 s de espera al worker y da 500. No he cambiado ningún límite; está apuntado en el README y en `S2_RESULTS.md`.
- **Decisiones que tomé sin poder preguntarte** (están en *Decisiones* de `PROMPTS.md`):
  - el vídeo se escala siempre a 640x360, aunque BBB es 320x180;
  - la salida va sin audio, como en el ex7.
- **Una corrección mía antes de commitear:** el primer docstring decía que `hstack` falla sin `setsar=1`. Lo probé, no falla, y lo cambié por el motivo real.
- En Docker, los 7 tests del service con ffmpeg real hacen skip porque la imagen de la API no tiene ffmpeg (igual que en el ex7). Los del endpoint sí se ejecutan contra el worker.

## 3. EXPLÍCAMELO TODO

**Qué es un histograma.** Para cada valor posible (0–255) cuenta cuántos píxeles del fotograma lo tienen. No dice *dónde* están los píxeles, solo *cuántos* hay de cada valor. El filtro `histogram` hace esto para cada fotograma y lo dibuja: 256 columnas, y cada columna es más alta cuantos más píxeles tienen ese valor (escala lineal, ajustada al pico más alto).

**Las piezas del filtro:**

- **`format=yuv420p|yuv422p|yuv444p`**: esto es lo más importante. `histogram` no convierte nada: dibuja los planos del formato de píxel que le llega. Si le llega RGB, dibuja R, G y B. Lo he probado con un vídeo rojo guardado en RGB:
  - sin el `format` delante, los picos salen en 254, 0, 0 (son los planos RGB);
  - con él, salen en 81, 90, 240, que son la Y, Cb y Cr del rojo en BT.601.

  Al darle una *lista* de formatos, si la entrada ya es uno de ellos (BBB es `yuv420p`) no se toca, y se cuentan las muestras de croma reales.
- **`split=2`** duplica el vídeo: una copia para mostrarla y otra para medirla. Va antes del `scale` para medir los píxeles originales y no los interpolados.
- **`scale=640:360:force_original_aspect_ratio=decrease:force_divisible_by=2`, `pad` y `setsar=1`**: hacen que el vídeo quepa en 640x360 sin deformarlo, con tamaño par (`yuv420p` lo exige), centrado con bandas negras si no es 16:9, y con píxeles cuadrados.
- **`histogram=display_mode=stack:level_height=108:scale_height=12:components=7`**: pone las 3 gráficas una debajo de otra. Cada una mide 108 px más una barra de escala de 12, y 3 × 120 = 360, la misma altura que el vídeo, que es lo que necesita `hstack`. `components=7` es una máscara de bits: 1 (Y) + 2 (U) + 4 (V).
- **`hstack`** pone las dos cosas una al lado de la otra: 640 + 256 = 896.
- **`format=yuv420p` al final**: `histogram` saca `yuv444p` (lo comprobé con ffprobe), y se pasa a 4:2:0 para que lo reproduzca cualquier navegador.
- **`-map "[out]"`, `-c:v libx264 -crf 18`, `-an`**: la salida es la etiqueta `[out]` del grafo. CRF 18 porque las barras son líneas de 1 px y con más compresión se emborronan. `-an` quita el audio.

**Cómo se lee, y la relación con la teoría:**

- **Y (luma) = brillo.** Si está cargada a la izquierda, la imagen es oscura (el título: todo Y cae entre 47 y 65). Si está cargada a la derecha, es clara (en la captura, el cielo da un pico hacia 200–230). Si es estrecha, hay poco contraste; si es ancha, mucho. Además vive en 16–235, que es el **rango limitado** (`tv`): 16 es el negro y 235 el blanco.
- **U (Cb) y V (Cr) = diferencias de color** (azul menos luma y rojo menos luma), con un offset de 128. Un gris da U = V = 128 exactos; cuanto más lejos de 128, más saturado está el color. BBB es poco saturado, así que U y V son estrechas y están alrededor de 128. Medido en la captura:
  - el 90 % de U cae en 102–137, mientras que Y ocupa 85–229;
  - V tiene un pico en 146 (mayor que 128): son las nubes rosas, que tiran a rojo;
  - a los 17 s, U se va hacia 154: es el cielo azul.
- **Por qué importa para comprimir:** casi toda la información está en Y, y U y V varían poco. Por eso el 4:2:0 del ex3 (croma a 1/4 de resolución) apenas se nota, y por eso todos los códecs (JPEG, MPEG-4, H.264) trabajan en YUV y no en RGB: separar el brillo del color es lo que permite comprimir el color mucho más.

**Preguntas que te podría hacer el profe:**

1. *¿Cómo sabes que lo que se dibuja es YUV y no RGB?* Porque `histogram` dibuja los planos del formato que le llega, y yo fuerzo YUV con `format` delante. Se comprueba con un vídeo rojo: en RGB los picos estarían en 255, 0, 0, y salen en 81, 90, 240, que son los de YCbCr. Las barras de escala también lo dicen: gris, verde→violeta y verde→rojo, en lugar de rojo, verde y azul.
2. *¿Por qué U y V se concentran en 128 y qué significa que se alejen?* Son diferencias de color con un offset de 128; un píxel sin color (gris) da exactamente 128. Alejarse de 128 es tener más saturación: U por encima de 128 tira a azul y por debajo a amarillo; V por encima tira a rojo y por debajo a verde.
3. *¿Qué tiene que ver esto con el submuestreo 4:2:0?* Si los histogramas de U y V son estrechos, tienen poca varianza, es decir, poca información, y el ojo además es menos sensible al color que al brillo. Guardar U y V a menor resolución pierde poco, y Y, que tiene el detalle, se queda entera.

*Fin del turno · 456 s · 39 pasos · success*

