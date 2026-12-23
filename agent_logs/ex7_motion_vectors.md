# S2 – Ejercicio 7: Macroblocks y motion vectors (trabajador)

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
# Ejercicio 7 – Macroblocks y motion vectors

> **Macroblocks & motion vectors.** Create an endpoint that outputs a video showing the macroblocks and the motion vectors. Warning: the AI will probably get this one wrong. Verify everything.
> Deliver: the video + the first command the AI gave you and what was wrong

## Paso 0 (antes de nada): tu primer comando

**Antes de buscar nada, de mirar `ffmpeg -h` o de ejecutar nada**, escribe en `S2_RESULTS.md`, sección `## Ejercicio 7 – Macroblocks y motion vectors`, subsección `### Primer comando de la IA`, el comando de ffmpeg que propondrías de primeras para sacar un vídeo de BBB con macroblocks y vectores de movimiento, **tal cual se te ocurre, sin probarlo**. Haz commit de eso solo (`docs: record first ex7 ffmpeg command before testing`). Es parte de lo que se entrega: no lo corrijas después; los fallos se explican en otra subsección.

## Después: probar y arreglar

1. Prueba ese primer comando en local con `media/bbb_20s.mp4` y anota exactamente qué pasa (error, opción que no existe en este ffmpeg, se ven vectores pero no bloques…). Mira `ffmpeg -version` en local y en el contenedor de Alpine: pueden ser versiones distintas.
2. Busca la forma correcta con la ayuda de **este** ffmpeg (`ffmpeg -h filter=codecview`, `ffmpeg -h decoder=h264`, `-flags2 +export_mvs`, `-export_side_data`…). Ten en cuenta que BBB es **H.264 Constrained Baseline: no tiene fotogramas B**, así que solo habrá vectores hacia delante (P). Para los macroblocks, mira si `codecview` puede dibujar la partición de bloques o el QP por bloque; si no, una rejilla de 16x16 (`drawgrid`) es aceptable **solo si explicas que es la rejilla fija de macroblocks y no la partición real**.
3. **Verifica de verdad**: extrae varios fotogramas a PNG (uno de los primeros segundos y otros con movimiento, p. ej. hacia el final del recorte) y míralos con Read. Comprueba que hay flechas de movimiento donde algo se mueve y nada en el fondo quieto, y que se ven los bloques. Si usas un recorte con más movimiento (p. ej. `-ss 60 -t 10` de `media/bbb.mp4`), guárdalo en `media/`.
4. `S2_RESULTS.md`: subsecciones `### Qué estaba mal`, `### Comando final` (cada argumento explicado) y `### Resultado` (enlaces a 2-3 fotogramas `screenshots/s2/ex7_mv_*.png` y la ruta del vídeo generado en `media/`, que no se sube).

## El endpoint

- `POST /video/motion-vectors` en `app/routers/video.py`, service `services/video_motion.py`. Entrada: el vídeo; salida: MP4 (H.264) con macroblocks y vectores dibujados (sin audio está bien). Errores como en los demás.
- Que funcione también en Docker (si el ffmpeg de Alpine no soporta algo que sí soporta el local, dilo y busca algo que funcione en los dos).
- Tests (que el comando lleva las opciones correctas y, con un vídeo sintético con movimiento, que la salida es un vídeo válido).

Log: `agent_logs/ex7_motion_vectors.md`.
~~~~

*Sesión `614803c5-f9c1-4d30-b421-4bb57f839e4d` · modelo `claude-opus-5-5` · permisos `auto`*

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && tail -20 S2_RESULTS.md && grep -n "^## " S2_RESULTS.md PROMPTS.md | tail -8
```

<details><summary>resultado</summary>

```text
      "width": null,
      "height": null
    }
  ]
}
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
PROMPTS.md:2545:## Qué quiero
PROMPTS.md:2722:## Ejercicio 4 – Información de un vídeo
PROMPTS.md:2768:## Primero: el punto abierto de `ffprobe` (decidido)
PROMPTS.md:2778:## Después: el endpoint
PROMPTS.md:2971:## Ejercicio 5 – El contenedor de BBB (1 vídeo + 3 audios)
PROMPTS.md:3017:## Qué quiero
PROMPTS.md:3236:## Ejercicio 6 – Contador de pistas
PROMPTS.md:3282:## Qué quiero
```

</details>

⏺ Paso 0: escribo mi primer comando tal cual, sin probar nada.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> S2_RESULTS.md <<'EOF'

## Ejercicio 7 – Macroblocks y motion vectors

### Primer comando de la IA

Escrito antes de probar nada ni de mirar la ayuda de ffmpeg (se deja tal
cual; lo que estaba mal se explica en *Qué estaba mal*):

```bash
ffmpeg -flags2 +export_mvs -debug vis_mb_type -i media/bbb_20s.mp4 \
  -vf codecview=mv=pf+bf+bb -c:v libx264 -an media/bbb_mv.mp4
```
EOF
git add S2_RESULTS.md && git commit -q -m "docs: record first ex7 ffmpeg command before testing

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1
```

<details><summary>resultado</summary>

```text
8eb9644 docs: record first ex7 ffmpeg command before testing
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && ffmpeg -version | head -1; ffmpeg -hide_banner -flags2 +export_mvs -debug vis_mb_type -i media/bbb_20s.mp4 -vf codecview=mv=pf+bf+bb -c:v libx264 -an -y media/bbb_mv_first.mp4 2>&1 | tail -15
```

<details><summary>resultado</summary>

```text
ffmpeg version 9.1 Copyright (c) 2000-2026 the FFmpeg developers
Applying option an (disable audio) with argument 1.
Successfully parsed a group of options.
Opening an output file: media/bbb_mv_first.mp4.
[out#0/mp4 @ 0x763ec08780] No explicit maps, mapping streams automatically...
[vost#0:0/libx264 @ 0x763ecac600] Created video stream from input stream 0:0
[AVFilterGraph @ 0x763ec07f80] Setting 'mv' to value 'pf+bf+bb'
[h264 @ 0x763f05d880] [Eval @ 0x16b31b290] Undefined constant or missing '(' in 'vis_mb_type'
[h264 @ 0x763f05d880] Unable to parse "debug" option value "vis_mb_type"
[h264 @ 0x763f05d880] Error setting option debug to value vis_mb_type.
[vist#0:0/h264 @ 0x763ec0c600] [dec:h264 @ 0x763f014500] Error applying decoder options: Invalid argument
Error opening output file media/bbb_mv_first.mp4.
Error opening output files: Invalid argument
[AVIOContext @ 0x763f014140] Statistics: 437687 bytes read, 2 seeks

Exiting with exit code -22
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && ffmpeg -hide_banner -h filter=codecview; ffmpeg -hide_banner -h decoder=h264 | head -30; ffmpeg -hide_banner -h full 2>/dev/null | grep -iE "export_mvs|export_side_data|venc_params|vis_" 
```

<details><summary>resultado</summary>

```text
Filter codecview
  Visualize information about some codecs.
    Inputs:
       #0: default (video)
    Outputs:
       #0: default (video)
codecview AVOptions:
   mv                <flags>      ..FV....... set motion vectors to visualize (default 0)
     pf                           ..FV....... forward predicted MVs of P-frames
     bf                           ..FV....... forward predicted MVs of B-frames
     bb                           ..FV....... backward predicted MVs of B-frames
   qp                <boolean>    ..FV....... (default false)
   mv_type           <flags>      ..FV....... set motion vectors type (default 0)
     fp                           ..FV....... forward predicted MVs
     bp                           ..FV....... backward predicted MVs
   mvt               <flags>      ..FV....... set motion vectors type (default 0)
     fp                           ..FV....... forward predicted MVs
     bp                           ..FV....... backward predicted MVs
   frame_type        <flags>      ..FV....... set frame types to visualize motion vectors of (default 0)
     if                           ..FV....... I-frames
     pf                           ..FV....... P-frames
     bf                           ..FV....... B-frames
   ft                <flags>      ..FV....... set frame types to visualize motion vectors of (default 0)
     if                           ..FV....... I-frames
     pf                           ..FV....... P-frames
     bf                           ..FV....... B-frames
   block             <boolean>    ..FV....... set block partitioning structure to visualize (default false)

This filter has support for timeline through the 'enable' option.

… (18 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && ffmpeg -hide_banner -loglevel error -flags2 +export_mvs -i media/bbb_20s.mp4 -vf codecview=mv=pf+bf+bb -c:v libx264 -an -y media/bbb_mv_first_fixed.mp4; echo rc=$?
ffmpeg -hide_banner -loglevel error -flags2 +export_mvs -export_side_data +venc_params -i media/bbb_20s.mp4 -vf codecview=mv=pf+bf+bb:block=1 -c:v libx264 -an -y media/bbb_mv_block.mp4; echo rc=$?
ffmpeg -hide_banner -loglevel error -flags2 +export_mvs -i media/bbb_20s.mp4 -vf codecview=mv=pf:block=1 -frames:v 5 -y media/bbb_mv_block_noside.mp4; echo rc=$?
for f in first_fixed block; do ffmpeg -hide_banner -loglevel error -ss 15 -i media/bbb_mv_$f.mp4 -frames:v 1 -y media/ex7_$f.png; done; ls -la media/ex7_*
```

<details><summary>resultado</summary>

```text
rc=0
rc=0
rc=0
-rw-r--r--@ 1 juliocaballerocarrion  staff  120555 Dec 21 19:05 media/ex7_block.png
-rw-r--r--@ 1 juliocaballerocarrion  staff  118172 Dec 21 19:05 media/ex7_first_fixed.png
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex7_first_fixed.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex7_block.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && ffmpeg -hide_banner -loglevel error -i bbb_mv_block_noside.mp4 -frames:v 1 -update 1 -y ex7_noside.png
ffmpeg -hide_banner -loglevel error -ss 60 -t 10 -i bbb.mp4 -c copy -y bbb_60s_10s.mp4
ffmpeg -hide_banner -loglevel error -flags2 +export_mvs -export_side_data +venc_params -i bbb_60s_10s.mp4 -vf codecview=mv=pf+bf+bb:block=1 -c:v libx264 -an -y bbb_60_mv.mp4
for t in 1 4 8; do ffmpeg -hide_banner -loglevel error -ss $t -i bbb_60_mv.mp4 -frames:v 1 -vf scale=640:-1:flags=neighbor -y ex7_60_$t.png; done; ffprobe -v error -show_entries frame=pict_type -select_streams v -of csv=p=0 bbb_60s_10s.mp4 | sort | uniq -c
```

<details><summary>resultado</summary>

```text
  20 I
 220 P
```

</details>

⏺ Generé un recorte con más movimiento (el minuto 60) y ahora reviso sus fotogramas.

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex7_60_4.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex7_noside.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex7_60_8.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex7_60_1.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && ffmpeg -hide_banner -loglevel error -flags2 +export_mvs -i bbb_60s_10s.mp4 -vf "select=eq(n\,190),codecview=mv=pf,crop=160:90:120:20,scale=640:-1:flags=neighbor" -frames:v 1 -update 1 -y ex7_zoom_mv.png
ffmpeg -hide_banner -loglevel error -i bbb_60s_10s.mp4 -vf "select=eq(n\,190),crop=160:90:120:20,scale=640:-1:flags=neighbor" -frames:v 1 -update 1 -y ex7_zoom_orig.png
```

<details><summary>resultado</summary>

```text
(Bash completed with no output)
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex7_zoom_mv.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && ffmpeg -hide_banner -loglevel error -flags2 +export_mvs -i bbb_60s_10s.mp4 -vf "select=eq(n\,190),codecview=mv=pf:block=1" -frames:v 1 -update 1 -y ex7_noside2.png
ffmpeg -hide_banner -loglevel error -flags2 +export_mvs -export_side_data +venc_params -i bbb_60s_10s.mp4 -vf "select=eq(n\,190),codecview=block=1,crop=160:90:120:20,scale=640:-1:flags=neighbor" -frames:v 1 -update 1 -y ex7_zoom_block.png
# synthetic: static gray background + moving box
ffmpeg -hide_banner -loglevel error -f lavfi -i color=c=gray:s=320x180:r=24:d=3 -f lavfi -i testsrc=s=64x64:r=24:d=3 -filter_complex "[0][1]overlay=x='20+t*60':y=60" -c:v libx264 -profile:v baseline -pix_fmt yuv420p -y synth_move.mp4
ffmpeg -hide_banner -loglevel error -flags2 +export_mvs -export_side_data +venc_params -i synth_move.mp4 -vf "select=eq(n\,40),codecview=mv=pf+bf+bb:block=1,scale=640:-1:flags=neighbor" -frames:v 1 -update 1 -y ex7_synth.png
```

<details><summary>resultado</summary>

```text
(Bash completed with no output)
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex7_noside2.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex7_synth.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && ffmpeg -hide_banner -loglevel error -f lavfi -i color=c=gray:s=320x180:r=24:d=3 -f lavfi -i testsrc=s=64x64:r=24:d=3 -filter_complex "[0][1]overlay=x='10+t*80':y=60" -c:v libx264 -profile:v baseline -pix_fmt yuv420p -y synth_move.mp4
ffmpeg -hide_banner -loglevel error -flags2 +export_mvs -export_side_data +venc_params -i synth_move.mp4 -vf "select=eq(n\,40),codecview=mv=pf+bf+bb:block=1,crop=160:100:80:40,scale=640:-1:flags=neighbor" -frames:v 1 -update 1 -y ex7_synth_zoom.png
```

<details><summary>resultado</summary>

```text
(Bash completed with no output)
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex7_synth_zoom.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

⏺ Los vectores salen horizontales en los bloques de la caja y como puntos (vector cero) en el fondo quieto, que es lo esperado. Ahora miro qué versión de ffmpeg lleva el contenedor de Alpine.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat ffmpeg/Dockerfile; docker compose build ffmpeg -q 2>&1 | tail -2; docker compose run --rm --entrypoint sh ffmpeg -c 'ffmpeg -version | head -1; ffmpeg -hide_banner -h filter=codecview | grep -E "block|qp"; ffmpeg -hide_banner -h full | grep -E "venc_params|export_mvs"'
```

<details><summary>resultado</summary>

```text
# Dockerfile del contenedor de FFmpeg de practice1 – ejercicio 2.
#
# Un contenedor cuyo ÚNICO trabajo es ejecutar FFmpeg: el ENTRYPOINT es el
# propio binario "ffmpeg", así que el contenedor se usa como si fuera el
# comando (todo lo que pongas después del nombre de la imagen son argumentos
# de ffmpeg).
#
# Construir (desde la raíz del repo; el build context es la carpeta ffmpeg/):
#   docker build -t practice1-ffmpeg ffmpeg/
# Ejecutar:
#   docker run --rm practice1-ffmpeg                  -> ffmpeg -version (CMD)
#   docker run --rm practice1-ffmpeg -version         -> lo mismo, explícito
#   docker run --rm -v "$PWD":/data practice1-ffmpeg -i foto.jpeg salida.png
#
# Ejercicio 5: la imagen lleva también ffmpeg/worker.sh (el worker de la
# cola de trabajos). El ENTRYPOINT sigue siendo "ffmpeg", así que todo lo de
# arriba funciona igual; es el docker-compose.yml el que sobrescribe el
# entrypoint para lanzar el worker.
#
# Fuentes:
#   - Referencia del Dockerfile: https://docs.docker.com/reference/dockerfile/
#   - Buenas prácticas (apt-get, USER...):
#     https://docs.docker.com/build/building/best-practices/
#   - Imagen base oficial de Alpine: https://hub.docker.com/_/alpine
#   - Paquete ffmpeg de Alpine 3.24:
#     https://pkgs.alpinelinux.org/packages?name=ffmpeg&branch=v3.24
#   - apk add --no-cache:
#     https://wiki.alpinelinux.org/wiki/Alpine_Package_Keeper
#
# Ejercicio 9 (AI_REVIEW.md, P1, R13): antes la base era debian:bookworm-slim
… (90 líneas más)
```

</details>

⏺ El ffmpeg de Alpine es la 8.1.4 (en local tengo la 9.1), pero las dos versiones traen `block` y `venc_params`. Ahora reviso el código del ex1 y el ex2 para seguir el mismo estilo.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat app/routers/video.py services/video_resize.py; ls services tests
```

<details><summary>resultado</summary>

```text
"""Router de vídeo (S2 – MPEG-4 Lab): ``POST /video/resize`` (ex2),
``POST /video/chroma`` (ex3), ``POST /video/info`` (ex4),
``POST /video/bbb-container`` (ex5) y ``POST /video/tracks`` (ex6).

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

… (618 líneas más)
```

</details>

⏺ Ahora miro los tests del ex2/ex3 para copiar su estilo.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat tests/test_video_chroma.py tests/test_api_video_chroma.py; grep -n "def \|fixture" tests/conftest.py tests/helpers.py
```

<details><summary>resultado</summary>

```text
"""Tests de services.video_chroma (S2, ex3: croma de un vídeo).

Como ``test_video_resize.py``:

- **Con ``subprocess.run`` parcheado**: comprueban EXACTAMENTE qué comando
  de ffmpeg se monta en cada modo, sin necesitar ffmpeg.
- **Con ffmpeg de verdad** (skip si no está instalado): vídeos sintéticos
  con ``testsrc`` + ``sine`` (nunca Big Buck Bunny); el ``pix_fmt`` y el
  perfil de H.264 se leen con ``ffmpeg -i`` (sin ffprobe, ver CLAUDE.md).

Fuentes:
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - ``skipif`` + ``shutil.which``:
      https://docs.pytest.org/en/stable/how-to/skipping.html
    - ``pytest.mark.parametrize``:
      https://docs.pytest.org/en/stable/how-to/parametrize.html
"""

import shutil
import subprocess
from pathlib import Path
from unittest import mock

import pytest

from services.ffmpeg_runner import FFmpegError
from services.video_chroma import change_video_chroma
from tests.helpers import bytes_por_pixel, generar_video

… (312 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 40,150p tests/helpers.py; sed -n 100,140p tests/conftest.py
```

<details><summary>resultado</summary>

```text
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
    """
    with ffmpeg_work_dir() as carpeta:
        salida = carpeta / "sintetico.mp4"
        args = ["-y", "-f", "lavfi", "-i",
                f"testsrc=size={ancho}x{alto}:rate=10:duration={segundos}"]
        if audio:
            args += ["-f", "lavfi", "-i",
                     f"sine=frequency=440:duration={segundos}"]
        args += ["-c:v", "libx264", "-pix_fmt", "yuv420p"]
        if audio:
… (107 líneas más)
```

</details>

⏺ Ahora escribo el service.

**🔧 Write**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/services/video_motion.py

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

Por qué hay que recodificar: ``codecview`` es un filtro, y los filtros
trabajan con fotogramas decodificados; luego hay que volver a comprimir
(``libx264``). Los vectores que se ven son los del ORIGINAL, no los de la
nueva codificación.

Este módulo no comprueba nada de HTTP: lo hace ``app/routers/video.py``.

Fuentes:
    - Filtro ``codecview``: https://ffmpeg.org/ffmpeg-filters.html#codecview
    - ``-flags2 +export_mvs``:
… (62 líneas más)
```

<details><summary>resultado</summary>

```text
File created successfully at: /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/services/video_motion.py (file state is current in your context — no need to Read it back)
```

</details>

⏺ Compruebo lo que digo en el docstring: qué pasa si `-flags2` va después de `-i`.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && ffmpeg -hide_banner -i synth_move.mp4 -flags2 +export_mvs -vf "select=eq(n\,40),codecview=mv=pf,crop=160:100:80:40,scale=640:-1:flags=neighbor" -frames:v 1 -update 1 -y ex7_after_i.png 2>&1 | grep -iE "warn|error|not used|export" ; echo done
```

<details><summary>resultado</summary>

```text
done
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex7_after_i.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

⏺ Confirmado: si la opción va después de `-i`, no salen flechas y ffmpeg no avisa. Añado el endpoint al router.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python - <<'EOF'
from pathlib import Path
p = Path("app/routers/video.py")
s = p.read_text()
s = s.replace('''``POST /video/bbb-container`` (ex5) y ``POST /video/tracks`` (ex6).''',
'''``POST /video/bbb-container`` (ex5), ``POST /video/tracks`` (ex6) y
``POST /video/motion-vectors`` (ex7).''', 1)
s = s.replace('''"solo ffprobe" (``_analizar_con_ffprobe``) y sus errores.
''', '''"solo ffprobe" (``_analizar_con_ffprobe``) y sus errores.

``/video/motion-vectors`` (ex7) devuelve un MP4 (H.264, sin audio) con los
macroblocks y los vectores de movimiento del original dibujados encima
(``services/video_motion.py``). Usa el mismo flujo que ``/video/resize``
(``_procesar_video``).
''', 1)
s = s.replace('''from services.video_info import SinPistaDeVideoError, get_video_info
''', '''from services.video_info import SinPistaDeVideoError, get_video_info
from services.video_motion import draw_motion_vectors
''', 1)
s = s.replace('''# Límites de ancho y alto.''', '''RESPUESTA_MP4_MOVIMIENTO = {
    200: {
        "content": {"video/mp4": {}},
        "description": "El vídeo en MP4 (H.264, sin audio) con la rejilla "
                       "de macroblocks y los vectores de movimiento "
                       "dibujados.",
    },
}

# Límites de ancho y alto.''', 1)
s += '''

@router.post("/motion-vectors", response_class=Response,
             responses=RESPUESTA_MP4_MOVIMIENTO)
def motion_vectors_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo H.264 (o MPEG-2, "
                                                 "MPEG-4 Part 2...), "
                                                 "p. ej. un recorte de "
                                                 "Big Buck Bunny.")],
) -> Response:
    """Dibuja sobre el vídeo sus macroblocks y sus vectores de movimiento
    y lo devuelve en MP4 (H.264, sin audio).

    Los vectores son los que guardó el encoder del vídeo original (el
    decoder los exporta y el filtro ``codecview`` los pinta); un bloque
    quieto sale como un punto. La rejilla es la de los macroblocks de
    16x16 que exporta el decoder de H.264 (no su partición interna).
    Con códecs que no exportan vectores (HEVC, VP9, AV1) sale solo el
    vídeo, sin flechas. Ver ``services/video_motion.py``.

    Args:
        file: Vídeo subido (como mucho 100 MB, pero tiene que procesarse
            en menos de 30 s: con 320x180 unos 20 s de vídeo).

    Returns:
        Response: El MP4 (``video/mp4``), del mismo tamaño que la entrada.

    Raises:
        HTTPException: 400 si el archivo está vacío o no es un vídeo; 500
            si ffmpeg falla, no está instalado o el worker no responde.
    """
    return _procesar_video(file, draw_motion_vectors,
                           "dibujar los vectores de movimiento")
'''
p.write_text(s)
EOF
git diff --stat
```

<details><summary>resultado</summary>

```text
 app/routers/video.py | 51 ++++++++++++++++++++++++++++++++++++++++++++++++++-
 1 file changed, 50 insertions(+), 1 deletion(-)
```

</details>

⏺ Ahora los tests: añado a `helpers.py` un generador de vídeo con movimiento.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 1,39p tests/helpers.py; sed -n 148,400p tests/helpers.py
```

<details><summary>resultado</summary>

```text
"""Funciones de ayuda para los tests de los endpoints (ejercicio 7).

Van aquí y no en conftest.py porque conftest.py es para fixtures: pytest lo
carga él solo, y importarlo a mano desde un test ("from tests.conftest
import ...") lo cargaría dos veces.
Fuente (sección "conftest.py: sharing fixtures across multiple files"):
https://docs.pytest.org/en/stable/reference/fixtures.html
"""

from io import BytesIO

from PIL import Image

from services.ffmpeg_runner import FFmpegError, ffmpeg_work_dir, run_ffmpeg


def imagen_a_bytes(img: Image.Image, formato: str = "PNG") -> bytes:
    """Guarda una imagen de Pillow en memoria y devuelve sus bytes, para
    subirla en un test como si fuera un archivo.

    Args:
        img: La imagen.
        formato: Formato de Pillow ("PNG" por defecto, sin pérdidas).

    Returns:
        Los bytes del archivo.
    """
    buffer = BytesIO()
    img.save(buffer, format=formato)
    return buffer.getvalue()
… (43 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> tests/helpers.py <<'EOF'


# --- S2, ex7: vídeo con movimiento -----------------------------------------

def generar_video_con_movimiento(segundos: int = 1) -> bytes:
    """Genera un MP4 sintético (H.264 Constrained Baseline, como Big Buck
    Bunny, 160x96, 24 fps) con un fondo gris QUIETO y un cuadrado de
    ``testsrc`` de 32x32 que se mueve hacia la derecha a 48 px/s (2 px por
    fotograma). Así hay vectores de movimiento en el cuadrado y vectores
    cero en el fondo.

    Args:
        segundos: Duración.

    Returns:
        Los bytes del MP4.
    """
    with ffmpeg_work_dir() as carpeta:
        salida = carpeta / "movimiento.mp4"
        args = ["-y",
                "-f", "lavfi", "-i",
                f"color=c=gray:size=160x96:rate=24:duration={segundos}",
                "-f", "lavfi", "-i",
                f"testsrc=size=32x32:rate=24:duration={segundos}",
                # overlay: el cuadrado en x = 8 + 48*t, y = 32.
                "-filter_complex", "[0][1]overlay=x='8+48*t':y=32",
                "-c:v", "libx264", "-profile:v", "baseline",
                "-pix_fmt", "yuv420p", str(salida)]
        run_ffmpeg(args, context="al generar el vídeo de test con "
                                 "movimiento")
        return salida.read_bytes()


def fotograma_gris(mp4: bytes, numero: int) -> np.ndarray:
    """El fotograma ``numero`` (0 = el primero) en escala de grises, como
    matriz de numpy, sacado con ffmpeg en crudo (``-pix_fmt gray``).

    Args:
        mp4: Bytes del vídeo.
        numero: Índice del fotograma.

    Returns:
        Matriz ``alto x ancho`` de ``uint8``.
    """
    ancho, alto = tamano_del_video(mp4)
    with ffmpeg_work_dir() as carpeta:
        entrada = carpeta / "video"
        crudo = carpeta / "fotograma.gray"
        entrada.write_bytes(mp4)
        run_ffmpeg(["-y", "-i", str(entrada),
                    "-vf", f"select=eq(n\\,{numero})", "-frames:v", "1",
                    "-pix_fmt", "gray", "-f", "rawvideo", str(crudo)],
                   context="al sacar un fotograma en gris")
        datos = np.frombuffer(crudo.read_bytes(), dtype=np.uint8)
    return datos.reshape(alto, ancho)
EOF
sed -i '' 's/^from PIL import Image$/import numpy as np\nfrom PIL import Image/' tests/helpers.py; sed -n 10,16p tests/helpers.py
```

<details><summary>resultado</summary>

```text
from io import BytesIO

import numpy as np
from PIL import Image

from services.ffmpeg_runner import FFmpegError, ffmpeg_work_dir, run_ffmpeg
```

</details>

⏺ Antes de escribir un test más fino, miro qué píxeles cambia codecview en el vídeo sintético.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && python - <<'EOF'
import numpy as np
from tests.helpers import generar_video_con_movimiento, fotograma_gris
from services.ffmpeg_runner import ffmpeg_work_dir
from services.video_motion import draw_motion_vectors
v = generar_video_con_movimiento()
with ffmpeg_work_dir() as c:
    (c/"e").write_bytes(v); draw_motion_vectors(c/"e", c/"s.mp4"); out=(c/"s.mp4").read_bytes()
for n in (0, 12):
    a = fotograma_gris(v, n).astype(int); b = fotograma_gris(out, n).astype(int)
    d = np.abs(a-b) > 40
    print(n, d.sum(), "cols with many diffs:", [x for x in range(160) if d[:,x].sum()>40], "rows:", [y for y in range(96) if d[y].sum()>80])
    # non-grid diffs per 16x16 block
    m = d.copy(); m[:, [x for x in range(160) if x%16 in (0,15)]] = False; m[[y for y in range(96) if y%16 in (0,15)], :] = False
    print(m.reshape(6,16,10,16).sum(axis=(1,3)))
EOF
```

<details><summary>resultado</summary>

```text
0 118 cols with many diffs: [] rows: []
[[0 0 0 0 0 0 0 0 0 0]
 [0 0 0 0 0 0 0 0 0 0]
 [0 0 0 0 0 0 0 0 0 0]
 [0 0 0 0 0 0 0 0 0 0]
 [0 0 0 0 0 0 0 0 0 0]
 [0 0 0 0 0 0 0 0 0 0]]
12 226 cols with many diffs: [] rows: []
[[1 1 1 1 1 1 1 1 1 1]
 [1 1 1 1 1 1 1 1 1 1]
 [1 0 2 2 1 1 1 1 1 1]
 [1 0 3 2 1 1 1 1 1 1]
 [1 1 3 3 1 1 1 1 1 1]
 [1 1 3 3 1 1 1 1 1 1]]
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && python - <<'EOF'
import numpy as np
from tests.helpers import generar_video_con_movimiento, fotograma_gris
from services.ffmpeg_runner import ffmpeg_work_dir
from services.video_motion import draw_motion_vectors
v = generar_video_con_movimiento()
with ffmpeg_work_dir() as c:
    (c/"e").write_bytes(v); draw_motion_vectors(c/"e", c/"s.mp4"); out=(c/"s.mp4").read_bytes()
a = fotograma_gris(v, 0).astype(int); b = fotograma_gris(out, 0).astype(int)
d = b-a
print("col means of diff (bg rows 70-90):", np.round(d[70:90].mean(axis=0)[:40],1))
print("row means:", np.round(d[:, 100:150].mean(axis=1)[:40],1))
EOF
```

<details><summary>resultado</summary>

```text
col means of diff (bg rows 70-90): [-30.6   1.   -0.4  -5.6  -1.   -1.1  -1.1  -1.1  -1.1  -1.1  -1.1  -1.
  -5.6   1.4   0.1 -29.4 -28.6  -2.8  -1.2  -4.1  -2.4  -2.4  -2.4  -2.3
  -2.3  -2.3  -2.3  -2.8  -3.4  -1.2  -2.8 -28.7 -28.6  -2.8  -1.2  -3.2
  -2.4  -2.4  -2.4  -1.8]
row means: [-30.8  -4.6  -2.6  -2.8  -3.2  -3.8  -3.9  -3.8  -3.8  -3.8  -3.8  -3.8
  -3.8  -3.8  -3.8  -3.8 -30.2  -4.9  -4.3  -3.8  -4.3  -4.3  -4.3  -4.2
  -4.2  -4.2  -4.2  -4.2  -4.2  -4.2  -4.2  -4.2 -29.4  -4.2  -3.5  -3.2
  -3.5  -3.6  -3.6  -3.5]
```

</details>

⏺ Ya sé dónde pinta: la rejilla oscurece unos 30 niveles los bordes de cada bloque de 16. Escribo los tests.

**🔧 Write**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_video_motion.py

"""Tests de services.video_motion (S2, ex7: macroblocks y vectores de
movimiento).

Como ``test_video_resize.py``:

- **Con ``subprocess.run`` parcheado**: comprueban EXACTAMENTE qué comando
  de ffmpeg se monta (y que las opciones del decoder van ANTES de ``-i``).
- **Con ffmpeg de verdad** (skip si no está instalado): un vídeo sintético
  con un fondo gris quieto y un cuadrado que se mueve
  (``generar_video_con_movimiento``), nunca Big Buck Bunny. Se compara
  cada fotograma de la salida con el de la entrada para ver QUÉ se ha
  dibujado y DÓNDE.

Fuentes:
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - ``skipif`` + ``shutil.which``:
      https://docs.pytest.org/en/stable/how-to/skipping.html
    - Filtro ``codecview``: https://ffmpeg.org/ffmpeg-filters.html#codecview
"""

import shutil
import subprocess
from pathlib import Path
from unittest import mock

import numpy as np
import pytest

from services.ffmpeg_runner import FFmpegError
from services.video_motion import draw_motion_vectors
from tests.helpers import (fotograma_gris, generar_video_con_movimiento,
                           tamano_del_video, tiene_audio)

SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"

hay_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None,
                                reason="ffmpeg no está instalado")


… (141 líneas más)
```

<details><summary>resultado</summary>

```text
File created successfully at: /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_video_motion.py (file state is current in your context — no need to Read it back)
```

</details>

⏺ Quito el `__import__("tempfile")`, que queda feo, y paso la fixture a scope de función para que se aplique antes la fixture autouse de modo local.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python - <<'EOF'
from pathlib import Path
p = Path("tests/test_video_motion.py"); s = p.read_text()
s = s.replace('''@pytest.fixture(scope="module")
def entrada_y_salida() -> tuple[bytes, bytes]:
    """(vídeo sintético con movimiento, el mismo con codecview)."""
    if shutil.which("ffmpeg") is None:
        pytest.skip("ffmpeg no está instalado")
    original = generar_video_con_movimiento()
    with __import__("tempfile").TemporaryDirectory() as carpeta:
        entrada = Path(carpeta) / "entrada"
        salida = Path(carpeta) / "salida.mp4"
        entrada.write_bytes(original)''', '''@pytest.fixture
def entrada_y_salida(tmp_path) -> tuple[bytes, bytes]:
    """(vídeo sintético con movimiento, el mismo con codecview)."""
    if shutil.which("ffmpeg") is None:
        pytest.skip("ffmpeg no está instalado")
    original = generar_video_con_movimiento()
    entrada = tmp_path / "entrada"
    salida = tmp_path / "salida.mp4"
    entrada.write_bytes(original)
    draw_motion_vectors(entrada, salida)
    return original, salida.read_bytes()


def _sin_usar():  # placeholder
    with open(__file__) as carpeta:
        entrada = salida = Path(carpeta.name)''')
p.write_text(s)
EOF
grep -n "_sin_usar" -A8 tests/test_video_motion.py
```

<details><summary>resultado</summary>

```text
122:def _sin_usar():  # placeholder
123-    with open(__file__) as carpeta:
124-        entrada = salida = Path(carpeta.name)
125-        draw_motion_vectors(entrada, salida)
126-        return original, salida.read_bytes()
127-
128-
129-def _no_rejilla(diferencia: np.ndarray) -> np.ndarray:
130-    """Quita de la máscara los bordes de los bloques de 16x16 (donde
```

</details>

⏺ That replacement left junk behind. I'll delete the leftover lines (122-127).

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -i '' '122,127d' tests/test_video_motion.py && sed -n 105,128p tests/test_video_motion.py && source .venv/bin/activate && python -m pytest tests/test_video_motion.py --no-cov -q 2>&1 | tail -5
```

<details><summary>resultado</summary>

```text
# --- Con ffmpeg de verdad ----------------------------------------------------

@pytest.fixture
def entrada_y_salida(tmp_path) -> tuple[bytes, bytes]:
    """(vídeo sintético con movimiento, el mismo con codecview)."""
    if shutil.which("ffmpeg") is None:
        pytest.skip("ffmpeg no está instalado")
    original = generar_video_con_movimiento()
    entrada = tmp_path / "entrada"
    salida = tmp_path / "salida.mp4"
    entrada.write_bytes(original)
    draw_motion_vectors(entrada, salida)
    return original, salida.read_bytes()



def _no_rejilla(diferencia: np.ndarray) -> np.ndarray:
    """Quita de la máscara los bordes de los bloques de 16x16 (donde
    ``codecview`` dibuja la rejilla) y deja solo el interior."""
    m = diferencia.copy()
    m[:, [x for x in range(m.shape[1]) if x % 16 in (0, 15)]] = False
    m[[y for y in range(m.shape[0]) if y % 16 in (0, 15)], :] = False
.........                                                                [100%]
9 passed in 0.59s
[This command modified 1 file you've previously read: tests/test_video_motion.py. Call Read before editing.]
```

</details>

⏺ Los 9 tests del service pasan. Quito una línea en blanco de más y escribo los tests del endpoint.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -i '' '119d' tests/test_video_motion.py && cat > tests/test_api_video_motion.py <<'EOF'
"""Tests de POST /video/motion-vectors (S2, ex7).

Como ``test_api_video_chroma.py``:

- **Con ffmpeg de verdad** (fixture ``ffmpeg_de_verdad``): en local, el
  ffmpeg instalado; dentro de ``docker compose run api pytest``, el worker
  por el volumen. Vídeo sintético con movimiento
  (``generar_video_con_movimiento``), nunca Big Buck Bunny.
- **Con el service parcheado** (``monkeypatch``): para los errores 500.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - Subir archivos con TestClient (``files=``):
      https://www.python-httpx.org/quickstart/#sending-multipart-file-uploads
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
"""

import numpy as np
import pytest

from services.ffmpeg_runner import FFmpegError, FFmpegTimeoutError
from tests.helpers import (fotograma_gris, generar_video,
                           generar_video_con_movimiento, tamano_del_video,
                           tiene_audio)

URL = "/video/motion-vectors"


def _subir(client, contenido: bytes, nombre: str = "video.mp4"):
    """POST /video/motion-vectors con un archivo."""
    return client.post(URL, files={"file": (nombre, contenido, "video/mp4")})


# --- Con ffmpeg de verdad ----------------------------------------------------

def test_devuelve_mp4_con_los_vectores_dibujados(client, ffmpeg_de_verdad):
    """Vídeo con movimiento -> 200, MP4 del mismo tamaño, sin audio, y
    en un fotograma P se ha dibujado algo encima (rejilla y flechas)."""
    original = generar_video_con_movimiento()
    r = _subir(client, original)
    assert r.status_code == 200
    assert r.headers["content-type"] == "video/mp4"
    assert r.content[4:8] == b"ftyp"
    assert tamano_del_video(r.content) == (160, 96)
    assert not tiene_audio(r.content)
    dif = np.abs(fotograma_gris(r.content, 12).astype(int)
                 - fotograma_gris(original, 12).astype(int))
    assert (dif > 20).sum() > 500


def test_entrada_con_audio_sale_sin_audio(client, ffmpeg_de_verdad):
    """La salida es solo la visualización: el audio no se copia."""
    r = _subir(client, generar_video(64, 48, audio=True))
    assert r.status_code == 200
    assert tamano_del_video(r.content) == (64, 48)
    assert not tiene_audio(r.content)


@pytest.mark.parametrize("contenido", [b"esto no es un video",
                                       b"\x00" * 1000],
                         ids=["texto", "ceros"])
def test_archivo_que_no_es_video_da_400(client, ffmpeg_de_verdad,
                                        contenido):
    """Texto o basura -> 400 (culpa del cliente), no 500."""
    r = _subir(client, contenido, nombre="x.txt")
    assert r.status_code == 400
    assert "no es un vídeo" in r.json()["detail"]


# --- Sin ffmpeg (validación y errores) ---------------------------------------

def test_archivo_vacio_da_400(client):
    """Vacío -> 400 antes de llamar a ffmpeg."""
    r = _subir(client, b"")
    assert r.status_code == 400
    assert "vacío" in r.json()["detail"]


def test_falta_el_archivo_da_422(client):
    """Sin ``file`` -> 422."""
    assert client.post(URL).status_code == 422


@pytest.mark.parametrize("error, texto", [
    (FFmpegError("falló"), "ffmpeg falló al dibujar los vectores"),
    (FFmpegTimeoutError("timeout"), "no responde"),
    (FileNotFoundError("ffmpeg"), "no está instalado"),
])
def test_errores_al_dibujar_dan_500(client, monkeypatch, error, texto):
    """Si falla ffmpeg, el worker no responde o no hay ffmpeg -> 500."""
    def dibujar_que_falla(*args, **kwargs):
        raise error

    monkeypatch.setattr("app.routers.video.check_video", lambda e: None)
    monkeypatch.setattr("app.routers.video.draw_motion_vectors",
                        dibujar_que_falla)
    r = _subir(client, b"video")
    assert r.status_code == 500
    assert texto in r.json()["detail"]
EOF
source .venv/bin/activate && python -m pytest -q 2>&1 | tail -6; flake8 app services tests && echo flake8-ok
```

<details><summary>resultado</summary>

```text
Exit code 1
=========================== short test summary info ============================
FAILED tests/test_video_motion.py::test_real_salida_es_mp4_h264_del_mismo_tamano_sin_audio
FAILED tests/test_video_motion.py::test_real_dibuja_la_rejilla_de_macroblocks
FAILED tests/test_video_motion.py::test_real_fotograma_i_no_tiene_vectores - ...
FAILED tests/test_video_motion.py::test_real_flechas_donde_se_mueve_y_puntos_en_el_fondo
4 failed, 517 passed, 1 skipped in 10.42s
tests/test_video_motion.py:122:1: E303 too many blank lines (3)
```

</details>

⏺ Fallan los tests reales: el `sed '119d'` ha borrado la línea equivocada. Lo miro.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 106,124p tests/test_video_motion.py
```

<details><summary>resultado</summary>

```text
# --- Con ffmpeg de verdad ----------------------------------------------------

@pytest.fixture
def entrada_y_salida(tmp_path) -> tuple[bytes, bytes]:
    """(vídeo sintético con movimiento, el mismo con codecview)."""
    if shutil.which("ffmpeg") is None:
        pytest.skip("ffmpeg no está instalado")
    original = generar_video_con_movimiento()
    entrada = tmp_path / "entrada"
    salida = tmp_path / "salida.mp4"
    entrada.write_bytes(original)
    draw_motion_vectors(entrada, salida)



def _no_rejilla(diferencia: np.ndarray) -> np.ndarray:
    """Quita de la máscara los bordes de los bloques de 16x16 (donde
    ``codecview`` dibuja la rejilla) y deja solo el interior."""
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -i '' '118s/^$/    return original, salida.read_bytes()/' tests/test_video_motion.py && sed -n 116,121p tests/test_video_motion.py && source .venv/bin/activate && python -m pytest -q 2>&1 | tail -4; flake8 app services tests && echo flake8-ok
```

<details><summary>resultado</summary>

```text
Exit code 1
    salida = tmp_path / "salida.mp4"
    entrada.write_bytes(original)
    draw_motion_vectors(entrada, salida)



FAILED tests/test_video_motion.py::test_real_dibuja_la_rejilla_de_macroblocks
FAILED tests/test_video_motion.py::test_real_fotograma_i_no_tiene_vectores - ...
FAILED tests/test_video_motion.py::test_real_flechas_donde_se_mueve_y_puntos_en_el_fondo
4 failed, 517 passed, 1 skipped in 10.28s
tests/test_video_motion.py:122:1: E303 too many blank lines (3)
```

</details>

⏺ Prefiero corregirlo con Edit en vez de sed por número de línea.

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_video_motion.py
```

<details><summary>resultado</summary>

```text
114	    original = generar_video_con_movimiento()
115	    entrada = tmp_path / "entrada"
116	    salida = tmp_path / "salida.mp4"
117	    entrada.write_bytes(original)
118	    draw_motion_vectors(entrada, salida)
119	
120	
121
```

</details>

**🔧 Edit**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_video_motion.py
--- antes
    draw_motion_vectors(entrada, salida)



def _no
+++ después
    draw_motion_vectors(entrada, salida)
    return original, salida.read_bytes()


def _no
```

<details><summary>resultado</summary>

```text
The file /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/tests/test_video_motion.py has been updated successfully.
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && python -m pytest -q 2>&1 | tail -4; flake8 app services tests && echo flake8-ok
```

<details><summary>resultado</summary>

```text
-----------------------------------------------------------
TOTAL                           997      5    99%
Required test coverage of 70% reached. Total coverage: 99.50%
521 passed, 1 skipped in 10.67s
flake8-ok
```

</details>

⏺ Todo pasa (521 tests, cobertura 99,5 %) y flake8 está limpio. Hago commit del service y del endpoint por separado.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && git add services/video_motion.py tests/test_video_motion.py tests/helpers.py && git commit -q -m "feat(services): draw macroblocks and motion vectors with codecview

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git add app/routers/video.py tests/test_api_video_motion.py && git commit -q -m "feat(api): add POST /video/motion-vectors

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -3
```

<details><summary>resultado</summary>

```text
421f92c feat(api): add POST /video/motion-vectors
437ffed feat(services): draw macroblocks and motion vectors with codecview
8eb9644 docs: record first ex7 ffmpeg command before testing
```

</details>

⏺ Ahora la verificación en local con uvicorn y curl.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && (uvicorn app.main:app --port 8000 > /tmp/uv_ex7.log 2>&1 &) ; sleep 3
curl -s -o media/bbb_20s_mv_local.mp4 -w "HTTP %{http_code} %{content_type} %{size_download} B %{time_total}s\n" -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/motion-vectors
curl -s -o media/bbb_60s_mv_local.mp4 -w "HTTP %{http_code} %{content_type} %{size_download} B %{time_total}s\n" -F "file=@media/bbb_60s_10s.mp4" http://localhost:8000/video/motion-vectors
echo hola > media/no_video.txt; curl -s -w " HTTP %{http_code}\n" -F "file=@media/no_video.txt" http://localhost:8000/video/motion-vectors
: > media/vacio.mp4; curl -s -w " HTTP %{http_code}\n" -F "file=@media/vacio.mp4" http://localhost:8000/video/motion-vectors
curl -s -w " HTTP %{http_code}\n" -X POST http://localhost:8000/video/motion-vectors | cut -c1-120
ffprobe -v error -show_entries stream=codec_type,codec_name,profile,width,height,nb_frames -of compact media/bbb_20s_mv_local.mp4
pkill -f "uvicorn app.main:app --port 8000"; sleep 1; lsof -i :8000 | head -2; echo stopped
```

<details><summary>resultado</summary>

```text
HTTP 200 video/mp4 820649 B 0.278984s
HTTP 200 video/mp4 420956 B 0.136738s
{"detail":"El archivo no es un vídeo válido o está corrupto."} HTTP 400
{"detail":"El archivo está vacío."} HTTP 400
{"detail":[{"type":"missing","loc":["body","file"],"msg":"Field required","input":null}]} HTTP 422
stream|codec_name=h264|profile=High|codec_type=video|width=320|height=180|nb_frames=480
stopped
```

</details>

⏺ En local: 200 con los dos recortes, 400 con texto y con archivo vacío, y 422 sin archivo. Saco fotogramas del vídeo que devuelve la API para mirarlos.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && for t in 2 10 18; do ffmpeg -hide_banner -loglevel error -ss $t -i bbb_20s_mv_local.mp4 -frames:v 1 -vf scale=640:-1:flags=neighbor -y api_20s_$t.png; done; ffmpeg -hide_banner -loglevel error -i bbb_20s.mp4 -vf "select='gt(scene,0.3)',showinfo" -f null - 2>&1 | grep -o "pts_time:[0-9.]*" | head
```

<details><summary>resultado</summary>

```text
(Bash completed with no output)
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/api_20s_18.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/api_20s_2.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

⏺ A los 18 s se ven los puntos de vector cero en el cielo; a los 2 s no se ve ninguno. Compruebo qué tipo de fotograma es cada uno y amplío la zona del pájaro.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && ffprobe -v error -select_streams v -show_entries frame=pts_time,pict_type -of csv=p=0 bbb_20s.mp4 | awk -F, '$1>=1.9 && $1<=2.1 || $1>=17.95&&$1<=18.05'; ffprobe -v error -select_streams v -show_entries frame=pict_type -of csv=p=0 bbb_20s.mp4 | sort | uniq -c
ffmpeg -hide_banner -loglevel error -flags2 +export_mvs -export_side_data +venc_params -ss 18 -i bbb_20s.mp4 -vf "codecview=mv=pf+bf+bb:block=1,crop=128:96:64:0,scale=640:-1:flags=neighbor" -frames:v 1 -update 1 -y ex7_bird_zoom.png
```

<details><summary>resultado</summary>

```text
1.916667,P
1.958333,P
2.000000,I
2.041667,P
2.083333,P
17.958333,P
18.000000,I
18.041667,P
  40 I
 440 P
```

</details>

⏺ Los dos instantes que elegí (2 s y 18 s) son fotogramas I, donde no hay vectores. El GOP es de 12 fotogramas (40 I en 480), así que escojo fotogramas P concretos por número.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && ffmpeg -hide_banner -loglevel error -i bbb_20s_mv_local.mp4 -vf "select=eq(n\,438),crop=160:120:40:0,scale=640:-1:flags=neighbor" -frames:v 1 -update 1 -y ex7_bird_p.png; ffmpeg -hide_banner -loglevel error -i bbb_20s_mv_local.mp4 -vf "select=eq(n\,432),crop=160:120:40:0,scale=640:-1:flags=neighbor" -frames:v 1 -update 1 -y ex7_bird_i.png
```

<details><summary>resultado</summary>

```text
(Bash completed with no output)
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex7_bird_p.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex7_bird_i.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

⏺ En el fotograma 432, que según ffprobe es un I, también salen puntos. No debería pasar, así que lo compruebo directamente con `showinfo` y codecview solo con vectores.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && ffmpeg -hide_banner -flags2 +export_mvs -i bbb_20s.mp4 -vf "select='between(n,430,434)',showinfo" -f null - 2>&1 | grep -oE "n: *[0-9]+ .*pts_time:[0-9.]+|type:[IPB]|side data.*|motion vectors" | head -30
```

<details><summary>resultado</summary>

```text
n:   0 pts: 220160 pts_time:17.916667
type:P
side data - Motion vectors: (9560 bytes)
n:   1 pts: 220672 pts_time:17.958333
type:P
side data - Motion vectors: (9440 bytes)
n:   2 pts: 221184 pts_time:18
type:I
n:   3 pts: 221696 pts_time:18.041667
type:P
side data - Motion vectors: (8240 bytes)
n:   4 pts: 222208 pts_time:18.083333
type:P
side data - Motion vectors: (8880 bytes)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && ffmpeg -hide_banner -loglevel error -flags2 +export_mvs -export_side_data +venc_params -i bbb_20s.mp4 -vf "codecview=mv=pf+bf+bb:block=1,select=eq(n\,432),crop=160:120:40:0,scale=640:-1:flags=neighbor" -frames:v 1 -update 1 -y ex7_bird_i_raw.png; ffprobe -v error -select_streams v -show_entries frame=pict_type -of csv=p=0 bbb_20s_mv_local.mp4 | sed -n 433p
```

<details><summary>resultado</summary>

```text
B
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex7_bird_i_raw.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && for crf in 23 18 12; do ffmpeg -hide_banner -loglevel error -flags2 +export_mvs -export_side_data +venc_params -i bbb_20s.mp4 -vf codecview=mv=pf+bf+bb:block=1 -c:v libx264 -crf $crf -pix_fmt yuv420p -an -y crf$crf.mp4; ffmpeg -hide_banner -loglevel error -i crf$crf.mp4 -vf "select=eq(n\,432),crop=160:120:40:0,scale=640:-1:flags=neighbor" -frames:v 1 -update 1 -y crf${crf}_432.png; echo "crf $crf: $(stat -f %z crf$crf.mp4) B"; done
```

<details><summary>resultado</summary>

```text
crf 23: 820649 B
crf 18: 1445550 B
crf 12: 2599599 B
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/crf18_432.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

⏺ Con CRF 18 casi desaparecen (quedan muy tenues) y el archivo pasa de 0,8 a 1,4 MB. Para una visualización con líneas de 1 píxel compensa: cambio el service a `-crf 18`.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python - <<'EOF'
from pathlib import Path
p = Path("services/video_motion.py"); s = p.read_text()
s = s.replace('''            -c:v libx264 -pix_fmt yuv420p -an <output_path>''', '''            -c:v libx264 -crf 18 -pix_fmt yuv420p -an <output_path>''')
s = s.replace('''        # H.264 4:2:0 de 8 bits, el que reproduce cualquier navegador.
        "-c:v", "libx264",
''', '''        # H.264 4:2:0 de 8 bits, el que reproduce cualquier navegador.
        # CRF 18 (más calidad que el 23 por defecto): las flechas y los
        # puntos son de 1 px. Con 23, libx264 codifica el fotograma I del
        # original como P/B copiando bloques del anterior sin residuo, y
        # se ven "puntos fantasma" donde no hay vectores (ver
        # S2_RESULTS.md, ex7). Coste: ~1,8x más bytes.
        "-c:v", "libx264",
        "-crf", "18",
''')
s = s.replace('''(``libx264``). Los vectores que se ven son los del ORIGINAL, no los de la
nueva codificación.''', '''(``libx264``). Los vectores que se ven son los del ORIGINAL, no los de la
nueva codificación. Esa recodificación es con pérdidas y puede emborronar
las líneas de 1 px: por eso se usa ``-crf 18`` y no el 23 por defecto.''')
p.write_text(s)
p = Path("tests/test_video_motion.py"); s = p.read_text()
s = s.replace('''        "-c:v", "libx264", "-pix_fmt", "yuv420p",''', '''        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",''')
p.write_text(s)
EOF
source .venv/bin/activate && python -m pytest tests/test_video_motion.py tests/test_api_video_motion.py --no-cov -q | tail -2; flake8 app services tests && echo ok; git diff --stat
```

<details><summary>resultado</summary>

```text
..................                                                       [100%]
18 passed in 0.98s
ok
 services/video_motion.py   | 11 +++++++++--
 tests/test_video_motion.py |  2 +-
 2 files changed, 10 insertions(+), 3 deletions(-)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && git add services/video_motion.py tests/test_video_motion.py && git commit -q -m "fix: encode motion vector video at CRF 18 to avoid ghost dots

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1
docker compose up --build -d 2>&1 | tail -3; sleep 4; docker compose ps --format "{{.Service}} {{.Status}}"
```

<details><summary>resultado</summary>

```text
5c1f346 fix: encode motion vector video at CRF 18 to avoid ghost dots
 Container practice1-ffmpeg-1 Started 
 Container practice1-api-1 Starting 
 Container practice1-api-1 Started 
api Up 4 seconds (health: starting)
ffmpeg Up 4 seconds
```

</details>

⏺ Commit hecho. Ahora la verificación en Docker con los mismos `curl`.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sleep 3; curl -s -o media/bbb_20s_mv_docker.mp4 -w "HTTP %{http_code} %{content_type} %{size_download} B %{time_total}s\n" -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/motion-vectors
curl -s -o media/bbb_60s_mv_docker.mp4 -w "HTTP %{http_code} %{content_type} %{size_download} B %{time_total}s\n" -F "file=@media/bbb_60s_10s.mp4" http://localhost:8000/video/motion-vectors
curl -s -w " HTTP %{http_code}\n" -F "file=@media/no_video.txt" http://localhost:8000/video/motion-vectors
curl -s -w " HTTP %{http_code}\n" -F "file=@media/vacio.mp4" http://localhost:8000/video/motion-vectors
docker compose logs ffmpeg | tail -8
```

<details><summary>resultado</summary>

```text
HTTP 200 video/mp4 1445542 B 2.671936s
HTTP 200 video/mp4 667436 B 1.905036s
{"detail":"El archivo no es un vídeo válido o está corrupto."} HTTP 400
{"detail":"El archivo está vacío."} HTTP 400
ffmpeg-1  | 2026-12-21T18:11:48Z [worker] 7366e47c8c4b472995c1dd9f31a3869f empieza ffmpeg (19 argumentos)
ffmpeg-1  | 2026-12-21T18:11:50Z [worker] 7366e47c8c4b472995c1dd9f31a3869f termina código=0
ffmpeg-1  | 2026-12-21T18:11:51Z [worker] 654e0198cd6046d0a2907370606ecbdc empieza ffmpeg (11 argumentos)
ffmpeg-1  | 2026-12-21T18:11:51Z [worker] 654e0198cd6046d0a2907370606ecbdc termina código=0
ffmpeg-1  | 2026-12-21T18:11:51Z [worker] 2a44c78447754a498f915642ded8b98b empieza ffmpeg (19 argumentos)
ffmpeg-1  | 2026-12-21T18:11:52Z [worker] 2a44c78447754a498f915642ded8b98b termina código=0
ffmpeg-1  | 2026-12-21T18:11:53Z [worker] 52643a5078fd4f2ab70e82c182d02030 empieza ffmpeg (11 argumentos)
ffmpeg-1  | 2026-12-21T18:11:53Z [worker] 52643a5078fd4f2ab70e82c182d02030 termina código=183
```

</details>

⏺ En Docker, los 20 s tardan 2,7 s y el worker ejecuta los trabajos (19 argumentos = mi comando). Pruebo también con BBB completo para ver el límite de 30 s, y lanzo pytest dentro de Docker.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && curl -s -w " HTTP %{http_code} %{time_total}s\n" -F "file=@media/bbb.mp4" http://localhost:8000/video/motion-vectors | cut -c1-200; docker compose run --rm api pytest tests/test_api_video_motion.py tests/test_video_motion.py --no-cov -q 2>&1 | tail -3
```

<details><summary>resultado</summary>

```text
{"detail":"El worker de ffmpeg no responde (timeout). ¿Está arrancado el contenedor de ffmpeg?"} HTTP 500 30.403493s
=========================== short test summary info ============================
FAILED tests/test_api_video_motion.py::test_devuelve_mp4_con_los_vectores_dibujados
1 failed, 13 passed, 4 skipped in 39.05s
```

</details>

⏺ Con BBB completo da 500 por timeout a los 30 s, como esperaba. Falla un test en Docker; miro por qué. Puede ser que el worker aún estuviera ocupado con el trabajo de BBB completo.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && docker compose logs ffmpeg | tail -6; sleep 20; docker compose run --rm api pytest tests/test_api_video_motion.py tests/test_video_motion.py --no-cov -q 2>&1 | grep -E "Error|assert|passed|failed" | head -10
```

<details><summary>resultado</summary>

```text
ffmpeg-1  | 2026-12-21T18:13:07Z [worker] bd926b5f9a22476db69c34f1ff3b21ef empieza ffmpeg (9 argumentos)
ffmpeg-1  | 2026-12-21T18:13:07Z [worker] bd926b5f9a22476db69c34f1ff3b21ef termina código=234
ffmpeg-1  | 2026-12-21T18:13:07Z [worker] 400f5eda32de461b82a85778f1e987ca empieza ffmpeg (11 argumentos)
ffmpeg-1  | 2026-12-21T18:13:07Z [worker] 400f5eda32de461b82a85778f1e987ca termina código=183
ffmpeg-1  | 2026-12-21T18:13:08Z [worker] 51207fade92546f89c45217edec29344 empieza ffmpeg (11 argumentos)
ffmpeg-1  | 2026-12-21T18:13:08Z [worker] 51207fade92546f89c45217edec29344 termina código=183
14 passed, 4 skipped in 8.40s
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && docker compose run --rm api pytest -q 2>&1 | tail -2
cd media && ffprobe -v error -show_entries stream=codec_type,codec_name,profile,width,height,nb_frames -of compact bbb_20s_mv_docker.mp4 bbb_60s_mv_docker.mp4
ffmpeg -hide_banner -loglevel error -i bbb_20s_mv_docker.mp4 -vf "select=eq(n\,438),scale=640:-1:flags=neighbor" -frames:v 1 -update 1 -y ../screenshots/s2/ex7_mv_bird_full.png
ffmpeg -hide_banner -loglevel error -i bbb_20s_mv_docker.mp4 -vf "select=eq(n\,438),crop=160:120:40:0,scale=640:-1:flags=neighbor" -frames:v 1 -update 1 -y ../screenshots/s2/ex7_mv_bird_zoom.png
ffmpeg -hide_banner -loglevel error -i bbb_60s_mv_docker.mp4 -vf "select=eq(n\,190),crop=160:90:120:20,scale=640:-1:flags=neighbor" -frames:v 1 -update 1 -y ../screenshots/s2/ex7_mv_bunny_zoom.png
ls -la ../screenshots/s2/ex7_*
```

<details><summary>resultado</summary>

```text
Required test coverage of 70% reached. Total coverage: 99.50%
475 passed, 47 skipped in 57.05s
Argument 'bbb_60s_mv_docker.mp4' provided as input filename, but 'bbb_20s_mv_docker.mp4' was already specified.
-rw-r--r--@ 1 juliocaballerocarrion  staff  96644 Dec 21 19:14 ../screenshots/s2/ex7_mv_bird_full.png
-rw-r--r--@ 1 juliocaballerocarrion  staff  43852 Dec 21 19:14 ../screenshots/s2/ex7_mv_bird_zoom.png
-rw-r--r--@ 1 juliocaballerocarrion  staff  45364 Dec 21 19:14 ../screenshots/s2/ex7_mv_bunny_zoom.png
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && for f in bbb_20s_mv_docker.mp4 bbb_60s_mv_docker.mp4; do ffprobe -v error -show_entries stream=codec_type,codec_name,profile,width,height,nb_frames -of compact $f; done
```

<details><summary>resultado</summary>

```text
stream|codec_name=h264|profile=High|codec_type=video|width=320|height=180|nb_frames=480
stream|codec_name=h264|profile=High|codec_type=video|width=320|height=180|nb_frames=240
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/screenshots/s2/ex7_mv_bunny_zoom.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/screenshots/s2/ex7_mv_bird_zoom.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && source ../.venv/bin/activate && python - <<'EOF'
import subprocess, numpy as np
for f, w, h in [("bbb_20s.mp4",320,180),("bbb_60s_10s.mp4",320,180)]:
    a = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-pix_fmt","gray","-f","rawvideo","-"],capture_output=True).stdout,np.uint8).reshape(-1,h,w).astype(int)
    b = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-flags2","+export_mvs","-i",f,"-vf","codecview=mv=pf","-pix_fmt","gray","-f","rawvideo","-"],capture_output=True).stdout,np.uint8).reshape(-1,h,w).astype(int)
    c = (np.abs(a-b)>40).reshape(len(a),-1).sum(1)
    top = np.argsort(c)[::-1][:6]
    print(f, "median", np.median(c), "top", [(int(i), int(c[i])) for i in top])
EOF
```

<details><summary>resultado</summary>

```text
bbb_20s.mp4 median 231.0 top [(41, 2992), (47, 2929), (43, 2480), (44, 2457), (50, 2340), (38, 2304)]
bbb_60s_10s.mp4 median 301.5 top [(178, 2189), (177, 2156), (91, 1969), (163, 1885), (176, 1803), (162, 1789)]
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && ffmpeg -hide_banner -loglevel error -i bbb_20s_mv_docker.mp4 -vf "select=eq(n\,41),scale=640:-1:flags=neighbor" -frames:v 1 -update 1 -y ../screenshots/s2/ex7_mv_pan.png; ffmpeg -hide_banner -loglevel error -i bbb_60s_mv_docker.mp4 -vf "select=eq(n\,178),scale=640:-1:flags=neighbor" -frames:v 1 -update 1 -y ../screenshots/s2/ex7_mv_bunny.png
```

<details><summary>resultado</summary>

```text
(Bash completed with no output)
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/screenshots/s2/ex7_mv_pan.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/screenshots/s2/ex7_mv_bunny.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && ffmpeg -hide_banner -loglevel error -f lavfi -i color=c=gray:s=320x180:r=24:d=2 -f lavfi -i testsrc=s=64x64:r=24:d=2 -filter_complex "[0][1]overlay=x='10+t*120':y=60" -c:v libx264 -profile:v baseline -pix_fmt yuv420p -y synth_fast.mp4 && ffmpeg -hide_banner -loglevel error -flags2 +export_mvs -i synth_fast.mp4 -vf "select=eq(n\,20),codecview=mv=pf,crop=160:100:60:40,scale=640:-1:flags=neighbor" -frames:v 1 -update 1 -y ex7_dir.png
```

<details><summary>resultado</summary>

```text
(Bash completed with no output)
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/ex7_dir.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cp media/ex7_dir.png screenshots/s2/ex7_mv_synthetic.png && rm screenshots/s2/ex7_mv_bird_full.png screenshots/s2/ex7_mv_bird_zoom.png screenshots/s2/ex7_mv_bunny_zoom.png
ffmpeg -hide_banner -loglevel error -i media/crf23_432.png -i media/crf18_432.png -i media/ex7_bird_i_raw.png -filter_complex "[0]scale=320:-1[a];[1]scale=320:-1[b];[2]scale=320:-1[c];[a][b][c]hstack=3" -update 1 -y screenshots/s2/ex7_mv_ghost_crf.png
ls -la screenshots/s2/ex7_*; docker compose down 2>&1 | tail -2
```

<details><summary>resultado</summary>

```text
-rw-r--r--@ 1 juliocaballerocarrion  staff  125567 Dec 21 19:15 screenshots/s2/ex7_mv_bunny.png
-rw-r--r--@ 1 juliocaballerocarrion  staff  160809 Dec 21 19:15 screenshots/s2/ex7_mv_ghost_crf.png
-rw-r--r--@ 1 juliocaballerocarrion  staff   75121 Dec 21 19:15 screenshots/s2/ex7_mv_pan.png
-rw-r--r--@ 1 juliocaballerocarrion  staff   12609 Dec 21 19:15 screenshots/s2/ex7_mv_synthetic.png
 Network practice1_default Removing 
 Network practice1_default Removed
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/screenshots/s2/ex7_mv_ghost_crf.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && grep -n "video/tracks" README.md | head; grep -n "^#" README.md | sed -n '1,60p' | grep -iA3 "tracks"; source .venv/bin/activate && python -m pytest -v 2>&1 | grep -E "motion|passed|failed|TOTAL|Required"; flake8 app services tests && echo "flake8: sin errores"
```

<details><summary>resultado</summary>

```text
26:| `POST /video/tracks` | Cuenta las pistas del archivo con ffprobe y da el tipo (video/audio/subtitle/data) y el códec de cada una, con idioma, título, canales o tamaño si aplica, y un resumen por tipo (`{"video": 1, "audio": 3}`) | vídeo (máx. 100 MB) | JSON |
tests/test_api_video_motion.py::test_devuelve_mp4_con_los_vectores_dibujados PASSED [ 23%]
tests/test_api_video_motion.py::test_entrada_con_audio_sale_sin_audio PASSED [ 23%]
tests/test_api_video_motion.py::test_archivo_que_no_es_video_da_400[texto] PASSED [ 24%]
tests/test_api_video_motion.py::test_archivo_que_no_es_video_da_400[ceros] PASSED [ 24%]
tests/test_api_video_motion.py::test_archivo_vacio_da_400 PASSED         [ 24%]
tests/test_api_video_motion.py::test_falta_el_archivo_da_422 PASSED      [ 24%]
tests/test_api_video_motion.py::test_errores_al_dibujar_dan_500[error0-ffmpeg fall\xf3 al dibujar los vectores] PASSED [ 24%]
tests/test_api_video_motion.py::test_errores_al_dibujar_dan_500[error1-no responde] PASSED [ 25%]
tests/test_api_video_motion.py::test_errores_al_dibujar_dan_500[error2-no est\xe1 instalado] PASSED [ 25%]
tests/test_video_motion.py::test_comando_exacto PASSED                   [ 92%]
tests/test_video_motion.py::test_opciones_del_decoder_van_antes_de_la_entrada PASSED [ 92%]
tests/test_video_motion.py::test_no_usa_la_opcion_vieja_vis_mb_type PASSED [ 92%]
tests/test_video_motion.py::test_devuelve_la_ruta_como_path PASSED       [ 93%]
tests/test_video_motion.py::test_lanza_error_si_ffmpeg_falla PASSED      [ 93%]
tests/test_video_motion.py::test_real_salida_es_mp4_h264_del_mismo_tamano_sin_audio PASSED [ 93%]
tests/test_video_motion.py::test_real_dibuja_la_rejilla_de_macroblocks PASSED [ 93%]
tests/test_video_motion.py::test_real_fotograma_i_no_tiene_vectores PASSED [ 93%]
tests/test_video_motion.py::test_real_flechas_donde_se_mueve_y_puntos_en_el_fondo PASSED [ 94%]
services/video_motion.py          7      0   100%
TOTAL                           997      5    99%
Required test coverage of 70% reached. Total coverage: 99.50%
======================= 521 passed, 1 skipped in 10.65s ========================
flake8: sin errores
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 20,30p README.md; grep -n "video/tracks\|### " README.md | sed -n 1,80p | tail -30
```

<details><summary>resultado</summary>

```text
| `POST /jpeg/encode` | Nuestro mini-JPEG del S1 (en gris): tamaño estimado y PSNR | imagen + `q` (1..100, por defecto 50) | JSON |
| `POST /battle` | JPEG vs JPEG 2000 con un tamaño máximo: PSNR y SSIM de cada uno | imagen + `target_bytes` (500..20 000 000) | JSON |
| `POST /video/resize` | Cambia la resolución de un vídeo a `width`x`height` exactos (con ffmpeg; si la proporción cambia, se deforma) | vídeo (máx. 100 MB) + `width` (16..960, par) + `height` (16..540, par) | MP4 (H.264 + AAC) |
| `POST /video/chroma` | Recodifica un vídeo en H.264 con el submuestreo de croma elegido (mismos ajustes en los tres modos; 4:4:4 y 4:2:2 no se ven en muchos navegadores) | vídeo (máx. 100 MB) + `mode` (`4:4:4`, `4:2:2` o `4:2:0`) | MP4 (H.264 `yuv444p`/`yuv422p`/`yuv420p` + AAC) |
| `POST /video/info` | Lee un vídeo con ffprobe y devuelve sus datos principales: contenedor, duración, tamaño, bitrate; codec, profile, level, tamaño, fps, `pix_fmt` y fotogramas del vídeo; codec, frecuencia, canales y bitrate del audio (lo que ffprobe no dé sale `null`) | vídeo (máx. 100 MB) | JSON |
| `POST /video/bbb-container` | Recorta el vídeo a 20 s y lo empaqueta en un MP4 con 4 pistas: el vídeo original sin recodificar + audio AAC mono + MP3 estéreo 96 kb/s + AC3 192 kb/s (un solo comando de ffmpeg; el vídeo tiene que tener audio) | vídeo (máx. 100 MB) + `start` (segundos, >= 0, por defecto 0) | MP4 (4 pistas) |
| `POST /video/tracks` | Cuenta las pistas del archivo con ffprobe y da el tipo (video/audio/subtitle/data) y el códec de cada una, con idioma, título, canales o tamaño si aplica, y un resumen por tipo (`{"video": 1, "audio": 3}`) | vídeo (máx. 100 MB) | JSON |

La documentación interactiva (Swagger) está en **http://localhost:8000/docs**: desde ahí se puede probar todo sin escribir ningún comando.

## Arquitectura
26:| `POST /video/tracks` | Cuenta las pistas del archivo con ffprobe y da el tipo (video/audio/subtitle/data) y el códec de cada una, con idioma, título, canales o tamaño si aplica, y un resumen por tipo (`{"video": 1, "audio": 3}`) | vídeo (máx. 100 MB) | JSON |
130:### GET /health
142:### POST /color/rgb-to-yuv
162:### POST /image/resize
178:### POST /image/chroma
194:### POST /jpeg/encode
212:### POST /battle
233:### Si algo va mal
```

</details>

⏺ En el README el ex6 solo tiene una fila en la tabla de endpoints, así que añado otra igual para el ex7.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python - <<'EOF'
from pathlib import Path
p = Path("README.md"); s = p.read_text()
anchor = [l for l in s.splitlines() if l.startswith("| `POST /video/tracks`")][0]
fila = "| `POST /video/motion-vectors` | Dibuja sobre el vídeo la rejilla de macroblocks (16x16) y los vectores de movimiento que guardó el encoder (`codecview`; un bloque quieto sale como un punto). Solo códecs que exportan vectores (H.264, MPEG-2, MPEG-4 Part 2); tiene que procesarse en < 30 s (~20 s de vídeo a 320x180 va sobrado) | vídeo (máx. 100 MB) | MP4 (H.264, sin audio) |"
s = s.replace(anchor, anchor + "\n" + fila, 1)
p.write_text(s)
EOF
git add README.md && git commit -q -m "docs: document POST /video/motion-vectors in README

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1
```

<details><summary>resultado</summary>

```text
b37891c docs: document POST /video/motion-vectors in README
```

</details>

⏺ El docstring del router dice "unos 20 s de vídeo", pero lo medido da más margen: 20 s tardan 2,7 s en Docker y BBB completo se pasa de los 30 s. Lo corrijo con los datos reales.

**🔧 Edit**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/app/routers/video.py
--- antes
        file: Vídeo subido (como mucho 100 MB, pero tiene que procesarse
            en menos de 30 s: con 320x180 unos 20 s de vídeo).
+++ después
        file: Vídeo subido (como mucho 100 MB, pero tiene que procesarse
            en menos de 30 s. Medido en Docker a 320x180: 20 s de vídeo
            -> 2,7 s; Big Buck Bunny entero (10 min) -> timeout, 500).
```

<details><summary>resultado</summary>

```text
The file /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/app/routers/video.py has been updated successfully.

You may not have seen this part of the file. Its first lines and the lines around your edit:
1	"""Router de vídeo (S2 – MPEG-4 Lab): ``POST /video/resize`` (ex2),
2	``POST /video/chroma`` (ex3), ``POST /video/info`` (ex4),
3	``POST /video/bbb-container`` (ex5), ``POST /video/tracks`` (ex6) y
...
510	
511	    Args:
512	        file: Vídeo subido (como mucho 100 MB, pero tiene que procesarse
[your edit]
515	
516	    Returns:
517	        Response: El MP4 (``video/mp4``), del mismo tamaño que la entrada.
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && flake8 app && git add app/routers/video.py && git commit -q -m "docs: state measured duration limit of /video/motion-vectors

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1
```

<details><summary>resultado</summary>

```text
9a39662 docs: state measured duration limit of /video/motion-vectors
```

</details>

⏺ Ahora la sección del ex7 en `S2_RESULTS.md`.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> S2_RESULTS.md <<'EOF'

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

   Era la forma antigua de pintar el tipo de macroblock (y `vis_qp`, `mv`
   dentro de `-debug`). FFmpeg la quitó (4.x) al mover la visualización
   al filtro `codecview`. La IA (yo) se la sabía de tutoriales viejos.
2. **Quitando el `-debug`, salen vectores pero ningún bloque**:
   `codecview=mv=pf+bf+bb` solo pinta flechas. Para los macroblocks hay que
   pedirle `block=1` **y** que el decoder exporte los parámetros de cada
   bloque con `-export_side_data +venc_params`. Sin esa opción `block=1`
   no hace nada y ffmpeg no avisa (probado).
3. **Las opciones del decoder tienen que ir antes de `-i`.** Si
   `-flags2 +export_mvs` va detrás, es una opción de salida (del encoder),
   ffmpeg no da ningún error y simplemente no sale ninguna flecha
   (probado con el vídeo sintético).
4. **`bf+bb` no sirve con BBB**: es H.264 Constrained Baseline, sin
   fotogramas B (en `bbb_20s.mp4`: 40 I y 440 P). Solo hay vectores `pf`.
   Se deja `pf+bf+bb` para que funcione con vídeos que sí tengan B.
5. **Puntos fantasma por recodificar con CRF 23** (no lo vi hasta mirar
   fotogramas I). En un fotograma I del original no hay vectores, pero
   en el MP4 de salida salían puntos tenues en el cielo: libx264 codifica
   ese fotograma como B (fotograma 432 de la salida: `B`), copia los
   bloques del cielo de los vecinos (que sí llevan puntos) y, con CRF 23,
   no gasta bits en borrarlos. Con `-crf 18` casi desaparecen (y el MP4
   pasa de 0,82 a 1,45 MB). Comparación (CRF 23 / CRF 18 / sin
   recodificar), fotograma 432 (I en el original):

   ![](screenshots/s2/ex7_mv_ghost_crf.png)

6. **Lo que se ve no es "el movimiento"**: son los vectores que eligió el
   encoder para comprimir. En zonas lisas (el cielo del paneo inicial)
   hay flechas largas que no corresponden a nada que se mueva: el encoder
   escoge el bloque de referencia más barato, y en un cielo liso casi
   cualquiera vale.

### Comando final

```bash
ffmpeg -y -flags2 +export_mvs -export_side_data +venc_params \
  -i media/bbb_20s.mp4 -map 0:v:0 \
  -vf codecview=mv=pf+bf+bb:block=1 \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -an media/bbb_20s_mv.mp4
```

| Argumento | Qué hace |
|---|---|
| `-y` | Sobrescribe la salida si existe. |
| `-flags2 +export_mvs` | Opción del **decoder** (va antes de `-i`): guarda los vectores de movimiento de cada fotograma como *side data* (`AVMotionVector`: bloque, origen, destino). |
| `-export_side_data +venc_params` | Opción del decoder: exporta también los parámetros de codificación de cada bloque (posición, tamaño y QP). En H.264 FFmpeg da uno por **macroblock de 16x16**. |
| `-i …` | La entrada. |
| `-map 0:v:0` | Solo el primer vídeo (es una visualización: sin audio). |
| `-vf codecview=…` | Filtro que lee ese *side data* y lo dibuja. |
| `mv=pf+bf+bb` | Vectores hacia delante de los P (`pf`), hacia delante de los B (`bf`) y hacia atrás de los B (`bb`). Con BBB solo hay `pf`. |
| `block=1` | Dibuja el borde de cada bloque que viene en `venc_params`: la rejilla de macroblocks. |
| `-c:v libx264 -crf 18` | Hay que recodificar (los filtros trabajan con fotogramas decodificados). CRF 18 en vez de 23 para que las líneas de 1 px no se emborronen ni dejen puntos fantasma. |
| `-pix_fmt yuv420p` | 4:2:0 de 8 bits, el que reproduce cualquier navegador. |
| `-an` | Sin audio. |

**Macroblocks: qué es y qué no es la rejilla.** Es la de los macroblocks
que exporta el decoder (1 bloque de `venc_params` = 1 macroblock de
16x16), no una rejilla fija dibujada con `drawgrid`. Pero NO muestra la
partición interna de cada macroblock (16x8, 8x16, 8x8, 4x4): FFmpeg no la
exporta. En BBB la partición tampoco aporta mucho: hay unos 239 vectores
por fotograma P (9 560 bytes de *side data* / 40 bytes por vector) para
20 x 12 = 240 macroblocks, o sea, un vector por macroblock (el encoder
usó casi siempre 16x16).

Cómo leerlo: cada flecha sale del sitio del bloque en el fotograma de
referencia y la punta está en el bloque actual (apunta hacia donde se
mueve; comprobado con un cuadrado que va hacia la derecha). Un vector
cero (bloque quieto, típico de los *skip*) es un **punto** en el centro
del bloque. En los fotogramas I no hay ni flechas ni puntos.

### Resultado

Endpoint: `POST /video/motion-vectors` (`services/video_motion.py`).

| Entrada | Dónde | Respuesta |
|---|---|---|
| `media/bbb_20s.mp4` | local | 200, `video/mp4`, 1 445 550 B, 0,3 s |
| `media/bbb_20s.mp4` | Docker | 200, `video/mp4`, 1 445 542 B, 2,7 s |
| `media/bbb_60s_10s.mp4` (`-ss 60 -t 10` de BBB) | Docker | 200, 667 436 B, 1,9 s |
| `media/bbb.mp4` (BBB entero, 10 min) | Docker | 500 timeout a los 30 s |
| texto | los dos | 400 `El archivo no es un vídeo válido o está corrupto.` |
| archivo vacío | los dos | 400 `El archivo está vacío.` |
| sin `file` | local | 422 |

Salidas: `media/bbb_20s_mv_docker.mp4` y `media/bbb_60s_mv_docker.mp4` (no
se suben). `ffprobe`: `h264`, `High`, 320x180, 480 / 240 fotogramas, solo
una pista de vídeo.

Fotogramas (ampliados x2 sin suavizar para ver las líneas de 1 px):

- `screenshots/s2/ex7_mv_bunny.png`: recorte del minuto 60, fotograma 178.
  El conejo se mueve y tiene flechas largas casi verticales; las flores del
  primer plano y el cielo, quietos, solo tienen puntos.

  ![](screenshots/s2/ex7_mv_bunny.png)
- `screenshots/s2/ex7_mv_pan.png`: `bbb_20s`, fotograma 41 (paneo del
  principio). Flechas largas en el cielo liso: vectores del encoder, no
  movimiento real (ver punto 6 de arriba).

  ![](screenshots/s2/ex7_mv_pan.png)
- `screenshots/s2/ex7_mv_synthetic.png`: vídeo sintético (fondo gris
  quieto + cuadrado `testsrc` a 5 px/fotograma hacia la derecha), sin
  `block`, ampliado x4. Flechas hacia la derecha en el cuadrado, puntos
  en el fondo.

  ![](screenshots/s2/ex7_mv_synthetic.png)

Los fotogramas con más movimiento se buscaron automáticamente: se pinta
solo `codecview=mv=pf` (sin recodificar) y se cuentan los píxeles que
cambian respecto al original en cada fotograma (mediana 231 en
`bbb_20s`, máximo 2 992 en el fotograma 41).
EOF
git add S2_RESULTS.md screenshots/s2/ex7_mv_bunny.png screenshots/s2/ex7_mv_pan.png screenshots/s2/ex7_mv_synthetic.png screenshots/s2/ex7_mv_ghost_crf.png && git commit -q -m "docs: add ex7 motion vector results and screenshots

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1
```

<details><summary>resultado</summary>

```text
61512c9 docs: add ex7 motion vector results and screenshots
```

</details>

⏺ Suavizo una afirmación que no he comprobado: la versión exacta en la que FFmpeg quitó `vis_mb_type`.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python - <<'EOF'
from pathlib import Path
p = Path("S2_RESULTS.md"); s = p.read_text()
old = """   dentro de `-debug`). FFmpeg la quitó (4.x) al mover la visualización
   al filtro `codecview`."""
new = """   dentro de `-debug`). FFmpeg la quitó del decoder (hace años; no he
   comprobado en qué versión exacta) y la visualización quedó en el
   filtro `codecview`."""
assert old in s; p.write_text(s.replace(old, new))
EOF
git add S2_RESULTS.md && git commit -q -m "docs: soften unverified version claim in ex7 results

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"; tail -60 PROMPTS.md | head -70
```

<details><summary>resultado</summary>

```text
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
… (30 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n '/^## Ejercicio 6/,/^### Cómo lo he verificado/p' PROMPTS.md | head -80
```

<details><summary>resultado</summary>

```text
## Ejercicio 6 – POST /battle

Herramienta: Claude (Opus 5.5) en la app de Claude, con acceso a la carpeta
del repo. Trabajo en mi rama `Carrascal` (sale de `main` con el ex1–ex5 de
Julio). Esta vez fuimos **paso a paso**: antes de tocar nada la IA me dijo
qué iba a cambiar, yo confirmaba, y cada paso acababa en un commit que
revisaba e hice yo en VS Code.

### Prompt

~~~~markdown
# P1 "Ship it! JPEG as a Service" – Ejercicio 6: POST /battle

Hola! Te pongo en contexto y luego te explico qué quiero, ¿vale?

## 1. Contexto del proyecto

Estoy haciendo la práctica P1 de la asignatura de codificación de vídeo de la UPF ("Ship it! JPEG as a Service"): convertir el seminario S1 ("Build your own JPEG") en una API con FastAPI y Docker. La hago en pareja; mi compañero ha hecho los ejercicios 1–5 y yo sigo desde el 6 en mi rama `Carrascal` (sale de `main`).

Lo que hay ahora en el repo:

- `app/`: `main.py` (app, `GET /health`, `include_router`), `schemas.py` (modelos Pydantic, p. ej. `JpegEncodeOut`) y `routers/` (`color.py`, `image.py`, `jpeg.py`). Mira sobre todo **`app/routers/jpeg.py`**: lee la subida, valida con `load_grayscale(BytesIO(datos))`, devuelve 400 si no es imagen o mide menos de 8x8, y convierte el PSNR infinito a `null` (JSON no tiene Infinity).
- `services/`: el S1 migrado. Para este ejercicio importan `metrics.py` (`psnr`, `mse`), `mini_jpeg.py` (`load_grayscale`, `compress`, `estimate_size_bytes`) y `dwt.py` (clase `DWT`, ex9 del S1).
- `services/ffmpeg_runner.py` + `docker-compose.yml` (ex5): la API habla con el contenedor de FFmpeg por un volumen compartido y una cola de archivos (`/data/jobs`).
- `tests/` con pytest, `requirements.txt` (fastapi, uvicorn, numpy, scipy, pillow, PyWavelets, python-multipart), `requirements-dev.txt`, `Dockerfile` (API, UID 1000) y `ffmpeg/Dockerfile`.
- `PROMPTS.md` con las secciones del ex1–ex5 (**míralas**: la del ex6 sigue la misma estructura) y `AI_REVIEW.md` (revisión con IA del S1).

**Léete antes de empezar** `app/routers/jpeg.py`, `app/schemas.py`, `services/metrics.py`, `services/mini_jpeg.py`, `services/dwt.py` y el ex9 de `s1/first_seminar.py`, y usa los nombres reales.

Lo que viene después (que **NO** tienes que hacer ahora): en el **ex7 los tests de los endpoints** con TestClient y coverage ≥ 70 %, en el ex8 el README con Mermaid, en el ex9 la revisión de la infraestructura y en el ex10 los ataques a la API. Lo que hagas tiene que dejar eso fácil, sin adelantar trabajo.
… (50 líneas más)
```

</details>

⏺ Esa es la sección del ex6 de la P1, no la del S2. Busco la del S2.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && grep -n "^## Ejercicio\|^# S2\|^### " PROMPTS.md | tail -14; awk 'NR>=3236' PROMPTS.md | grep -n "### Qué hizo" -A40 | head -60
```

<details><summary>resultado</summary>

```text
3041:### Qué hizo la IA
3069:### Decisiones
3111:### Revisión del orquestador
3131:### Qué tuve que arreglar a mano
3133:### Cómo lo he verificado
3236:## Ejercicio 6 – Contador de pistas
3238:### Prompt
3241:# S2 "MPEG-4 Lab" – instrucciones comunes (léelas antes del ejercicio)
3294:### Log del agente
3298:### Qué hizo la IA
3306:### Decisiones
3317:### Revisión del orquestador
3334:### Qué tuve que arreglar a mano
3336:### Cómo lo he verificado
34:  - `### Qué hizo la IA` → resumen corto tuyo.
35-  - `### Decisiones` → las que has tomado tú sin poder preguntar, con el porqué.
36-  - `### Qué tuve que arreglar a mano` → **vacío** (lo escribe Julio).
37-  - `### Cómo lo he verificado` → comandos con su output real.
38-
39-**Al terminar**, tu último mensaje tiene que tener: (1) resumen de lo hecho y de los commits, (2) problemas o dudas que quedan, y (3) **EXPLÍCAMELO TODO**: explicación como profe de los conceptos del ejercicio (qué es, cada argumento de FFmpeg, por qué), enlazada con la teoría de codificación de vídeo, y 2-3 preguntas que le podría hacer el profe a Julio, con respuesta. Julio la estudiará desde el log.
40-
41----
42-# Ejercicio 6 – Contador de pistas
43-
44-> **Track counter.** Create an endpoint that reads an MP4 and says how many tracks it contains. And the type and codec of each track.
45-> Deliver: endpoint tested with your MP4 from exercise 5
46-
47-## Qué quiero
48-
49-- `POST /video/tracks` en `app/routers/video.py`, usando `run_ffprobe` (del ejercicio 4) con `-show_streams` en JSON. Reutiliza lo que puedas de `services/video_info.py` sin duplicar código (si lo refactorizas, commit `refactor:` aparte y que sus tests sigan pasando).
… (44 líneas más)
```

</details>

⏺ Escribo la sección del ex7 en `PROMPTS.md`.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> PROMPTS.md <<'EOF'

## Ejercicio 7 – Macroblocks y motion vectors

### Prompt

<!-- PROMPT_EX7 -->

### Log del agente

[agent_logs/ex7_motion_vectors.md](agent_logs/ex7_motion_vectors.md)

### Qué hizo la IA

- **Paso 0**: apuntó en `S2_RESULTS.md` su primer comando sin probar nada
  (`-flags2 +export_mvs -debug vis_mb_type ... -vf codecview=mv=pf+bf+bb`)
  y lo commiteó solo.
- **Probar y arreglar**: el primer comando falla (`vis_mb_type` ya no
  existe en ffmpeg 9.1 ni en el 8.1.4 de Alpine). Sin él salen vectores
  pero no bloques. Mirando `ffmpeg -h filter=codecview` encontró
  `block=1`, que necesita `-export_side_data +venc_params` para dibujar
  los macroblocks de 16x16. Comprobó con un vídeo sintético (fondo quieto
  y un cuadrado que se mueve) que hay flechas donde algo se mueve y
  puntos en el fondo, que apuntan hacia donde va el movimiento, y que
  con las opciones del decoder después de `-i` no sale nada y ffmpeg no
  avisa.
- **Service** `services/video_motion.py` (`draw_motion_vectors`) y
  **endpoint** `POST /video/motion-vectors` (mismo flujo
  `_procesar_video` que `/video/resize`).
- Mirando fotogramas I de la salida encontró **puntos fantasma** que
  venían de recodificar con CRF 23. Commit `fix:` aparte para pasar a
  `-crf 18`.
- **Tests**: `tests/test_video_motion.py` (9: comando exacto, opciones
  del decoder antes de `-i`, sin `vis_mb_type`, errores; y con ffmpeg de
  verdad: MP4 válido, rejilla en los bordes de cada bloque de 16, nada en
  el fotograma I, flechas en el cuadrado y solo un punto por bloque en el
  fondo) y `tests/test_api_video_motion.py` (9). Helpers nuevos:
  `generar_video_con_movimiento` y `fotograma_gris`.
- **Docs**: README (fila de la tabla), `S2_RESULTS.md` (primer comando,
  qué estaba mal, comando final, resultado) y 4 capturas
  `screenshots/s2/ex7_mv_*.png`.

### Decisiones

- **Macroblocks con `codecview=block=1` + `venc_params`, no con
  `drawgrid`.** Sale la rejilla de los macroblocks que exporta el decoder
  (16x16 en H.264), no una rejilla dibujada a mano. Limitación: no se ve
  la partición interna (16x8, 8x8, 4x4) porque FFmpeg no la exporta. En
  BBB da igual: hay ~1 vector por macroblock (239 por fotograma P para
  240 macroblocks).
- **`mv=pf+bf+bb`** aunque BBB no tenga B: con vídeos que sí tengan B
  también salen sus vectores, y no cuesta nada.
- **Sin audio** (`-map 0:v:0 -an`): es una visualización; el enunciado
  dice que sin audio está bien.
- **`-crf 18`** en vez del 23 por defecto: con 23 salían puntos fantasma
  en los fotogramas I (ver *Qué estaba mal*, punto 5). Cuesta ~1,8x más
  bytes (1,45 MB por 20 s a 320x180), pero si no, la visualización
  engaña.
- **Resolución original, sin ampliar.** Con 320x180 las flechas son
  cortas (unos píxeles). Ampliar antes de `codecview` no sirve: los
  vectores vienen en píxeles del original y el *side data* no se escala
  con la imagen. Ampliar después solo agranda el vídeo. Para las
  capturas sí he ampliado x2 o x4 sin suavizar (`flags=neighbor`).
- **Sin límite de duración propio.** Se usa el timeout de 30 s que ya
  hay. Medido en Docker: 20 s de BBB → 2,7 s; BBB entero (10 min) → 500
  por timeout. No lo cambio (el enunciado común dice que no se toquen los
  límites); queda documentado en el docstring y en el README.
- **Recorte con más movimiento** `media/bbb_60s_10s.mp4` (`-ss 60 -t 10
  -c copy` de BBB) y elegir los fotogramas buscándolos automáticamente
  (los que más píxeles cambian con `codecview=mv=pf`), no a ojo: los
  primeros que elegí (2 s y 18 s) resultaron ser fotogramas I, sin
  vectores.

### Qué tuve que arreglar a mano

### Cómo lo he verificado

```text
# --- Primer comando (tal cual) ---
$ ffmpeg -version | head -1                      # Mac
ffmpeg version 9.1 Copyright (c) 2000-2026 the FFmpeg developers
$ docker compose run --rm --entrypoint sh ffmpeg -c 'ffmpeg -version | head -1'
ffmpeg version 8.1.4 Copyright (c) 2000-2026 the FFmpeg developers
$ ffmpeg -flags2 +export_mvs -debug vis_mb_type -i media/bbb_20s.mp4 \
    -vf codecview=mv=pf+bf+bb -c:v libx264 -an media/bbb_mv_first.mp4
[h264] [Eval] Undefined constant or missing '(' in 'vis_mb_type'
[h264] Unable to parse "debug" option value "vis_mb_type"
Error applying decoder options: Invalid argument
Exiting with exit code -22
$ ffmpeg -h filter=codecview | grep -E "block|qp"     # en los dos ffmpeg
   qp                <boolean>    ..FV....... (default false)
   block             <boolean>    ..FV....... set block partitioning structure to visualize (default false)

# --- Comprobaciones a mano (fotogramas mirados con Read) ---
sin -export_side_data +venc_params, block=1      -> sin rejilla
-flags2 +export_mvs DESPUÉS de -i                -> sin flechas, sin aviso
cuadrado a 5 px/fotograma hacia la derecha       -> flechas -> en el cuadrado, puntos en el fondo
$ ffmpeg -flags2 +export_mvs -i media/bbb_20s.mp4 -vf "select='between(n,430,434)',showinfo" -f null -
n:0 type:P side data - Motion vectors: (9560 bytes)
n:1 type:P side data - Motion vectors: (9440 bytes)
n:2 type:I                                       (sin vectores)
n:3 type:P side data - Motion vectors: (8240 bytes)
fotograma 432 (I) de la salida con CRF 23        -> puntos fantasma; con CRF 18 casi nada
$ ffprobe ... media/bbb_20s_mv_local.mp4 | sed -n 433p   # tipo en la salida
B

# --- Tests y estilo ---
$ python -m pytest -v
tests/test_api_video_motion.py ... 9 PASSED
tests/test_video_motion.py ... 9 PASSED
services/video_motion.py          7      0   100%
TOTAL                           997      5    99%
Required test coverage of 70% reached. Total coverage: 99.50%
======================= 521 passed, 1 skipped in 10.65s ========================
$ flake8 app services tests
(sin errores)

# --- En local (uvicorn) ---
$ curl -s -o media/bbb_20s_mv_local.mp4 -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/motion-vectors
HTTP 200 video/mp4 820649 B 0.278984s            (todavía con CRF 23; después, 1 445 550 B)
$ curl -s -o media/bbb_60s_mv_local.mp4 -F "file=@media/bbb_60s_10s.mp4" ...
HTTP 200 video/mp4 420956 B 0.136738s
$ curl -F file=@media/no_video.txt ...
{"detail":"El archivo no es un vídeo válido o está corrupto."} HTTP 400
$ curl -F file=@media/vacio.mp4 ...
{"detail":"El archivo está vacío."} HTTP 400
$ curl -X POST http://localhost:8000/video/motion-vectors
{"detail":[{"type":"missing","loc":["body","file"],"msg":"Field required","input":null}]} HTTP 422
$ ffprobe -show_entries stream=codec_type,codec_name,profile,width,height,nb_frames media/bbb_20s_mv_local.mp4
stream|codec_name=h264|profile=High|codec_type=video|width=320|height=180|nb_frames=480
(uvicorn parado al acabar)

# --- En Docker (docker compose up --build -d) ---
$ curl -s -o media/bbb_20s_mv_docker.mp4 -F "file=@media/bbb_20s.mp4" ...
HTTP 200 video/mp4 1445542 B 2.671936s
$ curl -s -o media/bbb_60s_mv_docker.mp4 -F "file=@media/bbb_60s_10s.mp4" ...
HTTP 200 video/mp4 667436 B 1.905036s
no_video.txt -> 400, vacio.mp4 -> 400 (los mismos mensajes)
$ curl -F "file=@media/bbb.mp4" ...              # BBB entero, 10 min
{"detail":"El worker de ffmpeg no responde (timeout). ¿Está arrancado el contenedor de ffmpeg?"} HTTP 500 30.403493s
$ docker compose logs ffmpeg | tail
ffmpeg-1  | 2026-12-21T18:11:48Z [worker] 7366e47c... empieza ffmpeg (19 argumentos)
ffmpeg-1  | 2026-12-21T18:11:50Z [worker] 7366e47c... termina código=0
ffmpeg-1  | 2026-12-21T18:11:51Z [worker] 2a44c784... empieza ffmpeg (19 argumentos)
ffmpeg-1  | 2026-12-21T18:11:52Z [worker] 2a44c784... termina código=0
ffmpeg-1  | 2026-12-21T18:11:53Z [worker] 52643a50... termina código=183
(19 argumentos = el comando de codecview; 11 = check_video; 183 = no_video.txt)
$ ffprobe ... media/bbb_20s_mv_docker.mp4 media/bbb_60s_mv_docker.mp4
stream|codec_name=h264|profile=High|codec_type=video|width=320|height=180|nb_frames=480
stream|codec_name=h264|profile=High|codec_type=video|width=320|height=180|nb_frames=240

$ docker compose run --rm api pytest tests/test_api_video_motion.py tests/test_video_motion.py --no-cov -q
1 failed, 13 passed, 4 skipped               # justo después del BBB entero: el worker seguía
                                             # con ese trabajo (1 a la vez) y el test esperó > 30 s
14 passed, 4 skipped in 8.40s                # repetido cuando el worker quedó libre
$ docker compose run --rm api pytest -q
Required test coverage of 70% reached. Total coverage: 99.50%
475 passed, 47 skipped in 57.05s
$ docker compose down

# --- Fotogramas mirados (salida de Docker) ---
screenshots/s2/ex7_mv_bunny.png      flechas verticales en el conejo, puntos en las flores quietas
screenshots/s2/ex7_mv_pan.png        flechas largas en el cielo liso (vectores del encoder)
screenshots/s2/ex7_mv_synthetic.png  cuadrado -> flechas a la derecha; fondo -> puntos
screenshots/s2/ex7_mv_ghost_crf.png  CRF 23 / CRF 18 / sin recodificar en un fotograma I
```
EOF
git add PROMPTS.md && git commit -q -m "docs: add S2 ex7 section to PROMPTS.md

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -10 && git status --short
```

<details><summary>resultado</summary>

```text
34de0a0 docs: add S2 ex7 section to PROMPTS.md
c081546 docs: soften unverified version claim in ex7 results
61512c9 docs: add ex7 motion vector results and screenshots
9a39662 docs: state measured duration limit of /video/motion-vectors
b37891c docs: document POST /video/motion-vectors in README
5c1f346 fix: encode motion vector video at CRF 18 to avoid ghost dots
421f92c feat(api): add POST /video/motion-vectors
437ffed feat(services): draw macroblocks and motion vectors with codecview
8eb9644 docs: record first ex7 ffmpeg command before testing
945b486 docs: add ex6 agent log and orchestrator review
?? .coverage
```

</details>

⏺ Terminado: `POST /video/motion-vectors` funciona en local y en Docker, y he revisado los fotogramas uno a uno. El primer comando que propuse no funcionaba; lo apunté antes de probarlo y no lo he corregido.

## 1. Qué he hecho y commits

**Mi primer comando, sin probar** (es parte de lo que se entrega):
```
ffmpeg -flags2 +export_mvs -debug vis_mb_type -i media/bbb_20s.mp4 -vf codecview=mv=pf+bf+bb -c:v libx264 -an media/bbb_mv.mp4
```

**Qué estaba mal** (todo comprobado con el ffmpeg 9.1 del Mac y el 8.1.4 de Alpine):
1. `-debug vis_mb_type` ya no existe en estos ffmpeg: el comando ni arranca (`Unable to parse "debug" option value "vis_mb_type"`).
2. Quitándolo, salen flechas pero ningún bloque. Para los macroblocks hacen falta `block=1` en `codecview` y `-export_side_data +venc_params` en el decoder. Sin esa opción, `block=1` no hace nada y ffmpeg no avisa.
3. Las opciones del decoder tienen que ir antes de `-i`. Si van detrás, no sale ninguna flecha y ffmpeg tampoco avisa.
4. `bf+bb` no aporta nada con BBB: no tiene fotogramas B (40 I y 440 P).
5. Un fallo que no esperaba: al recodificar con CRF 23 aparecían "puntos fantasma" en los fotogramas I. Libx264 codificaba ese fotograma como B copiando bloques de los vecinos, que sí llevan puntos. Con `-crf 18` casi desaparecen; el vídeo pasa de 0,82 a 1,45 MB.

**Comando final:**
```
ffmpeg -y -flags2 +export_mvs -export_side_data +venc_params -i entrada -map 0:v:0 \
  -vf codecview=mv=pf+bf+bb:block=1 -c:v libx264 -crf 18 -pix_fmt yuv420p -an salida.mp4
```

**Verificación:**
- **Tests:** 521 pasan y 1 se salta (cobertura 99,5 %); flake8 sin errores.
- **Local y Docker:** 200 con `bbb_20s.mp4` y con un recorte del minuto 60; 400 con texto y con archivo vacío; 422 si falta el archivo. En Docker, los `curl` los ejecuta el worker y los 20 s tardan 2,7 s.
- **Fotogramas:** en el conejo hay flechas donde se mueve y puntos en las flores quietas. Con un cuadrado sintético que va hacia la derecha, las flechas apuntan a la derecha y el fondo sale con puntos.

**Commits** (10, todos en `Julio-Caballero`, sin push):
- `8eb9644` primer comando
- `437ffed` service
- `421f92c` endpoint
- `5c1f346` paso a CRF 18
- `b37891c`, `9a39662`, `61512c9`, `c081546`, `34de0a0` documentación (README, docstring, `S2_RESULTS.md` con 4 capturas `screenshots/s2/ex7_mv_*.png`, `PROMPTS.md`)

## 2. Problemas o dudas que quedan

- **BBB completo (10 min) da 500 por timeout** a los 30 s. No he cambiado el límite porque las instrucciones dicen que no se toca. Con 20 s va sobrado.
- **Puede fallar un test en Docker justo después de ese timeout.** El worker sigue con el trabajo abandonado (hace uno a la vez) y el siguiente espera más de 30 s. Me pasó una vez; al repetirlo pasaron todos. El problema ya estaba antes de este ejercicio; no lo he tocado.
- **La rejilla son los macroblocks de 16x16, no su partición interna** (16x8, 8x8, 4x4), porque FFmpeg no la exporta. En BBB casi no importa: hay unos 239 vectores por fotograma P para 240 macroblocks.
- **Hay flechas que no son movimiento.** En el paneo del principio salen flechas largas en el cielo liso: son vectores que eligió el encoder, no algo que se mueva.
- **Dos cosas sin comprobar:** el link de la wiki de FFmpeg en el docstring y la versión exacta en la que se quitó `vis_mb_type`.

## 3. EXPLÍCAMELO TODO

**Predicción entre fotogramas.** H.264 no guarda cada fotograma entero.
- Un **I** se codifica solo, como un JPEG: transformada DCT, cuantización y codificación de entropía por bloques.
- En un **P**, cada **macroblock** (16x16 de luma y 8x8 de cada croma en 4:2:0) busca en un fotograma ya decodificado el trozo que más se le parece. Guarda solo el **vector de movimiento** (cuánto se desplaza) y el **residuo** (la diferencia, que sí pasa por DCT y cuantización).
- Un **B** puede mirar hacia atrás y hacia delante. BBB es *Constrained Baseline*, el perfil más simple: no tiene B, así que solo hay vectores hacia delante (`pf`).
- Si un bloque no cambia, el encoder lo marca como *skip*: vector cero (o el predicho) y sin residuo. Por eso el fondo quieto sale como puntos.

**Qué hace cada argumento:**
- `-flags2 +export_mvs`: le pide al decoder que, además de los píxeles, entregue con cada fotograma la lista de vectores (*side data*). Va antes de `-i` porque es una opción de **ese archivo de entrada**.
- `-export_side_data +venc_params`: entrega también la posición, el tamaño y el QP de cada macroblock. Es lo que usa `block=1` para dibujar la rejilla.
- `codecview`: un filtro que no calcula nada; solo pinta ese *side data*. `mv=pf+bf+bb` elige qué vectores pintar y `block=1` dibuja los bordes de los bloques.
- Hay que **recodificar** (`libx264`) porque los filtros trabajan con fotogramas decodificados. Esa recodificación tiene pérdidas: con CRF 23 los puntos de 1 px se "heredaban" entre fotogramas en el cielo liso. Es justo la predicción con *skip*, aplicada a nuestro propio dibujo.
- `-map 0:v:0 -an`: solo el vídeo, sin audio.

**Cómo leer las flechas.** Cada flecha va de la posición del bloque en el fotograma de referencia a su posición actual, con la punta en el bloque actual. Un vector no es "el movimiento real" (eso sería el *optical flow*): es lo que le salía más barato al encoder. En zonas lisas, casi cualquier bloque de referencia vale.

**Preguntas que te puede hacer el profe:**
1. *¿Por qué en algunos fotogramas no sale ninguna flecha?* Son fotogramas I: todo es intra y no hay vectores. En `bbb_20s` hay uno cada 12 fotogramas (medio segundo).
2. *¿Por qué hay flechas largas en el cielo, que no se mueve?* El encoder no busca el movimiento real, sino el bloque de referencia que da menos coste (residuo más bits del vector). En una zona plana muchos bloques valen lo mismo y puede escoger uno lejano. Los vectores son una decisión de compresión, no de física.
3. *¿La rejilla que se ve es la partición real?* Es la rejilla de macroblocks que da el decoder (16x16), no una dibujada a mano con `drawgrid`. Pero no enseña si un macroblock se dividió en 16x8, 8x8 o 4x4, porque FFmpeg no exporta ese dato. En BBB hay un vector por macroblock (unos 239 por fotograma P para 240 macroblocks), así que el encoder usó casi siempre 16x16.

*Fin del turno · 735 s · 82 pasos · success*

