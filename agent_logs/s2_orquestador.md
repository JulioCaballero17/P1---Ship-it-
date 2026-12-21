# S2 – Orquestador (ejercicios 3 a 9)

**🔧 Bash**

```text
$ cat "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/S2 prompts/s2/ORQUESTADOR.md"; ls "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/S2 prompts/s2/"
```

<details><summary>resultado</summary>

```text
# Orquestador del S2 (ejercicios 3 a 9)

Eres el **orquestador**: haces de Julio. Julio no está delante y **no va a contestar nada** hasta que vuelva, así que no le hagas preguntas ni te pares a esperar: decide tú con las reglas de este archivo. Tu trabajo es lanzar, uno por uno, a un **agente trabajador** (otra sesión de Claude Code, con `claude -p`) para cada ejercicio, revisar lo que hace como lo revisaría Julio, devolvérselo si está mal, guardar su log y dejarlo todo commiteado y subido.

Tú **no escribes código** de la API, de los services ni de los tests: eso lo hace siempre el trabajador, para que quede en su log. Tú solo lanzas, revisas, das feedback, generas los logs, rellenas las partes de documentación que se indican aquí y haces commit y push.

## 0. Rutas y comprobaciones iniciales

- Repo (tu directorio de trabajo): `~/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-`
- Carpeta de prompts: `P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"` (ahí están este archivo, `comun_trabajador.md`, `ex3_prompt.md` … `ex9_prompt.md` y `log_to_md.py`).
- Logs crudos: `media/agent_raw/` (dentro de `media/`, ignorada por git).
- Estado: `"$P/ESTADO.md"`. **Léelo al empezar**: si ya hay ejercicios marcados como hechos, continúa desde el primero que no lo esté.

Comprueba antes de empezar (y arregla sin preguntar si se puede):

1. Rama `Julio-Caballero` y `git status` limpio (salvo `.coverage`). Si no, para y explícalo en `ESTADO.md`.
2. Existen `media/bbb.mp4` y `media/bbb_20s.mp4`.
3. Docker está en marcha (`docker info`). Si no: `open -a Docker`, espera (`sleep 20` y reintenta, hasta 3 minutos).
4. `python -m pytest -q` y `flake8 app services tests` pasan antes de empezar.
5. `mkdir -p media/agent_raw`.

## 1. Bucle: para cada ejercicio N = 3, 4, 5, 6, 7, 8, 9 (en este orden)

Dependencias: el 6 necesita el 4 y el 5; el 9 necesita el 4. Si uno del que depende otro ha quedado roto, salta los que dependen y anótalo.

### 1.1 Lanzar al trabajador

```bash
N=3                                    # el que toque
P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"
… (76 líneas más)
```

</details>

**🔧 Bash**

```text
$ P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"; cat "$P/ESTADO.md"; echo ----; cat "$P/comun_trabajador.md"; echo ----; wc -l "$P"/ex*_prompt.md; head -50 "$P/log_to_md.py"
```

<details><summary>resultado</summary>

```text
# Estado del S2 (lo actualiza el orquestador)

| Ej. | Estado | Commits | Notas |
|---|---|---|---|
| 1 | ✅ hecho a mano con Julio | | |
| 2 | ✅ hecho a mano con Julio | | |
| 3 | pendiente | | |
| 4 | pendiente | | |
| 5 | pendiente | | |
| 6 | pendiente | | |
| 7 | pendiente | | |
| 8 | pendiente | | |
| 9 | pendiente | | |
| 10 | lo hace Julio (otra IA) | | |
----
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
… (80 líneas más)
```

</details>

**🔧 Bash**

```text
$ P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"; for n in 3 4 5 6 7 8 9; do echo "==== $n"; cat "$P/ex${n}_prompt.md"; done
```

<details><summary>resultado</summary>

```text
==== 3
# Ejercicio 3 – Chroma subsampling de un vídeo

> **Chroma subsampling.** Create an endpoint to change the chroma subsampling of a video. Compare file sizes: 4:4:4 vs 4:2:2 vs 4:2:0.
> Deliver: endpoint + prompt + size comparison

## Qué quiero

- `POST /video/chroma` en `app/routers/video.py`, service nuevo `services/video_chroma.py`. Entrada: el vídeo y `mode`, reutilizando el enum `ChromaMode` de `app/schemas.py` (`4:4:4`, `4:2:2`, `4:2:0`). Salida: MP4 con vídeo H.264 (`libx264`) en `yuv444p` / `yuv422p` / `yuv420p` y el audio en AAC si hay. **Mismo encoder y mismos ajustes en los tres modos** (solo cambia `-pix_fmt`), para que la comparación sea justa. Errores como en `/video/resize` (400 / 422 / 500).
- Nota: `yuv444p` y `yuv422p` usan los perfiles High 4:4:4 Predictive y High 4:2:2 de H.264; muchos navegadores no los reproducen. Es normal; explícalo.
- **Comparación de tamaños** (en `S2_RESULTS.md`, sección Ejercicio 3), con `media/bbb_20s.mp4`:
  1. Tamaño del MP4 que devuelve el endpoint en cada modo (y su bitrate).
  2. Tamaño de 1 segundo de vídeo **sin comprimir** en cada formato (`-f rawvideo -pix_fmt ...`), y bytes por píxel teóricos (3 / 2 / 1,5).
  3. Una tabla con las dos cosas y un comentario breve: por qué los crudos van 3 : 2 : 1,5 y por qué en H.264 la diferencia es mucho menor (y por qué el 4:4:4 de BBB no recupera color: el original ya era 4:2:0).
  4. Comprueba con `ffprobe` el `pix_fmt` y el `profile` de cada salida.
- Prueba visual: guarda en `screenshots/s2/ex3_chroma_<modo>.png` un fotograma de cada salida (el mismo instante), y míralos.
- Tests del service y del endpoint, como en el ex2.

Log: `agent_logs/ex3_chroma.md`.
==== 4
# Ejercicio 4 – Información de un vídeo (y resolver ffprobe)

> **Video info.** Create an endpoint that reads a video and returns at least 5 relevant data. Use ffprobe with JSON output: codec, profile/level, bitrate, fps, pix_fmt, duration…
> Deliver: endpoint + an example JSON response

## Primero: el punto abierto de `ffprobe` (decidido)

La imagen de la API no tiene ffprobe y el worker solo ejecuta `ffmpeg`. Solución decidida:

- En `services/ffmpeg_runner.py`, nueva función `run_ffprobe(args, *, context="") -> str` que devuelve el **stdout** de ffprobe. Mismas validaciones que `run_ffmpeg` (lista de `str`, sin saltos de línea).
… (112 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; git branch --show-current; git status --short; ls -la media/; docker info >/dev/null 2>&1 && echo DOCKER_OK || echo DOCKER_NO; which claude; claude --version; mkdir -p media/agent_raw
```

<details><summary>resultado</summary>

```text
Julio-Caballero
?? .coverage
total 139808
drwxr-xr-x@  8 juliocaballerocarrion  staff       256 Dec 21 16:25 .
drwxr-xr-x@ 31 juliocaballerocarrion  staff       992 Dec 21 16:25 ..
-rw-r--r--@  1 juliocaballerocarrion  staff         0 Dec 20 21:12 .gitkeep
-rw-r--r--@  1 juliocaballerocarrion  staff  64657027 Jun  7  2008 bbb.mp4
-rw-r--r--@  1 juliocaballerocarrion  staff   2054511 Dec 21 16:20 bbb_20s.mp4
-rw-r--r--@  1 juliocaballerocarrion  staff    451846 Dec 21 16:25 bbb_20s_160x90.mp4
-rw-r--r--@  1 juliocaballerocarrion  staff   1459801 Dec 21 16:25 bbb_20s_640x360.mp4
-rw-r--r--@  1 juliocaballerocarrion  staff   2242078 Dec 21 16:25 bbb_20s_960x540.mp4
DOCKER_OK
/opt/homebrew/bin/claude
2.1.352 (Claude Code)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; source .venv/bin/activate && python -m pytest -q 2>&1 | tail -5; flake8 app services tests && echo FLAKE_OK
```

<details><summary>resultado</summary>

```text
services/zigzag.py             31      0   100%
---------------------------------------------------------
TOTAL                         735      5    99%
Required test coverage of 70% reached. Total coverage: 99.32%
357 passed, 1 skipped in 6.59s
FLAKE_OK
```

</details>

⏺ Comprobaciones iniciales OK (rama, git limpio, vídeos, Docker, 357 tests, flake8). Lanzo el trabajador del ejercicio 3.

**🔧 Bash**

```text
$ S=/private/tmp/claude-501/s/452707220275/scratchpad; mkdir -p $S; cat > $S/launch.sh <<'EOF'
#!/bin/bash
# uso: launch.sh N   (lanza el trabajador inicial)
set -u
cd "$HOME/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"
N=$1
P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"
cat "$P/comun_trabajador.md" "$P/ex${N}_prompt.md" > "media/agent_raw/prompt_ex${N}.md"
SID=$(uuidgen | tr 'A-Z' 'a-z'); echo "$SID" > "media/agent_raw/ex${N}.sid"
RAW="media/agent_raw/ex${N}.jsonl"
git rev-parse HEAD > "media/agent_raw/ex${N}.start"
python3 -c 'import json,sys; print(json.dumps({"type":"orchestrator_prompt","text":open(sys.argv[1]).read()}))' "media/agent_raw/prompt_ex${N}.md" >> "$RAW"
claude -p "$(cat "media/agent_raw/prompt_ex${N}.md")" \
  --session-id "$SID" --permission-mode auto \
  --disallowedTools "Bash(git push*)" "Bash(git switch*)" "Bash(git checkout*)" "Bash(git reset*)" "Bash(git rebase*)" \
  --output-format stream-json --verbose >> "$RAW" 2>> "media/agent_raw/ex${N}.err"
echo "EXIT $?"
EOF
cat > $S/resume.sh <<'EOF'
#!/bin/bash
# uso: resume.sh N archivo_mensaje
set -u
cd "$HOME/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"
N=$1; MSG="$(cat "$2")"
RAW="media/agent_raw/ex${N}.jsonl"
python3 -c 'import json,sys; print(json.dumps({"type":"orchestrator_prompt","text":sys.argv[1]}))' "$MSG" >> "$RAW"
claude -p "$MSG" --resume "$(cat media/agent_raw/ex${N}.sid)" --permission-mode auto \
  --disallowedTools "Bash(git push*)" "Bash(git switch*)" "Bash(git checkout*)" "Bash(git reset*)" "Bash(git rebase*)" \
  --output-format stream-json --verbose >> "$RAW" 2>> "media/agent_raw/ex${N}.err"
echo "EXIT $?"
EOF
chmod +x $S/*.sh; echo ok
```

<details><summary>resultado</summary>

```text
ok
```

</details>

**🔧 Bash**

```text
$ /private/tmp/claude-501/s/452707220275/scratchpad/launch.sh 3
```

<details><summary>resultado</summary>

```text
Command running in background with ID: bqwt80lb9. Output is being written to: /private/tmp/claude-501/-Users-juliocaballerocarrion-Desktop-Uni-Audio-Coding-P1-Ship-it-P1---Ship-it-/2b69b3d9-2c97-4cee-bb1b-57406b8c5eaa/tasks/bqwt80lb9.output. You will be notified when it completes — do not poll that file or sleep while waiting. Read the file only if the user asks for progress, or if you need a line it prints before you can go on, such as a server's ready line or port.
```

</details>

**🔧 Bash**

```text
$ sleep 60; cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; wc -l media/agent_raw/ex3.jsonl; cat media/agent_raw/ex3.err | head; tail -c 600 media/agent_raw/ex3.jsonl
```

<details><summary>resultado</summary>

```text
      44 media/agent_raw/ex3.jsonl
_reason":null,"stop_sequence":null,"stop_details":null,"usage":{"input_tokens":2,"cache_creation_input_tokens":3535,"cache_read_input_tokens":68124,"cache_creation":{"ephemeral_5m_input_tokens":0,"ephemeral_1h_input_tokens":3535},"output_tokens":6,"service_tier":"standard","inference_geo":"global","speed":"standard"},"input_transformations":[],"diagnostics":null,"context_management":null},"parent_tool_use_id":null,"session_id":"fdc2c6b6-e9d4-48e5-bb55-865adf8b9208","uuid":"c32d1d57-c045-43e2-bf55-736c6c938c58","timestamp":"2026-12-21T15:55:52.573Z","request_id":"req_011CiF9HpxkMQJGpmYZFjZ11"}
```

</details>

⏺ Trabajador del ej. 3 en marcha. Mientras, marco el estado.

**🔧 Bash**

```text
$ P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"; sed -i '' 's/^| 3 | pendiente | | |$/| 3 | en curso (orquestador) | | SID fdc2c6b6-e9d4-48e5-bb55-865adf8b9208 |/' "$P/ESTADO.md"; grep '^| 3' "$P/ESTADO.md"
```

<details><summary>resultado</summary>

```text
| 3 | en curso (orquestador) | | SID fdc2c6b6-e9d4-48e5-bb55-865adf8b9208 |
```

</details>

⏺ El trabajador del ejercicio 3 está en marcha en segundo plano (SID `fdc2c6b6-e9d4-48e5-bb55-865adf8b9208`). Cuando termine, el sistema me avisa y sigo con la revisión.

⏺ Sigo: espero al trabajador del ej. 3 en primer plano.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; for i in $(seq 1 6); do grep -q '"type":"result"' media/agent_raw/ex3.jsonl && break; sleep 90; done; wc -l media/agent_raw/ex3.jsonl; grep -c '"type":"result"' media/agent_raw/ex3.jsonl; git log --oneline -5
```

<details><summary>resultado</summary>

```text
     235 media/agent_raw/ex3.jsonl
1
4ea946c docs: add S2 ex3 section to PROMPTS.md
4548f7d docs: add ex3 chroma size comparison and frames
14c8498 docs: add POST /video/chroma to README
7b71cb2 test: add video chroma service and endpoint tests
4c1e05c feat(api): add POST /video/chroma
```

</details>

⏺ Trabajador 3 terminado. Reviso.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; grep '"type":"result"' media/agent_raw/ex3.jsonl | python3 -c 'import json,sys; d=json.loads(sys.stdin.read()); print(d.get("subtype"), d.get("is_error"), d.get("duration_ms")); print(d.get("result","")[:2500])'; git log --oneline $(cat media/agent_raw/ex3.start)..HEAD; git status --short; git ls-files | grep -iE '\.(mp4|mkv|mov|avi|webm|aac|mp3|ac3|wav|yuv)$'
```

<details><summary>resultado</summary>

```text
success False 396813
## 1. Qué he hecho

He añadido `POST /video/chroma`. Recibe un vídeo y un `mode` (`4:4:4`, `4:2:2` o `4:2:0`, del enum `ChromaMode`) y devuelve un MP4 con vídeo H.264 en `yuv444p`, `yuv422p` o `yuv420p`, y el audio en AAC si lo hay. El comando es el mismo en los tres modos, salvo `-pix_fmt`.

**Verificación:**
- **En local:** 391 tests pasan y 1 se salta (el de siempre), cobertura 99,34 %. flake8 no da errores.
- **Con `media/bbb_20s.mp4`:** los tres modos dan 200. Los errores salen bien: 422 con un modo no válido, 400 con un archivo que no es vídeo y 413 con BBB entero.
- **En Docker:** los mismos `curl` dan lo mismo y los logs del worker muestran que lo ha hecho él. `docker compose run --rm api pytest` da 358 pasados y 34 saltados (los que llaman a ffmpeg directamente en el contenedor de la API, que no lo tiene). He parado uvicorn y he hecho `docker compose down`.
- **Visual:** he guardado el fotograma de t = 10 s de cada salida en `screenshots/s2/ex3_chroma_{444,422,420}.png` y los he mirado: los tres se ven iguales.

**Commits** (en `Julio-Caballero`, sin push):
- `feat(services): add video chroma subsampling with libx264`: `services/video_chroma.py`. Reutiliza la tabla `PIX_FMTS` de `services/chroma.py`.
- `feat(api): add POST /video/chroma`: además del endpoint, he sacado el flujo que comparte con `/video/resize` (leer, comprobar, procesar, errores) a una función `_procesar_video`. Los tests del ex2 pasan sin cambios.
- `test: add video chroma service and endpoint tests`: 15 tests del service y 19 del endpoint, y un helper `bytes_por_pixel`.
- `docs: add POST /video/chroma to README`
- `docs: add ex3 chroma size comparison and frames`: `S2_RESULTS.md` (nuevo) y las 3 capturas.
- `docs: add S2 ex3 section to PROMPTS.md`: la sección «Qué tuve que arreglar a mano» queda vacía para ti.

**Resultados (local, solo la pista de vídeo):**

| Modo | Crudo, 1 s | MP4 del endpoint | Perfil H.264 |
|---|---|---|---|
| 4:4:4 | 4 147 200 B (3 bytes/píxel) | 169,2 kb/s (757 895 B en total) | High 4:4:4 Predictive |
| 4:2:2 | 2 764 800 B (2 bytes/píxel) | 194,6 kb/s (821 427 B) | High 4:2:2 |
| 4:2:0 | 2 073 600 B (1,5 bytes/píxel) | 175,2 kb/s (772 912 B) | High |

## 2. Lo que queda abierto

- **En H.264 el 4:4:4 ocupa menos que el 4:2:0.** No es un fallo. libx264 sube 6 puntos el QP del croma cuando el vídeo es 4:4:4: el offset del croma pasa a +4, frente a −2 en 4:2:0 y 4:2:2. Lo he leído en las opciones que x264 guarda dentro del archivo. El enunciado pide que s
… (11 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; source .venv/bin/activate; python -m pytest -q 2>&1 | tail -2; flake8 app services tests && echo FLAKE_OK; grep -n '^## \|^### ' PROMPTS.md | tail -12; grep -n -A3 'Qué tuve que arreglar a mano' PROMPTS.md | tail -5; grep -n '^## \|^### ' S2_RESULTS.md
```

<details><summary>resultado</summary>

```text
Required test coverage of 70% reached. Total coverage: 99.34%
391 passed, 1 skipped in 8.15s
FLAKE_OK
2359:## 7. Si algo no está claro
2364:### Log del agente
2368:### Qué hizo la IA
2392:### Qué tuve que arreglar a mano
2408:### Cómo lo he verificado
2499:## Ejercicio 3 – Chroma subsampling
2501:### Prompt
2505:### Log del agente
2509:### Qué hizo la IA
2532:### Decisiones
2561:### Qué tuve que arreglar a mano
2563:### Cómo lo he verificado
--
2561:### Qué tuve que arreglar a mano
2562-
2563-### Cómo lo he verificado
2564-
3:## Ejercicio 3 – Chroma subsampling
17:### 1. MP4 que devuelve el endpoint (en local, Mac)
33:### 2. ffprobe de cada salida
49:### 3. Un segundo SIN comprimir
63:### 4. Tabla resumen
94:### Comentario
134:### Prueba visual
```

</details>

⏺ Ahora la prueba real en Docker.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; lsof -ti :8000 | head; docker compose up --build -d 2>&1 | tail -3; for i in $(seq 1 30); do curl -sf localhost:8000/health >/dev/null && break; sleep 2; done; for m in 4:4:4 4:2:0; do f=media/orq_ex3_${m//:/}.mp4; curl -s -o $f -w "$m %{http_code} %{size_download}\n" -F "file=@media/bbb_20s.mp4" -F "mode=$m" localhost:8000/video/chroma; ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,profile,pix_fmt,width,height -of csv=p=0 $f; done; ffmpeg -v error -y -ss 12 -i media/orq_ex3_444.mp4 -frames:v 1 media/orq_ex3_444.png; docker compose logs ffmpeg | tail -3; docker compose down 2>&1 | tail -1
```

<details><summary>resultado</summary>

```text
 Container practice1-ffmpeg-1 Started 
 Container practice1-api-1 Starting 
 Container practice1-api-1 Started 
4:4:4 200 761439
h264,High 4:4:4 Predictive,320,180,yuv444p
4:2:0 200 773134
h264,High,320,180,yuv420p
ffmpeg-1  | 2026-12-21T16:02:43Z [worker] ccb92f72dc484b2a8b10f3679002e949 termina código=0
ffmpeg-1  | 2026-12-21T16:02:44Z [worker] 38bb519b68754c5291502ada83afa1b5 empieza (18 argumentos)
ffmpeg-1  | 2026-12-21T16:02:46Z [worker] 38bb519b68754c5291502ada83afa1b5 termina código=0
 Network practice1_default Removed
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/orq_ex3_444.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

⏺ Todo correcto. Cierro el ejercicio 3: log, prompt literal, revisión, commit y push. Preparo un script reutilizable.

**🔧 Bash**

```text
$ S=/private/tmp/claude-501/s/452707220275/scratchpad; cat > $S/docs.py <<'EOF'
"""uso: docs.py N revision.md [correcciones.txt]
Sustituye <!-- PROMPT_EXN --> por el prompt literal y añade la revisión
del orquestador antes de 'Qué tuve que arreglar a mano' de la sección N."""
import re, sys, pathlib
n = sys.argv[1]
rev = pathlib.Path(sys.argv[2]).read_text().strip()
corr = pathlib.Path(sys.argv[3]).read_text().strip() if len(sys.argv) > 3 else ""
p = pathlib.Path("PROMPTS.md")
t = p.read_text()
marca = f"<!-- PROMPT_EX{n} -->"
assert t.count(marca) == 1, "marca"
prompt = pathlib.Path(f"media/agent_raw/prompt_ex{n}.md").read_text().rstrip()
bloque = "~~~~markdown\n" + prompt + "\n~~~~"
if corr:
    bloque += "\n\n#### Mensajes de corrección del orquestador\n\n" + corr
t = t.replace(marca, bloque)
i = t.index(f"## Ejercicio {n} ")
j = t.index("### Qué tuve que arreglar a mano", i)
t = t[:j] + "### Revisión del orquestador\n\n" + rev + "\n\n" + t[j:]
p.write_text(t)
print("ok")
EOF
grep -c 'PROMPT_EX3' "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/PROMPTS.md"; sed -n 2499,2510p "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/PROMPTS.md"
```

<details><summary>resultado</summary>

```text
1
## Ejercicio 3 – Chroma subsampling

### Prompt

<!-- PROMPT_EX3 -->

### Log del agente

[agent_logs/ex3_chroma.md](agent_logs/ex3_chroma.md)

### Qué hizo la IA
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; S=/private/tmp/claude-501/s/452707220275/scratchpad; P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"
cat > $S/rev3.md <<'EOF'
He revisado el trabajo del agente trabajador sin fiarme de su resumen:

- **Commits** (`git log 0af06f9..HEAD`): 6 commits pequeños en `Julio-Caballero` con el formato de `CLAUDE.md` (`feat(services)`, `feat(api)`, `test`, `docs` ×3). Correcto.
- **Git**: `git status` limpio salvo `.coverage`; `git ls-files | grep -iE '\.(mp4|...|yuv)$'` solo da los cuatro `.yuv` de `s1/`. No se ha subido ningún vídeo.
- **Tests y estilo**: `python -m pytest -q` → `391 passed, 1 skipped`, cobertura 99,34 %; `flake8 app services tests` sin errores.
- **Docker con BBB**: `docker compose up --build -d` y `curl -F file=@media/bbb_20s.mp4 -F mode=...  localhost:8000/video/chroma`:
  - `4:4:4` → `200`, 761 439 B, `ffprobe`: `h264, High 4:4:4 Predictive, 320x180, yuv444p`.
  - `4:2:0` → `200`, 773 134 B, `ffprobe`: `h264, High, 320x180, yuv420p`.
  - `docker compose logs ffmpeg` muestra los trabajos del worker con `código=0`. Después, `docker compose down`.
- **Prueba visual**: he extraído el fotograma de t = 12 s de la salida 4:4:4 y lo he mirado: se ve BBB normal, con colores correctos.
- **Documentación**: `S2_RESULTS.md` tiene la sección del Ejercicio 3 (tamaños, ffprobe, crudos, tabla, comentario, capturas). `PROMPTS.md` tiene las subsecciones en el orden pedido, con *Qué tuve que arreglar a mano* vacío.

**Qué le he devuelto:** nada; no ha hecho falta ninguna ronda de corrección.

**Pendiente o dudoso (para Julio):**

- El 4:4:4 sale **más pequeño** que el 4:2:0 en H.264. El trabajador lo explica por el offset de QP de croma que libx264 aplica en 4:4:4 (`chroma_qp_offset`); conviene que lo entiendas bien porque contradice la intuición y el profe puede preguntarlo.
- El trabajador ha refactorizado `/video/resize` (ex2) para compartir el flujo en una función `_procesar_video`. Los tests del ex2 siguen pasando, pero es un cambio en código de un ejercicio anterior que no pedía el enunciado.
- `docker compose run --rm api pytest` da 34 tests saltados (los que llaman a ffmpeg directamente desde el contenedor de la API, que no lo tiene). Es lo esperado.
EOF
python3 "$P/log_to_md.py" media/agent_raw/ex3.jsonl agent_logs/ex3_chroma.md "S2 – Ejercicio 3: Chroma subsampling (trabajador)" && python3 $S/docs.py 3 $S/rev3.md && git add agent_logs/ex3_chroma.md PROMPTS.md && git commit -q -m "docs: add ex3 agent log and orchestrator review

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q origin Julio-Caballero 2>&1 | tail -2; git log --oneline -1; wc -l agent_logs/ex3_chroma.md
```

<details><summary>resultado</summary>

```text
ok
0803b88 docs: add ex3 agent log and orchestrator review
    1782 agent_logs/ex3_chroma.md
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; git status -sb | head -1; P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"; sed -i '' "s/^| 3 | en curso.*$/| 3 | ✅ hecho ($(date +%H:%M)) | 8abd13b..0803b88 (7) | SID fdc2c6b6-e9d4-48e5-bb55-865adf8b9208; sin correcciones; push OK |/" "$P/ESTADO.md"; grep '^| 3' "$P/ESTADO.md"
```

<details><summary>resultado</summary>

```text
## Julio-Caballero...origin/Julio-Caballero
| 3 | ✅ hecho (17:03) | 8abd13b..0803b88 (7) | SID fdc2c6b6-e9d4-48e5-bb55-865adf8b9208; sin correcciones; push OK |
```

</details>

⏺ Ej. 3 cerrado y subido. Lanzo el ejercicio 4 y espero en primer plano.

**🔧 Bash**

```text
$ /private/tmp/claude-501/s/452707220275/scratchpad/launch.sh 4
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; sleep 5; P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"; sed -i '' "s/^| 4 | pendiente | | |$/| 4 | en curso | | SID $(cat media/agent_raw/ex4.sid) |/" "$P/ESTADO.md"; for i in $(seq 1 6); do grep -q '"type":"result"' media/agent_raw/ex4.jsonl && break; sleep 90; done; wc -l media/agent_raw/ex4.jsonl; grep -c '"type":"result"' media/agent_raw/ex4.jsonl; git log --oneline -4
```

<details><summary>resultado</summary>

```text
Command running in background with ID: bbj4twrld. Output is being written to: /private/tmp/claude-501/-Users-juliocaballerocarrion-Desktop-Uni-Audio-Coding-P1-Ship-it-P1---Ship-it-/2b69b3d9-2c97-4cee-bb1b-57406b8c5eaa/tasks/bbj4twrld.output. You will be notified when it completes — do not poll that file or sleep while waiting. Read the file only if the user asks for progress, or if you need a line it prints before you can go on, such as a server's ready line or port.
```

</details>

<details><summary>resultado</summary>

```text
     249 media/agent_raw/ex4.jsonl
1
f8b7570 docs: fix ex4 test count in PROMPTS.md
6377b7d docs: add S2 ex4 section to PROMPTS.md
0ebe035 docs: add ex4 video info example JSON and field notes
507109d docs: add POST /video/info to README and .probe jobs to compose notes
[This command modified 1 file you've previously read: CLAUDE.md. Call Read before editing.]
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; source .venv/bin/activate; grep '"type":"result"' media/agent_raw/ex4.jsonl | python3 -c 'import json,sys; d=json.loads(sys.stdin.read()); print(d.get("subtype"), d.get("is_error")); r=d.get("result",""); i=r.find("## 2"); print(r[i:i+1500])'; git log --oneline $(cat media/agent_raw/ex4.start)..HEAD; git status --short; git ls-files | grep -iE '\.(mp4|mkv|mov|avi|webm|aac|mp3|ac3|wav)$'; python -m pytest -q 2>&1 | tail -1; flake8 app services tests && echo FLAKE_OK; grep -n 'PROMPT_EX4' PROMPTS.md; awk '/^## Ejercicio 4/,0' PROMPTS.md | grep -n '^###' ; awk '/^## Ejercicio 4/,0' PROMPTS.md | grep -A2 'arreglar a mano'; cat ffmpeg/worker.sh | head -80
```

<details><summary>resultado</summary>

```text
success False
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
- **`
f8b7570 docs: fix ex4 test count in PROMPTS.md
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
436 passed, 1 skipped in 8.94s
… (248 líneas más)
```

</details>

⏺ Tests y flake8 OK (436 passed). Prueba en Docker de `/video/info` (usa el `.probe` del worker).

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; docker compose up --build -d 2>&1 | tail -1; for i in $(seq 1 30); do curl -sf localhost:8000/health >/dev/null && break; sleep 2; done; curl -s -o media/orq_ex4.json -w "%{http_code}\n" -F "file=@media/bbb_20s.mp4" localhost:8000/video/info; python3 -m json.tool media/orq_ex4.json | head -45; printf 'no soy video' > media/orq_bad.txt; curl -s -w " %{http_code}\n" -F "file=@media/orq_bad.txt" localhost:8000/video/info; docker compose logs ffmpeg | tail -3; ls /dev/null; docker compose down 2>&1 | tail -1
```

<details><summary>resultado</summary>

```text
 Container practice1-api-1 Started 
200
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
… (7 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; grep -n '^## ' S2_RESULTS.md; awk '/^## Ejercicio 4/,0' PROMPTS.md | grep '^###' | head -8; git show --stat beb1ef1 | tail -4; ls media/ | grep -i probe; ls /data 2>/dev/null
```

<details><summary>resultado</summary>

```text
Exit code 1
3:## Ejercicio 3 – Chroma subsampling
146:## Ejercicio 4 – Información de un vídeo
### Prompt
### 3.1. Estructura
### 3.2. `POST /color/rgb-to-yuv`
### 3.3. `POST /image/resize`
### 3.4. `POST /image/chroma`
### 3.5. `POST /jpeg/encode`
### 3.6. Errores
### 3.7. Dependencias y dónde corre ffmpeg
    Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>

 ffmpeg/worker.sh | 53 +++++++++++++++++++++++++++++++++++++++++------------
 1 file changed, 41 insertions(+), 12 deletions(-)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; grep -n '^## Ejercicio\|^# ' PROMPTS.md | tail -8; sed -n '2720,2800p' PROMPTS.md | grep -n '^###' ; grep -n -A2 '^### Qué tuve' PROMPTS.md | tail -3
```

<details><summary>resultado</summary>

```text
2650:# --- En local (uvicorn, ffmpeg del Mac) ---
2691:# --- En Docker (docker compose up --build -d) ---
2722:## Ejercicio 4 – Información de un vídeo
2807:# Worker real en el Mac contra una cola temporal (FFMPEG_JOBS_DIR=$T/jobs
2808:# sh ffmpeg/worker.sh) y run_ffprobe/run_ffmpeg con FFMPEG_MODE=volume:
2830:# --- En local (uvicorn, ffmpeg/ffprobe del Mac) ---
2850:# --- En Docker (docker compose up --build -d) ---
2874:# ffmpeg sigue funcionando con el worker nuevo:
5:### Prompt
9:### Log del agente
13:### Qué hizo la IA
43:### Decisiones
76:### Qué tuve que arreglar a mano
78:### Cómo lo he verificado
2795:### Qué tuve que arreglar a mano
2796-
2797-### Cómo lo he verificado
```

</details>

⏺ Compruebo que la revisión del ej. 3 quedó en la sección correcta (mi script buscaba la primera aparición de "## Ejercicio 3").

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; grep -n '^## Ejercicio 3 \|^### Revisión del orquestador\|^# S2' PROMPTS.md
```

<details><summary>resultado</summary>

```text
360:## Ejercicio 3 – Migrar el S1
532:## Ejercicio 3 – Migrar el S1
540:### Revisión del orquestador
2098:# S2 – MPEG-4 Lab
2322:# S2 "MPEG-4 Lab" – Ejercicio 2: cambiar la resolución de un vídeo
2521:## Ejercicio 3 – Chroma subsampling
2526:# S2 "MPEG-4 Lab" – instrucciones comunes (léelas antes del ejercicio)
```

</details>

⏺ Error mío: la revisión del ej. 3 cayó en la sección de la P1. La muevo a la sección del S2 y corrijo el script para buscar solo después de `# S2 – MPEG-4 Lab`.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; S=/private/tmp/claude-501/s/452707220275/scratchpad; python3 - <<'EOF'
import pathlib
p = pathlib.Path("PROMPTS.md"); t = p.read_text()
rev = pathlib.Path("/private/tmp/claude-501/s/452707220275/scratchpad/rev3.md").read_text().strip()
bloque = "### Revisión del orquestador\n\n" + rev + "\n\n"
assert t.count(bloque) == 1
t = t.replace(bloque, "")
s2 = t.index("# S2 – MPEG-4 Lab")
i = t.index("## Ejercicio 3 – Chroma subsampling", s2)
j = t.index("### Qué tuve que arreglar a mano", i)
t = t[:j] + bloque + t[j:]
p.write_text(t)
EOF
sed -i '' 's/^i = t.index(f"## Ejercicio {n} ")$/s2 = t.index("# S2 – MPEG-4 Lab"); i = t.index(f"## Ejercicio {n} ", t.index("<!-- PROMPT_EX", s2) if marca in t else s2)/' $S/docs.py; grep -n 'i = t.index' $S/docs.py; git diff --stat; grep -n '^### Revisión del orquestador\|^## Ejercicio 3' PROMPTS.md
```

<details><summary>resultado</summary>

```text
17:s2 = t.index("# S2 – MPEG-4 Lab"); i = t.index(f"## Ejercicio {n} ", t.index("<!-- PROMPT_EX", s2) if marca in t else s2)
 PROMPTS.md | 46 +++++++++++++++++++++++-----------------------
 1 file changed, 23 insertions(+), 23 deletions(-)
360:## Ejercicio 3 – Migrar el S1
532:## Ejercicio 3 – Migrar el S1
2499:## Ejercicio 3 – Chroma subsampling
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; S=/private/tmp/claude-501/s/452707220275/scratchpad; grep -n 'Revisión del orquestador' PROMPTS.md; sed -i '' '17s/.*/i = t.rindex(f"## Ejercicio {n} ")/' $S/docs.py; sed -n 15,19p $S/docs.py
```

<details><summary>resultado</summary>

```text
2534:  - `### Revisión del orquestador
    bloque += "\n\n#### Mensajes de corrección del orquestador\n\n" + corr
t = t.replace(marca, bloque)
i = t.rindex(f"## Ejercicio {n} ")
j = t.index("### Qué tuve que arreglar a mano", i)
t = t[:j] + "### Revisión del orquestador\n\n" + rev + "\n\n" + t[j:]
```

</details>

⏺ La inserción cayó dentro del prompt literal (que también contiene ese título). Lo corrijo buscando el título al principio de línea.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; S=/private/tmp/claude-501/s/452707220275/scratchpad; python3 - <<'EOF'
import pathlib
p = pathlib.Path("PROMPTS.md"); t = p.read_text()
rev = pathlib.Path("/private/tmp/claude-501/s/452707220275/scratchpad/rev3.md").read_text().strip()
bloque = "### Revisión del orquestador\n\n" + rev + "\n\n"
assert t.count(bloque) == 1
t = t.replace(bloque, "")
i = t.rindex("## Ejercicio 3 – Chroma subsampling")
j = t.index("\n### Qué tuve que arreglar a mano\n", i) + 1
t = t[:j] + bloque + t[j:]
p.write_text(t)
EOF
sed -i '' '18s/.*/j = t.index("\\n### Qué tuve que arreglar a mano\\n", i) + 1/' $S/docs.py; sed -n 17,19p $S/docs.py; grep -n '^### Revisión del orquestador\|^### Qué tuve que arreglar a mano$\|^## Ejercicio [34] ' PROMPTS.md | tail -6; git diff --stat
```

<details><summary>resultado</summary>

```text
i = t.rindex(f"## Ejercicio {n} ")
j = t.index("\n### Qué tuve que arreglar a mano\n", i) + 1
t = t[:j] + "### Revisión del orquestador\n\n" + rev + "\n\n" + t[j:]
2392:### Qué tuve que arreglar a mano
2499:## Ejercicio 3 – Chroma subsampling
2616:### Revisión del orquestador
2638:### Qué tuve que arreglar a mano
2722:## Ejercicio 4 – Información de un vídeo
2795:### Qué tuve que arreglar a mano
 PROMPTS.md | 44 ++++++++++++++++++++++----------------------
 1 file changed, 22 insertions(+), 22 deletions(-)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; sed -n 2610,2618p PROMPTS.md; git add PROMPTS.md && git commit -q -m "docs: move ex3 orchestrator review to the S2 section

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git log --oneline -1
```

<details><summary>resultado</summary>

```text
  abierto). Hay un test que lo documenta (`test_real_tamano_impar`).
- **Límites**: no se tocan. Con `bbb_20s.mp4` (320x180) el worker tarda
  ~3–4 s por modo, muy lejos de los 30 s.
- **Test de tamaños**: solo se comprueba que 4:2:0 es el más pequeño; el
  orden 4:4:4 vs 4:2:2 no es fijo (ver la decisión del offset).

### Revisión del orquestador

He revisado el trabajo del agente trabajador sin fiarme de su resumen:
533aaa4 docs: move ex3 orchestrator review to the S2 section
```

</details>

⏺ Ahora cierro el ej. 4.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; S=/private/tmp/claude-501/s/452707220275/scratchpad; P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"
cat > $S/rev4.md <<'EOF'
He revisado el trabajo del agente trabajador sin fiarme de su resumen:

- **Commits**: 10 commits pequeños y separados como pedía el enunciado: runner (`feat(services): add run_ffprobe to the ffmpeg runner`), worker (`feat(ffmpeg): run ffprobe jobs in the worker`), doc (`docs: document run_ffprobe in CLAUDE.md`), y después service, endpoint, tests, README, resultados y `PROMPTS.md`.
- **Git**: limpio salvo `.coverage`; ningún vídeo ni audio en git.
- **Tests y estilo**: `python -m pytest -q` → `436 passed, 1 skipped`; `flake8 app services tests` sin errores.
- **Docker con BBB**: `docker compose up --build -d` y `curl -F file=@media/bbb_20s.mp4 localhost:8000/video/info` → `200` con `h264`, `Constrained Baseline`, `level 13`, 320x180, `fps 24.0`, `yuv420p`, 480 fotogramas, y audio `aac` 48000 Hz estéreo. Un archivo de texto → `400` (`El archivo no es un vídeo válido o está corrupto.`). En `docker compose logs ffmpeg` se ven los trabajos `empieza ffprobe (7 argumentos)`: lo ejecuta el worker por la vía nueva `.probe`. Después, `docker compose down`.
- **CLAUDE.md**: el punto abierto de ffprobe queda como resuelto, con un ejemplo de `run_ffprobe`.
- **Documentación**: `S2_RESULTS.md` tiene el JSON real y la explicación de cada campo; `PROMPTS.md` tiene las subsecciones en orden, con *Qué tuve que arreglar a mano* vacío.

**Qué le he devuelto:** nada; no ha hecho falta ninguna ronda de corrección.

**Pendiente o dudoso (para Julio):**

- El trabajador ha cambiado el texto del 500 de **todos** los endpoints `/video/*` cuando falta el programa ("ffmpeg/ffprobe no está instalado…"). Toca un poco el ex2 y el ex3.
- Un archivo sin pista de vídeo (p. ej. un WAV) da 400; el enunciado no lo decía (está en *Decisiones*).
- `level` se devuelve como el entero de ffprobe (`13` = nivel 1.3), no como texto.
- Error mío (orquestador) al cerrar el ex3: la revisión del ex3 se insertó primero en la sección del ejercicio 3 de la P1; lo corregí en un commit aparte (`docs: move ex3 orchestrator review to the S2 section`).
EOF
python3 "$P/log_to_md.py" media/agent_raw/ex4.jsonl agent_logs/ex4_info.md "S2 – Ejercicio 4: Información de un vídeo (trabajador)" && python3 $S/docs.py 4 $S/rev4.md && grep -n '^### Revisión del orquestador\|^## Ejercicio 4 \|^### Qué tuve que arreglar a mano$' PROMPTS.md | tail -4 && git add agent_logs/ex4_info.md PROMPTS.md && git commit -q -m "docs: add ex4 agent log and orchestrator review

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q origin Julio-Caballero 2>&1 | tail -2; git status -sb | head -1; git log --oneline -1
sed -i '' "s/^| 4 | en curso.*$/| 4 | ✅ hecho ($(date +%H:%M)) | 8e71e16..$(git rev-parse --short HEAD) (11) | SID $(cat media/agent_raw/ex4.sid); sin correcciones; push OK |/" "$P/ESTADO.md"; sed -i '' "s/^| 3 | ✅ hecho (17:03) | 8abd13b..0803b88 (7) |/| 3 | ✅ hecho (17:03) | 8abd13b..0803b88 (7) + 533aaa4 (arreglo de la revisión) |/" "$P/ESTADO.md"; grep '^| [34]' "$P/ESTADO.md"
```

<details><summary>resultado</summary>

```text
ok
2638:### Qué tuve que arreglar a mano
2722:## Ejercicio 4 – Información de un vídeo
2856:### Revisión del orquestador
2876:### Qué tuve que arreglar a mano
## Julio-Caballero...origin/Julio-Caballero
a5f5dca docs: add ex4 agent log and orchestrator review
| 3 | ✅ hecho (17:03) | 8abd13b..0803b88 (7) + 533aaa4 (arreglo de la revisión) | SID fdc2c6b6-e9d4-48e5-bb55-865adf8b9208; sin correcciones; push OK |
| 4 | ✅ hecho (17:13) | 8e71e16..a5f5dca (11) | SID 49899c91-3657-4537-8d0a-9cfc3d701985; sin correcciones; push OK |
```

</details>

⏺ Ej. 4 cerrado. Lanzo el ej. 5.

**🔧 Bash**

```text
$ /private/tmp/claude-501/s/452707220275/scratchpad/launch.sh 5
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; sleep 5; P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"; sed -i '' "s/^| 5 | pendiente | | |$/| 5 | en curso | | SID $(cat media/agent_raw/ex5.sid) |/" "$P/ESTADO.md"; for i in $(seq 1 6); do grep -q '"type":"result"' media/agent_raw/ex5.jsonl && break; sleep 90; done; wc -l media/agent_raw/ex5.jsonl; grep -c '"type":"result"' media/agent_raw/ex5.jsonl; git log --oneline -3
```

<details><summary>resultado</summary>

```text
Command running in background with ID: bzg84if8w. Output is being written to: /private/tmp/claude-501/-Users-juliocaballerocarrion-Desktop-Uni-Audio-Coding-P1-Ship-it-P1---Ship-it-/2b69b3d9-2c97-4cee-bb1b-57406b8c5eaa/tasks/bzg84if8w.output. You will be notified when it completes — do not poll that file or sleep while waiting. Read the file only if the user asks for progress, or if you need a line it prints before you can go on, such as a server's ready line or port.
```

</details>

<details><summary>resultado</summary>

```text
     188 media/agent_raw/ex5.jsonl
1
a5f5dca docs: add ex4 agent log and orchestrator review
533aaa4 docs: move ex3 orchestrator review to the S2 section
f8b7570 docs: fix ex4 test count in PROMPTS.md
```

</details>

⏺ No hay commits nuevos: miro qué ha pasado.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; grep '"type":"result"' media/agent_raw/ex5.jsonl | python3 -c 'import json,sys; d=json.loads(sys.stdin.read()); print(d.get("subtype"), d.get("is_error"), d.get("duration_ms")); print(d.get("result","")[:2000])'; cat media/agent_raw/ex5.err | tail -5; git status --short
```

<details><summary>resultado</summary>

```text
success True 265862
You've hit your 5-hour limit · resets 6:50pm (Europe/Madrid)
 M app/limites.py
 M app/main.py
 M app/routers/video.py
 M tests/test_limites.py
?? .coverage
?? services/video_container.py
?? tests/test_api_video_container.py
?? tests/test_video_container.py
```

</details>

⏺ El trabajador del ej. 5 se ha quedado sin uso a mitad. Según `ORQUESTADOR.md`, apunto dónde me he quedado y termino.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"; SID=$(cat media/agent_raw/ex5.sid); sed -i '' "s/^| 5 | en curso.*$/| 5 | ⏸ PARADO por límite de uso ($(date +%H:%M)) | ninguno | SID $SID; trabajo a medias SIN commitear (ver abajo) |/" "$P/ESTADO.md"; cat >> "$P/ESTADO.md" <<EOF

## Parada por límite de uso ($(date '+%Y-%m-%d %H:%M'))

- Ejercicio 5, paso 1.1: el trabajador (SID \`$SID\`) se cortó con "You've hit your 5-hour limit · resets 6:50pm (Europe/Madrid)". No llegó a commitear nada.
- Cambios sin commitear en el repo (son del trabajador, no los he tocado): \`app/limites.py\`, \`app/main.py\`, \`app/routers/video.py\`, \`tests/test_limites.py\` (modificados) y \`services/video_container.py\`, \`tests/test_api_video_container.py\`, \`tests/test_video_container.py\` (nuevos).
- Para seguir: retomar al MISMO trabajador con \`--resume $SID\` (sección 1.3, sin contarlo como ronda de corrección), pidiéndole que termine el ejercicio 5 a partir de lo que ya tiene; luego revisar (1.2) y cerrar (1.4). Después, ejercicios 6, 7, 8, 9 y la sección 2.
- Nota: el script de documentación del orquestador insertó al principio la revisión del ex3 en la sección de la P1; ya está corregido (commit 533aaa4).
EOF
tail -12 "$P/ESTADO.md"
```

<details><summary>resultado</summary>

```text
| 6 | pendiente | | |
| 7 | pendiente | | |
| 8 | pendiente | | |
| 9 | pendiente | | |
| 10 | lo hace Julio (otra IA) | | |

## Parada por límite de uso (2026-12-21 17:18)

- Ejercicio 5, paso 1.1: el trabajador (SID `e42c4255-ed3a-4c94-85b6-304c995f429d`) se cortó con "You've hit your 5-hour limit · resets 6:50pm (Europe/Madrid)". No llegó a commitear nada.
- Cambios sin commitear en el repo (son del trabajador, no los he tocado): `app/limites.py`, `app/main.py`, `app/routers/video.py`, `tests/test_limites.py` (modificados) y `services/video_container.py`, `tests/test_api_video_container.py`, `tests/test_video_container.py` (nuevos).
- Para seguir: retomar al MISMO trabajador con `--resume e42c4255-ed3a-4c94-85b6-304c995f429d` (sección 1.3, sin contarlo como ronda de corrección), pidiéndole que termine el ejercicio 5 a partir de lo que ya tiene; luego revisar (1.2) y cerrar (1.4). Después, ejercicios 6, 7, 8, 9 y la sección 2.
- Nota: el script de documentación del orquestador insertó al principio la revisión del ex3 en la sección de la P1; ya está corregido (commit 533aaa4).
```

</details>

⏺ He tenido que parar en el ejercicio 5: se agotó el límite de uso de 5 horas, que se renueva a las 18:50 (hora de Madrid). Los ejercicios 3 y 4 están terminados y subidos a `Julio-Caballero`; del 5 al 9 falta todo.

**Hecho**
- **Ejercicio 3 (chroma):** 6 commits del trabajador, más el log del agente y mi revisión. 391 tests pasan, flake8 sin errores y en Docker con BBB devuelve 200 con `yuv444p` (High 4:4:4 Predictive) y `yuv420p` (High). Miré un fotograma y se ve bien. No hizo falta devolverle nada.
- **Ejercicio 4 (info + ffprobe):** 10 commits del trabajador, con `run_ffprobe`, los trabajos `.probe` en el worker y `CLAUDE.md` actualizado. 436 tests pasan y flake8 sin errores. En Docker `/video/info` devuelve el JSON correcto y un archivo que no es vídeo da 400. Los `docker compose logs ffmpeg` confirman que ffprobe lo ejecutó el worker. Tampoco hizo falta devolverle nada.
- **Un error mío ya corregido:** al cerrar el ejercicio 3, mi script metió la revisión en la sección del ejercicio 3 de la P1. La moví a la del S2 en el commit `533aaa4`.

**A medias: ejercicio 5**
El trabajador se cortó por el mismo límite antes de hacer ningún commit. Su trabajo está en el repo sin commitear:
- **Modificados:** `app/limites.py`, `app/main.py`, `app/routers/video.py` y `tests/test_limites.py`.
- **Nuevos:** `services/video_container.py` y sus dos archivos de tests.

No los he tocado, así que de momento el repo no está limpio.

**Falta**
- Retomar el ejercicio 5 con el mismo trabajador (`--resume e42c4255-ed3a-4c94-85b6-304c995f429d`) para que lo termine, revisarlo y cerrarlo.
- Los ejercicios 6, 7, 8 y 9.
- El cierre: comprobación final, la nota general en `PROMPTS.md`, mi propio log y el resumen final para ti.

Todo esto está apuntado en `ESTADO.md`, en la carpeta de prompts, para seguir desde ahí cuando se renueve el límite.

⏺ Retomo al trabajador del ejercicio 5.

**🔧 Bash**

```text
$ S=/private/tmp/claude-501/s/452707220275/scratchpad; cat > $S/msg5a.txt <<'EOF'
Te cortó el límite de uso a mitad del ejercicio 5; ya se ha renovado. En el repo están tus cambios sin commitear (app/limites.py, app/main.py, app/routers/video.py, tests/test_limites.py, services/video_container.py, tests/test_api_video_container.py, tests/test_video_container.py). Revisa en qué punto estabas y termina el ejercicio 5 completo según el prompt original: commits pequeños, verificación en local y en Docker con media/bbb.mp4 (guarda media/bbb_container.mp4), S2_RESULTS.md, PROMPTS.md y tu mensaje final con las tres partes.
EOF
P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"; sed -i '' 's/^| 5 | ⏸ PARADO.*$/| 5 | en curso (retomado tras el límite) | | SID e42c4255-ed3a-4c94-85b6-304c995f429d |/' "$P/ESTADO.md"; grep -c '"type":"result"' "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/agent_raw/ex5.jsonl"
```

**🔧 Bash**

```text
$ /private/tmp/claude-501/s/452707220275/scratchpad/resume.sh 5 /private/tmp/claude-501/s/452707220275/scratchpad/msg5a.txt
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; for i in $(seq 1 6); do sleep 90; [ "$(grep -c '"type":"result"' media/agent_raw/ex5.jsonl)" -ge 2 ] && break; done; wc -l media/agent_raw/ex5.jsonl; grep -c '"type":"result"' media/agent_raw/ex5.jsonl; git log --oneline -3
```

<details><summary>resultado</summary>

```text
1
```

</details>

<details><summary>resultado</summary>

```text
Command running in background with ID: bjpcrj065. Output is being written to: /private/tmp/claude-501/-Users-juliocaballerocarrion-Desktop-Uni-Audio-Coding-P1-Ship-it-P1---Ship-it-/2b69b3d9-2c97-4cee-bb1b-57406b8c5eaa/tasks/bjpcrj065.output. You will be notified when it completes — do not poll that file or sleep while waiting. Read the file only if the user asks for progress, or if you need a line it prints before you can go on, such as a server's ready line or port.
```

</details>

<details><summary>resultado</summary>

```text
     323 media/agent_raw/ex5.jsonl
2
ba2083c docs: add S2 ex5 section to PROMPTS.md
15c800e docs: add ex5 BBB container results and frame capture
1c4b4a4 fix: avoid repeating the start error message in /video/bbb-container
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; source .venv/bin/activate; tail -1 media/agent_raw/ex5.jsonl | python3 -c 'import json,sys; d=json.loads(sys.stdin.read()); print(d.get("type"),d.get("is_error")); r=d.get("result",""); i=r.find("## 2"); print(r[:900]); print("..."); print(r[i:i+1400])'; git log --oneline $(cat media/agent_raw/ex5.start)..HEAD; git status --short; git ls-files | grep -iE '\.(mp4|mkv|mov|avi|webm|aac|mp3|ac3|wav)$'; python -m pytest -q 2>&1 | tail -1; flake8 app services tests && echo FLAKE_OK; grep -n 'MAX_VIDEO_UPLOAD_BYTES' CLAUDE.md docker-compose.yml app/limites.py | head
```

<details><summary>resultado</summary>

```text
result False
He terminado el ejercicio 5: `POST /video/bbb-container` funciona en local y en Docker con `media/bbb.mp4` completo, y devuelve un MP4 de 4 pistas (guardado en `media/bbb_container.mp4`). Pasan todos los tests (481, más 1 skip) y flake8 no da errores.

## 1. Qué está hecho

- **Límite de subida para vídeo** (`app/limites.py`): las rutas `/video/` aceptan hasta 100 MB (`MAX_VIDEO_UPLOAD_BYTES`); el resto de la API sigue en 20 MB. El límite se elige por la ruta antes de leer el cuerpo, así que un archivo demasiado grande sigue dando 413 sin leer de más. Está explicado en el docstring, en `CLAUDE.md` y en el README.
- **Service** `services/video_container.py`: primero ffprobe comprueba que hay vídeo, que hay audio y que `start` cae dentro del vídeo. Después hace **un solo** comando de ffmpeg: el vídeo con `-c:v copy`, y el mismo audio mapeado 3 veces como AAC mono 64k, MP3 estéreo 96k y AC3
...
## 2. Problemas y dudas que quedan

- **Aviso de ffprobe**: con títulos de 5 letras o más, ffprobe escribe `UDTA parsing failed retrying raw`. Es un aviso al leer el archivo, no un fallo: los títulos se leen bien. Está documentado en `S2_RESULTS.md`.
- **Corte con `-c:v copy`**: el corte empieza en el fotograma clave anterior a `start`. En BBB hay uno cada 0,5 s, así que con segundos enteros el corte es exacto; con otros vídeos puede empezar un poco antes.
- **Idioma**: he puesto `eng`, aunque `zxx` ("sin contenido lingüístico") sería lo más exacto para BBB.
- **Memoria**: calculo ~1,2 GB con 4 BBB a la vez en la API, pero no lo he medido.
- **Ex4 desactualizado**: en la tabla de errores del ex4 de `S2_RESULTS.md`, `bbb.mp4 → 413` ya no se cumple. No lo he cambiado porque es el registro del ex4; lo explico en el ex5.
- **Un `rm` demasiado amplio**: al limpiar mis pruebas borré `media/t*.mp4`. Lo he comprobado: los únicos archivos con ese nombre que aparecen en la documentación (`tmp_yuv*.mp4`) ya no existían en el ex3, así que no parece que se haya perdido nada.

## 3. EXPLÍCAMELO TODO

**Contenedor vs. códec.** Un **códec** comprime una señal: H.264 el vídeo; AAC, MP3 y AC-3 el audio. Un **contenedor** (MP4, MKV) solo *empaqueta* señales ya comprimidas y guarda cuándo se reproduce cada trozo.

- Un MP4 (ISO BMFF, ISO/IEC 14496-12) es un árbol de "cajas". Dentro de `moov` hay u
ba2083c docs: add S2 ex5 section to PROMPTS.md
15c800e docs: add ex5 BBB container results and frame capture
1c4b4a4 fix: avoid repeating the start error message in /video/bbb-container
7a20756 docs: document the video upload limit in CLAUDE.md
13f8826 docs: document /video/bbb-container and the video upload limit in README
e306806 test: add tests for POST /video/bbb-container
f9f33d1 feat(api): add POST /video/bbb-container
8c104fe test: add tests for the BBB container service
… (9 líneas más)
```

</details>

⏺ Docker con BBB completo:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; docker compose up --build -d 2>&1 | tail -1; for i in $(seq 1 30); do curl -sf localhost:8000/health >/dev/null && break; sleep 2; done; curl -s -o media/orq_ex5.mp4 -w "%{http_code} %{size_download} %{time_total}s\n" -F "file=@media/bbb.mp4" localhost:8000/video/bbb-container; ffprobe -v error -show_entries stream=index,codec_type,codec_name,channels,bit_rate:stream_tags=title,language:format=duration -of compact media/orq_ex5.mp4; curl -s -w " %{http_code}\n" -F "file=@media/orq_ex3_444.png" localhost:8000/video/bbb-container; curl -s -o /dev/null -w "img 25MB: %{http_code}\n" -F "file=@media/bbb.mp4" localhost:8000/image/resize -F width=10 -F height=10; docker compose logs ffmpeg | tail -2; docker compose down 2>&1 | tail -1
```

<details><summary>resultado</summary>

```text
 Container practice1-api-1 Started 
200 2541008 1.424217s
stream|index=0|codec_name=h264|codec_type=video|bit_rate=656143|tag:language=und
stream|index=1|codec_name=aac|codec_type=audio|channels=1|bit_rate=64160|tag:language=eng
stream|index=2|codec_name=mp3|codec_type=audio|channels=2|bit_rate=96004|tag:language=eng
stream|index=3|codec_name=ac3|codec_type=audio|channels=2|bit_rate=192000|tag:language=eng
format|duration=20.016000
{"detail":"El vídeo no tiene audio: no hay nada que exportar a AAC, MP3 y AC3."} 400
img 25MB: 413
ffmpeg-1  | 2026-12-21T17:58:17Z [worker] dda2a57fcf1d4ec8b73f0a0a5c4a6bb7 empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T17:58:17Z [worker] dda2a57fcf1d4ec8b73f0a0a5c4a6bb7 termina código=0
 Network practice1_default Removed
```

</details>

⏺ Las pistas están bien, pero `title` no sale en la salida de ffprobe. Lo compruebo:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; ffprobe -hide_banner media/orq_ex5.mp4 2>&1 | grep -iE 'stream|title|udta'; ffprobe -v error -show_entries stream_tags -of compact media/orq_ex5.mp4; grep -n -i 'title' S2_RESULTS.md | head
```

<details><summary>resultado</summary>

```text
[mov,mp4,m4a,3gp,3g2,mj2 @ 0x7b8703c000] UDTA parsing failed retrying raw
    title           : Big Buck Bunny
  Stream #0:0[0x1](und): Video: h264 (Constrained Baseline) (avc1 / 0x31637661), yuv420p(progressive), 320x180 [SAR 1:1 DAR 16:9], 656 kb/s, 24 fps, 24 tbr, 12288 tbn (default)
  Stream #0:1[0x2](eng): Audio: aac (LC) (mp4a / 0x6134706D), 48000 Hz, mono, fltp, 64 kb/s (default)
  Stream #0:2[0x3](eng): Audio: mp3 (mp3float) (mp4a / 0x6134706D), 48000 Hz, stereo, fltp, 96 kb/s
  Stream #0:3[0x4](eng): Audio: ac3 (ac-3 / 0x332D6361), 48000 Hz, stereo, fltp, 192 kb/s, start 0.016000
stream|tag:language=und|tag:handler_name=\fVideoHandler
stream|tag:language=eng|tag:handler_name=\fSoundHandler|tag:name=AAC mono
stream|tag:language=eng|tag:handler_name=\fSoundHandler|tag:name=MP3 estéreo 96 kb/s
stream|tag:language=eng|tag:handler_name=\fSoundHandler|tag:name=AC3 estéreo 192 kb/s
310:    -metadata:s:a:0 "title=AAC mono"             -metadata:s:a:0 language=eng -disposition:a:0 default \
312:    -metadata:s:a:1 "title=MP3 estéreo 96 kb/s"  -metadata:s:a:1 language=eng -disposition:a:1 0 \
314:    -metadata:s:a:2 "title=AC3 estéreo 192 kb/s" -metadata:s:a:2 language=eng -disposition:a:2 0 \
344:    title           : Big Buck Bunny
393:- **Títulos**: en MP4, ffmpeg guarda `title` en la caja `name` de cada
```

</details>

⏺ Los títulos están (como etiqueta `name`, y el trabajador lo explica en `S2_RESULTS.md`). Cierro el ej. 5.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; S=/private/tmp/claude-501/s/452707220275/scratchpad; P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"
cat > $S/rev5.md <<'EOF'
He revisado el trabajo del agente trabajador sin fiarme de su resumen:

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
EOF
python3 "$P/log_to_md.py" media/agent_raw/ex5.jsonl agent_logs/ex5_container.md "S2 – Ejercicio 5: El contenedor de BBB (trabajador)" && python3 $S/docs.py 5 $S/rev5.md $S/msg5a.txt && grep -n '^### Revisión del orquestador\|^## Ejercicio 5 \|^### Qué tuve que arreglar a mano$\|^#### Mensajes' PROMPTS.md | tail -4 && git add agent_logs/ex5_container.md PROMPTS.md && git commit -q -m "docs: add ex5 agent log and orchestrator review

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q origin Julio-Caballero 2>&1 | tail -2; git status -sb | head -1; H=$(git rev-parse --short HEAD); sed -i '' "s/^| 5 | en curso.*$/| 5 | ✅ hecho ($(date +%H:%M)) | bc40bc6..$H (12) | SID e42c4255-ed3a-4c94-85b6-304c995f429d; cortado por límite de uso y retomado con --resume; sin correcciones; push OK |/" "$P/ESTADO.md"; grep '^| 5' "$P/ESTADO.md"
```

<details><summary>resultado</summary>

```text
ok
2971:## Ejercicio 5 – El contenedor de BBB (1 vídeo + 3 audios)
3033:#### Mensajes de corrección del orquestador
3111:### Revisión del orquestador
3131:### Qué tuve que arreglar a mano
## Julio-Caballero...origin/Julio-Caballero
| 5 | ✅ hecho (18:58) | bc40bc6..0c9ade5 (12) | SID e42c4255-ed3a-4c94-85b6-304c995f429d; cortado por límite de uso y retomado con --resume; sin correcciones; push OK |
```

</details>

⏺ Lanzo el ej. 6.

**🔧 Bash**

```text
$ /private/tmp/claude-501/s/452707220275/scratchpad/launch.sh 6
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; sleep 5; P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"; sed -i '' "s/^| 6 | pendiente | | |$/| 6 | en curso | | SID $(cat media/agent_raw/ex6.sid) |/" "$P/ESTADO.md"; for i in $(seq 1 6); do grep -q '"type":"result"' media/agent_raw/ex6.jsonl && break; sleep 90; done; wc -l media/agent_raw/ex6.jsonl; grep -c '"type":"result"' media/agent_raw/ex6.jsonl; git log --oneline -3
```

<details><summary>resultado</summary>

```text
Command running in background with ID: bxfmvrp5g. Output is being written to: /private/tmp/claude-501/-Users-juliocaballerocarrion-Desktop-Uni-Audio-Coding-P1-Ship-it-P1---Ship-it-/2b69b3d9-2c97-4cee-bb1b-57406b8c5eaa/tasks/bxfmvrp5g.output. You will be notified when it completes — do not poll that file or sleep while waiting. Read the file only if the user asks for progress, or if you need a line it prints before you can go on, such as a server's ready line or port.
```

</details>

<details><summary>resultado</summary>

```text
     159 media/agent_raw/ex6.jsonl
1
c10da97 docs: fix video_info coverage line in ex6 PROMPTS section
66272cb docs: add S2 ex6 section to PROMPTS.md
e09b82e docs: add ex6 track counter results
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; source .venv/bin/activate; tail -1 media/agent_raw/ex6.jsonl | python3 -c 'import json,sys; d=json.loads(sys.stdin.read()); print(d.get("type"),d.get("is_error")); r=d.get("result",""); i=r.find("## 2"); print(r[i:i+1200])'; git log --oneline $(cat media/agent_raw/ex6.start)..HEAD; git status --short; git ls-files | grep -iE '\.(mp4|mkv|mov|avi|webm|aac|mp3|ac3|wav)$'; python -m pytest -q 2>&1 | tail -1; flake8 app services tests && echo FLAKE_OK
docker compose up --build -d 2>&1 | tail -1; for i in $(seq 1 30); do curl -sf localhost:8000/health >/dev/null && break; sleep 2; done; curl -s -F "file=@media/orq_ex5.mp4" localhost:8000/video/tracks | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d.get("total"), d.get("by_type") or {k:v for k,v in d.items() if k not in ("tracks",)}); [print(t) for t in d["tracks"]]'; curl -s -F "file=@media/bbb_20s.mp4" localhost:8000/video/tracks | head -c 300; echo; curl -s -w " %{http_code}\n" -F "file=@media/orq_bad.txt" localhost:8000/video/tracks; docker compose logs ffmpeg | tail -1; docker compose down 2>&1 | tail -1
```

<details><summary>resultado</summary>

```text
result False
## 2. Problemas o dudas que quedan

- **Un archivo sin vídeo no da error.** Un WAV devuelve 200 con 1 pista de audio. Lo he hecho así a propósito, porque un contador de pistas puede contar audio. Si prefieres que se comporte como `/video/info` (400 sin vídeo), se cambia en una línea. Está explicado en *Decisiones*.
- **Título e idioma.** El título sale de la etiqueta `title` o, si no está, de `name`. El idioma `und` se devuelve como `null`.
- **Sin captura.** El resultado es un JSON, así que no hay fotograma que mirar.
- `.coverage` sigue sin commitear, como pide `CLAUDE.md`.

## 3. EXPLÍCAMELO TODO

**Contenedor vs. códec vs. pista.** Un MP4 es un **contenedor**: una caja que guarda varios flujos de datos ya comprimidos, intercalados en el tiempo (*multiplexados*), junto con los tiempos para sincronizarlos. Cada flujo es una **pista** (*stream* o *track*), y cada una se comprime con su **códec**: H.264 para la imagen, AAC, MP3 o AC3 para el sonido. Por eso un solo MP4 puede llevar 1 vídeo y 3 audios. El contenedor no comprime nada: solo ordena y etiqueta. En la teoría de MPEG-4, el sistema (Part 14, el formato MP4, basado en ISO BMFF, Part 12) va separado de los códecs (Part 2, Pa
c10da97 docs: fix video_info coverage line in ex6 PROMPTS section
66272cb docs: add S2 ex6 section to PROMPTS.md
e09b82e docs: add ex6 track counter results
c38d31c docs: document POST /video/tracks in README
469e166 test: add tests for POST /video/tracks
00ae7a6 feat(api): add POST /video/tracks
f0d827d refactor: extract the ffprobe-only flow of /video/info into a helper
26cbc3f test: add tests for the track counter service
0fe2617 feat(services): add track counter service based on ffprobe streams
ed1f185 refactor: make ffprobe value helpers in video_info public for reuse
?? .coverage
503 passed, 1 skipped in 9.79s
FLAKE_OK
 Container practice1-api-1 Started 
4 {'video': 1, 'audio': 3}
{'index': 0, 'type': 'video', 'codec': 'h264', 'codec_long_name': 'H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10', 'language': None, 'title': None, 'channels': None, 'width': 320, 'height': 180}
{'index': 1, 'type': 'audio', 'codec': 'aac', 'codec_long_name': 'AAC (Advanced Audio Coding)', 'language': 'eng', 'title': 'AAC mono', 'channels': 1, 'width': None, 'height': None}
{'index': 2, 'type': 'audio', 'codec': 'mp3', 'codec_long_name': 'MP3 (MPEG audio layer 3)', 'language': 'eng', 'title': 'MP3 estéreo 96 kb/s', 'channels': 2, 'width': None, 'height': None}
{'index': 3, 'type': 'audio', 'codec': 'ac3', 'codec_long_name': 'ATSC A/52A (AC-3)', 'language': 'eng', 'title': 'AC3 estéreo 192 kb/s', 'channels': 2, 'width': None, 'height': None}
… (4 líneas más)
```

</details>

⏺ Correcto. Cierro el ej. 6.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; S=/private/tmp/claude-501/s/452707220275/scratchpad; P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"; grep -n '^## Ejercicio 6' S2_RESULTS.md; awk 'f;/^## Ejercicio 6 – /{f=1}' PROMPTS.md | grep '^###'
cat > $S/rev6.md <<'EOF'
He revisado el trabajo del agente trabajador sin fiarme de su resumen:

- **Commits**: 10 commits pequeños. Los dos `refactor:` van aparte, como pedía el enunciado: hace públicos los helpers de `video_info` y saca el flujo "solo ffprobe" del router a una función. Los tests del ex4 siguen pasando.
- **Git**: limpio salvo `.coverage`; ningún vídeo ni audio en git.
- **Tests y estilo**: `python -m pytest -q` → `503 passed, 1 skipped`; `flake8 app services tests` sin errores.
- **Docker**: `curl -F file=@<MP4 del ex5> localhost:8000/video/tracks` → `total 4`, `{"video": 1, "audio": 3}`: `h264` 320x180, `aac` mono "AAC mono", `mp3` estéreo "MP3 estéreo 96 kb/s" y `ac3` estéreo "AC3 estéreo 192 kb/s". Con `media/bbb_20s.mp4` → `total 2` (`video 1, audio 1`). Un archivo de texto → `400`. Los trabajos los ejecuta el worker (`docker compose logs ffmpeg`). Después, `docker compose down`.
- **Documentación**: `S2_RESULTS.md` tiene las dos respuestas JSON; `PROMPTS.md` tiene las subsecciones en orden, con *Qué tuve que arreglar a mano* vacío.

**Qué le he devuelto:** nada; no ha hecho falta ninguna ronda de corrección.

**Pendiente o dudoso (para Julio):**

- Un archivo solo de audio (WAV) da `200` con 1 pista de audio, mientras que `/video/info` da 400. El trabajador lo decidió así porque un contador de pistas puede contar audio; está en *Decisiones*. Me parece razonable, pero es distinto de los demás endpoints.
- El idioma `und` se devuelve como `null`, y el título sale de `title` o, si no hay, de `name` (por lo que se vio en el ex5).
EOF
python3 "$P/log_to_md.py" media/agent_raw/ex6.jsonl agent_logs/ex6_tracks.md "S2 – Ejercicio 6: Contador de pistas (trabajador)" && python3 $S/docs.py 6 $S/rev6.md && git add agent_logs/ex6_tracks.md PROMPTS.md && git commit -q -m "docs: add ex6 agent log and orchestrator review

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q origin Julio-Caballero 2>&1 | tail -2; git status -sb | head -1; H=$(git rev-parse --short HEAD); sed -i '' "s/^| 6 | en curso.*$/| 6 | ✅ hecho ($(date +%H:%M)) | ed1f185..$H (11) | SID $(cat media\/agent_raw\/ex6.sid); sin correcciones; push OK |/" "$P/ESTADO.md"; grep '^| 6' "$P/ESTADO.md"
```

<details><summary>resultado</summary>

```text
449:## Ejercicio 6 – Contador de pistas
### Prompt
### 3.1. Decisiones que ya he tomado (si ves algo claramente mal, dímelo antes de cambiarlo)
### 3.2. Servicio: `services/battle.py` (nuevo)
### 3.3. SSIM: en `services/metrics.py`
### 3.4. Endpoint: `app/routers/battle.py` (nuevo)
### 3.5. Tests (solo de servicios)
### Prompt
### Qué hizo la IA
### Qué tuve que arreglar a mano
### Cómo lo he verificado
### Prompts de seguimiento
### Qué hizo la IA
### Qué tuve que arreglar a mano
### Cómo lo he verificado
### Prompt
### Prompts de seguimiento
### Qué hizo la IA
### El test que la IA hizo mal (entregable)
### Qué tuve que arreglar a mano
### Cómo lo he verificado
### Prompt
### Prompts de seguimiento
### Qué hizo la IA
### El diagrama que generó la IA y lo que estaba mal
### Qué tuve que arreglar a mano
### Cómo lo he verificado
### Prompt
### Qué hizo la IA
### Qué tuve que arreglar a mano
… (54 líneas más)
```

</details>

⏺ Lanzo el ej. 7 (el de los motion vectors; aquí reviso también que el *Primer comando* se commitee antes de probar nada).

**🔧 Bash**

```text
$ /private/tmp/claude-501/s/452707220275/scratchpad/launch.sh 7
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; sleep 5; P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"; sed -i '' "s/^| 7 | pendiente | | |$/| 7 | en curso | | SID $(cat media/agent_raw/ex7.sid) |/" "$P/ESTADO.md"; grep -n '^### Revisión del orquestador\|^## Ejercicio 6 ' PROMPTS.md | tail -2; for i in $(seq 1 6); do grep -q '"type":"result"' media/agent_raw/ex7.jsonl && break; sleep 90; done; wc -l media/agent_raw/ex7.jsonl; grep -c '"type":"result"' media/agent_raw/ex7.jsonl; git log --oneline -4
```

<details><summary>resultado</summary>

```text
Command running in background with ID: bh32fhgyp. Output is being written to: /private/tmp/claude-501/-Users-juliocaballerocarrion-Desktop-Uni-Audio-Coding-P1-Ship-it-P1---Ship-it-/2b69b3d9-2c97-4cee-bb1b-57406b8c5eaa/tasks/bh32fhgyp.output. You will be notified when it completes — do not poll that file or sleep while waiting. Read the file only if the user asks for progress, or if you need a line it prints before you can go on, such as a server's ready line or port.
```

</details>

<details><summary>resultado</summary>

```text
3236:## Ejercicio 6 – Contador de pistas
3317:### Revisión del orquestador
     421 media/agent_raw/ex7.jsonl
0
5c1f346 fix: encode motion vector video at CRF 18 to avoid ghost dots
421f92c feat(api): add POST /video/motion-vectors
437ffed feat(services): draw macroblocks and motion vectors with codecview
8eb9644 docs: record first ex7 ffmpeg command before testing
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; for i in $(seq 1 6); do grep -q '"type":"result"' media/agent_raw/ex7.jsonl && break; sleep 90; done; wc -l media/agent_raw/ex7.jsonl; grep -c '"type":"result"' media/agent_raw/ex7.jsonl; git log --oneline -4
```

<details><summary>resultado</summary>

```text
     591 media/agent_raw/ex7.jsonl
1
34de0a0 docs: add S2 ex7 section to PROMPTS.md
c081546 docs: soften unverified version claim in ex7 results
61512c9 docs: add ex7 motion vector results and screenshots
9a39662 docs: state measured duration limit of /video/motion-vectors
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; source .venv/bin/activate; tail -1 media/agent_raw/ex7.jsonl | python3 -c 'import json,sys; d=json.loads(sys.stdin.read()); print(d.get("type"),d.get("is_error")); r=d.get("result",""); i=r.find("## 2"); print(r[:1500]); print("..."); print(r[i:i+1300])'; git log --oneline $(cat media/agent_raw/ex7.start)..HEAD; git status --short; git ls-files | grep -iE '\.(mp4|mkv|mov|avi|webm|aac|mp3|ac3|wav)$'
```

<details><summary>resultado</summary>

```text
result False
Terminado: `POST /video/motion-vectors` funciona en local y en Docker, y he revisado los fotogramas uno a uno. El primer comando que propuse no funcionaba; lo apunté antes de probarlo y no lo he corregido.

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
  -vf codecview=mv=pf+bf+bb:block=1 -c:v libx264 -crf 18 -pix_f
...
## 2. Problemas o dudas que quedan

- **BBB completo (10 min) da 500 por timeout** a los 30 s. No he cambiado el límite porque las instrucciones dicen que no se toca. Con 20 s va sobrado.
- **Puede fallar un test en Docker justo después de ese timeout.** El worker sigue con el trabajo abandonado (hace uno a la vez) y el siguiente espera más de 30 s. Me pasó una vez; al repetirlo pasaron todos. El problema ya estaba antes de este ejercicio; no lo he tocado.
- **La rejilla son los macroblocks de 16x16, no su partición interna** (16x8, 8x8, 4x4), porque FFmpeg no la exporta. En BBB casi no importa: hay unos 239 vectores por fotograma P para 240 macroblocks.
- **Hay flechas que no son movimiento.** En el paneo del principio salen flechas largas en el cielo liso: son vectores que eligió el encoder, no algo que se mueva.
- **Dos cosas sin comprobar:** el link de la wiki de FFmpeg en el docstring y la versión exacta en la que se quitó `vis_mb_type`.

… (15 líneas más)
```

</details>

⏺ Compruebo que *Primer comando de la IA* va en el primer commit y no se tocó después:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; git show 8eb9644 --stat | tail -3; python3 - <<'EOF'
import subprocess, re
def sec(rev):
    t = subprocess.run(["git","show",f"{rev}:S2_RESULTS.md"],capture_output=True,text=True).stdout
    i = t.index("### Primer comando de la IA"); j = t.index("\n### ", i+5) if "\n### " in t[i+5:] else len(t)
    j = t.find("\n### ", i+5); j = len(t) if j < 0 else j
    k = t.find("\n## ", i); 
    end = min(x for x in (j, k if k>0 else len(t)))
    return t[i:end].strip()
a, b = sec("8eb9644"), sec("HEAD")
print("IGUAL" if a == b else "DISTINTO"); print(a)
EOF
git log --format='%h %s' -- S2_RESULTS.md | head -5
```

<details><summary>resultado</summary>

```text
 S2_RESULTS.md | 12 ++++++++++++
 1 file changed, 12 insertions(+)
IGUAL
### Primer comando de la IA

Escrito antes de probar nada ni de mirar la ayuda de ffmpeg (se deja tal
cual; lo que estaba mal se explica en *Qué estaba mal*):

```bash
ffmpeg -flags2 +export_mvs -debug vis_mb_type -i media/bbb_20s.mp4 \
  -vf codecview=mv=pf+bf+bb -c:v libx264 -an media/bbb_mv.mp4
```
c081546 docs: soften unverified version claim in ex7 results
61512c9 docs: add ex7 motion vector results and screenshots
8eb9644 docs: record first ex7 ffmpeg command before testing
e09b82e docs: add ex6 track counter results
15c800e docs: add ex5 BBB container results and frame capture
```

</details>

⏺ Y que en el log no se ejecutó ffmpeg antes de ese commit:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; python3 - <<'EOF'
import json
n=0
for line in open("media/agent_raw/ex7.jsonl"):
    d=json.loads(line)
    if d.get("type")!="assistant": continue
    for b in d["message"].get("content",[]):
        if b.get("type")=="tool_use":
            n+=1
            c=b["input"].get("command") or b["input"].get("file_path") or b["input"].get("pattern") or ""
            print(n, b["name"], c[:110].replace("\n"," "))
            if b["name"]=="Bash" and "git commit" in c: raise SystemExit
EOF
```

<details><summary>resultado</summary>

```text
1 Bash cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && tail -20 S2_RESULTS.md 
2 Bash cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> S2_RESULTS.md <<
```

</details>

⏺ Correcto: lo escribió y commiteó en la segunda acción, sin ejecutar nada antes. Ahora tests y Docker.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; source .venv/bin/activate; python -m pytest -q 2>&1 | tail -1; flake8 app services tests && echo FLAKE_OK; docker compose up --build -d 2>&1 | tail -1; for i in $(seq 1 30); do curl -sf localhost:8000/health >/dev/null && break; sleep 2; done; curl -s -o media/orq_ex7.mp4 -w "%{http_code} %{size_download} %{time_total}s\n" -F "file=@media/bbb_20s.mp4" localhost:8000/video/motion-vectors; ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,pix_fmt,width,height,nb_frames -of csv=p=0 media/orq_ex7.mp4; curl -s -w " %{http_code}\n" -F "file=@media/orq_bad.txt" localhost:8000/video/motion-vectors; docker compose logs ffmpeg | tail -1; docker compose down 2>&1 | tail -1; ffmpeg -v error -y -ss 3 -i media/orq_ex7.mp4 -frames:v 1 -vf scale=640:-1 media/orq_ex7_a.png; ffmpeg -v error -y -ss 17 -i media/orq_ex7.mp4 -frames:v 1 -vf scale=640:-1 media/orq_ex7_b.png
```

<details><summary>resultado</summary>

```text
521 passed, 1 skipped in 10.74s
FLAKE_OK
 Container practice1-api-1 Started 
200 1445542 2.997441s
h264,320,180,yuv420p,480
{"detail":"El archivo no es un vídeo válido o está corrupto."} 400
ffmpeg-1  | 2026-12-21T18:19:45Z [worker] 09fad1b0f6df43278855aed80cdcc549 termina código=183
 Network practice1_default Removed
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/orq_ex7_a.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/orq_ex7_b.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

⏺ Se ven los macroblocks, pero en estos dos fotogramas no distingo flechas. Miro las capturas del trabajador y otro instante con más movimiento:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; ls screenshots/s2/ | grep ex7; grep -n 'ex7_mv' S2_RESULTS.md | head; ffmpeg -v error -y -ss 0.6 -i media/orq_ex7.mp4 -frames:v 1 -vf "crop=160:90:0:0,scale=640:-1:flags=neighbor" media/orq_ex7_c.png
```

<details><summary>resultado</summary>

```text
ex7_mv_bunny.png
ex7_mv_ghost_crf.png
ex7_mv_pan.png
ex7_mv_synthetic.png
638:   ![](screenshots/s2/ex7_mv_ghost_crf.png)
704:- `screenshots/s2/ex7_mv_bunny.png`: recorte del minuto 60, fotograma 178.
708:  ![](screenshots/s2/ex7_mv_bunny.png)
709:- `screenshots/s2/ex7_mv_pan.png`: `bbb_20s`, fotograma 41 (paneo del
713:  ![](screenshots/s2/ex7_mv_pan.png)
714:- `screenshots/s2/ex7_mv_synthetic.png`: vídeo sintético (fondo gris
719:  ![](screenshots/s2/ex7_mv_synthetic.png)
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

⏺ Las capturas muestran flechas donde hay movimiento (paneo y conejo) y la rejilla 16x16. Mis dos fotogramas eran de escenas casi quietas, donde es normal que no salgan flechas. Cierro el ej. 7.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; S=/private/tmp/claude-501/s/452707220275/scratchpad; P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"
cat > $S/rev7.md <<'EOF'
He revisado el trabajo del agente trabajador sin fiarme de su resumen:

- **Primer comando antes de probar**: he recorrido las llamadas a herramientas del log. El trabajador escribió y commiteó *Primer comando de la IA* (`8eb9644 docs: record first ex7 ffmpeg command before testing`) en su segunda acción; antes solo había hecho `tail` de `S2_RESULTS.md`, sin ejecutar ffmpeg ni mirar su ayuda. He comparado esa subsección en `8eb9644` y en `HEAD` y es **idéntica**: no se ha modificado después.
- **Commits**: 9 commits pequeños: primer comando, service, endpoint, un `fix:` (CRF 18 contra los "puntos fantasma"), README, el límite de duración medido, resultados con capturas, un ajuste de texto y `PROMPTS.md`.
- **Git**: limpio salvo `.coverage`; ningún vídeo ni audio en git.
- **Tests y estilo**: `python -m pytest -q` → `521 passed, 1 skipped`; `flake8 app services tests` sin errores.
- **Docker con BBB**: `curl -F file=@media/bbb_20s.mp4 localhost:8000/video/motion-vectors` → `200`, 1 445 542 B en 3,0 s; `ffprobe`: `h264, 320x180, yuv420p, 480` fotogramas. Un archivo de texto → `400`. Después, `docker compose down`.
- **Prueba visual**: he extraído yo los fotogramas de t = 3 s y t = 17 s de la salida de Docker. Se ve la rejilla de macroblocks de 16x16 (20x12 bloques en 320x180), pero casi no hay flechas, porque son escenas casi quietas (nubes y pájaro parado). He mirado también las capturas del trabajador: en `ex7_mv_pan.png` hay flechas largas en el paneo del cielo, y en `ex7_mv_bunny.png` flechas sobre el conejo que se mueve y ninguna en las flores quietas. Cuadra con lo que tiene que salir.
- **Documentación**: `S2_RESULTS.md` tiene *Primer comando de la IA*, *Qué estaba mal*, *Comando final* (con cada argumento explicado) y *Resultado*; `PROMPTS.md` tiene las subsecciones en orden, con *Qué tuve que arreglar a mano* vacío.

**Qué le he devuelto:** nada; no ha hecho falta ninguna ronda de corrección.

**Pendiente o dudoso (para Julio):**

- Los bloques son la **rejilla fija de 16x16** que dibuja `codecview=block=1` con `-export_side_data +venc_params`, no la partición interna (16x8, 8x8…). El trabajador lo explica.
- Con BBB completo (10 min), `/video/motion-vectors` da 500 por el timeout de 30 s. No se ha cambiado el límite (el enunciado no lo pide). Además, el worker sigue con el trabajo abandonado y la siguiente petición puede esperar de más. Esto ya pasaba antes de este ejercicio.
- En el paneo salen flechas en el cielo liso: son vectores que elige el encoder, no un objeto en movimiento.
- El trabajador no ha comprobado la versión exacta en la que ffmpeg quitó `-debug vis_mb_type`.
EOF
python3 "$P/log_to_md.py" media/agent_raw/ex7.jsonl agent_logs/ex7_motion_vectors.md "S2 – Ejercicio 7: Macroblocks y motion vectors (trabajador)" && python3 $S/docs.py 7 $S/rev7.md && grep -n '^### Revisión del orquestador\|^## Ejercicio 7 \|^### Qué tuve que arreglar a mano$' PROMPTS.md | tail -3 && git add agent_logs/ex7_motion_vectors.md PROMPTS.md && git commit -q -m "docs: add ex7 agent log and orchestrator review

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q origin Julio-Caballero 2>&1 | tail -2; git status -sb | head -1; H=$(git rev-parse --short HEAD); SID=$(cat media/agent_raw/ex7.sid); sed -i '' "s/^| 7 | en curso.*$/| 7 | ✅ hecho ($(date +%H:%M)) | 8eb9644..$H (10) | SID $SID; sin correcciones; primer comando verificado; push OK |/" "$P/ESTADO.md"; grep '^| 7' "$P/ESTADO.md"
```

<details><summary>resultado</summary>

```text
ok
3405:## Ejercicio 7 – Macroblocks y motion vectors
3536:### Revisión del orquestador
3557:### Qué tuve que arreglar a mano
## Julio-Caballero...origin/Julio-Caballero
| 7 | ✅ hecho (19:20) | 8eb9644..8be6889 (10) | SID 614803c5-f9c1-4d30-b421-4bb57f839e4d; sin correcciones; primer comando verificado; push OK |
```

</details>

⏺ Lanzo el ej. 8.

**🔧 Bash**

```text
$ /private/tmp/claude-501/s/452707220275/scratchpad/launch.sh 8
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; sleep 5; P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"; sed -i '' "s/^| 8 | pendiente | | |$/| 8 | en curso | | SID $(cat media/agent_raw/ex8.sid) |/" "$P/ESTADO.md"; for i in $(seq 1 6); do grep -q '"type":"result"' media/agent_raw/ex8.jsonl && break; sleep 90; done; wc -l media/agent_raw/ex8.jsonl; grep -c '"type":"result"' media/agent_raw/ex8.jsonl; git log --oneline -3
```

<details><summary>resultado</summary>

```text
Command running in background with ID: bisvyccuk. Output is being written to: /private/tmp/claude-501/-Users-juliocaballerocarrion-Desktop-Uni-Audio-Coding-P1-Ship-it-P1---Ship-it-/2b69b3d9-2c97-4cee-bb1b-57406b8c5eaa/tasks/bisvyccuk.output. You will be notified when it completes — do not poll that file or sleep while waiting. Read the file only if the user asks for progress, or if you need a line it prints before you can go on, such as a server's ready line or port.
```

</details>

<details><summary>resultado</summary>

```text
     304 media/agent_raw/ex8.jsonl
1
60e9bce docs: add S2 ex8 section to PROMPTS.md
a420102 docs: add ex8 YUV histogram results and screenshot
10fcb52 docs: document POST /video/histogram in README
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; source .venv/bin/activate; tail -1 media/agent_raw/ex8.jsonl | python3 -c 'import json,sys; d=json.loads(sys.stdin.read()); print(d.get("type"),d.get("is_error")); r=d.get("result",""); i=r.find("## 2"); print(r[:1200]); print("..."); print(r[i:i+1000])'; git log --oneline $(cat media/agent_raw/ex8.start)..HEAD; git status --short; git ls-files | grep -iE '\.(mp4|mkv|mov|avi|webm|aac|mp3|ac3|wav)$'; python -m pytest -q 2>&1 | tail -1; flake8 app services tests && echo FLAKE_OK
docker compose up --build -d 2>&1 | tail -1; for i in $(seq 1 30); do curl -sf localhost:8000/health >/dev/null && break; sleep 2; done; curl -s -o media/orq_ex8.mp4 -w "%{http_code} %{size_download} %{time_total}s\n" -F "file=@media/bbb_20s.mp4" localhost:8000/video/histogram; ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,pix_fmt,width,height -of csv=p=0 media/orq_ex8.mp4; curl -s -w " %{http_code}\n" -F "file=@media/orq_bad.txt" localhost:8000/video/histogram; docker compose logs ffmpeg | tail -1; docker compose down 2>&1 | tail -1; ffmpeg -v error -y -ss 12 -i media/orq_ex8.mp4 -frames:v 1 media/orq_ex8.png
```

<details><summary>resultado</summary>

```text
result False
Julio, el ejercicio 8 está hecho: `POST /video/histogram` devuelve un MP4 con el vídeo a la izquierda y su histograma Y, U, V a la derecha, y funciona en local y en Docker. Los tests pasan (542 pasan, 1 skip, cobertura 99,5 %), flake8 no da errores y he mirado los fotogramas de la salida con Read.

## 1. Qué he hecho

- **Service** `services/video_histogram.py`: una sola llamada a `run_ffmpeg` con un `-filter_complex`. La salida es siempre de 896x360 (H.264 `yuv420p`, sin audio).
- **Endpoint** `POST /video/histogram` en `app/routers/video.py`. Usa el mismo flujo que los demás: 400 si el archivo está vacío o no es un vídeo, 422 si falta el archivo, 500 si ffmpeg falla o el worker no responde.
- **Tests**: 12 del service y 9 del endpoint. Usan vídeos de un solo color y miran en qué columna sale el pico de cada gráfica:
  - rojo da Y=81, U=90, V=240, también si la entrada está en RGB;
  - gris da U=V=128.
- **Captura** `screenshots/s2/ex8_histogram.png`: el segundo 6 de BBB (nubes rosas y árboles), sacado de la salida de Docker.
- **Docs**:
  - `S2_RESULTS.md` (Ejercicio 8): la captura, el comando, una tabla con cada pieza del filtro, cómo se lee el histograma con medidas reales de 3
...
## 2. Problemas o dudas que quedan

- **Límite de duración en Docker:** 20 s de BBB tardan 10,7 s y 40 s tardan 21 s. Con 60 s se pasa de los 30 s de espera al worker y da 500. No he cambiado ningún límite; está apuntado en el README y en `S2_RESULTS.md`.
- **Decisiones que tomé sin poder preguntarte** (están en *Decisiones* de `PROMPTS.md`):
  - el vídeo se escala siempre a 640x360, aunque BBB es 320x180;
  - la salida va sin audio, como en el ex7.
- **Una corrección mía antes de commitear:** el primer docstring decía que `hstack` falla sin `setsar=1`. Lo probé, no falla, y lo cambié por el motivo real.
- En Docker, los 7 tests del service con ffmpeg real hacen skip porque la imagen de la API no tiene ffmpeg (igual que en el ex7). Los del endpoint sí se ejecutan contra el worker.

## 3. EXPLÍCAMELO TODO

**Qué es un histograma.** Para cada valor posible (0–255) cuenta cuántos píxeles del fotograma lo tienen. No dice *dónde* están los píxeles, solo *cuántos* hay de cada valor. El filtr
60e9bce docs: add S2 ex8 section to PROMPTS.md
a420102 docs: add ex8 YUV histogram results and screenshot
10fcb52 docs: document POST /video/histogram in README
a4001fc feat(api): add POST /video/histogram
… (10 líneas más)
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media/orq_ex8.png
```

<details><summary>resultado</summary>

```text
[image]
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

⏺ Vídeo e histograma Y/U/V bien (las barras de color de U y V confirman que son componentes de croma, no RGB). Cierro el ej. 8.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; S=/private/tmp/claude-501/s/452707220275/scratchpad; P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"; grep -n '^## Ejercicio 8' S2_RESULTS.md
cat > $S/rev8.md <<'EOF'
He revisado el trabajo del agente trabajador sin fiarme de su resumen:

- **Commits**: 6 commits pequeños: service, endpoint, tests, README, resultados con captura y `PROMPTS.md`.
- **Git**: limpio salvo `.coverage`; ningún vídeo ni audio en git.
- **Tests y estilo**: `python -m pytest -q` → `542 passed, 1 skipped`; `flake8 app services tests` sin errores.
- **Docker con BBB**: `curl -F file=@media/bbb_20s.mp4 localhost:8000/video/histogram` → `200`, 2 454 495 B en 10,3 s; `ffprobe`: `h264, 896x360, yuv420p`. Un archivo de texto → `400`. Después, `docker compose down`.
- **Prueba visual**: he extraído yo el fotograma de t = 12 s de la salida de Docker y he mirado también `screenshots/s2/ex8_histogram.png`. En los dos se ve el vídeo a la izquierda (640x360) y a la derecha las tres gráficas. Debajo de cada una va su barra de referencia: gris para Y, verde→violeta para U y verde→rosa para V. Esas barras confirman que se dibujan Y, U y V y no R, G, B. En el fotograma de la hierba, U y V salen estrechas y cerca del centro (128), como se espera en un vídeo poco saturado.
- **Documentación**: `S2_RESULTS.md` tiene la captura, el comando y cómo se lee el histograma; `PROMPTS.md` tiene las subsecciones en orden, con *Qué tuve que arreglar a mano* vacío.

**Qué le he devuelto:** nada; no ha hecho falta ninguna ronda de corrección.

**Pendiente o dudoso (para Julio):**

- **Duración máxima en Docker**: 20 s de BBB tardan unos 10 s. Con unos 60 s o más se pasa de los 30 s de espera al worker y da 500. No se han cambiado límites; está apuntado en el README y en `S2_RESULTS.md`.
- El vídeo se escala siempre a 640x360 (BBB es 320x180) para que las gráficas se vean bien, y la salida va sin audio. Son decisiones del trabajador, apuntadas en *Decisiones*.
EOF
python3 "$P/log_to_md.py" media/agent_raw/ex8.jsonl agent_logs/ex8_histogram.md "S2 – Ejercicio 8: Histograma YUV (trabajador)" && python3 $S/docs.py 8 $S/rev8.md && grep -n '^### Revisión del orquestador\|^## Ejercicio 8 \|^### Qué tuve que arreglar a mano$' PROMPTS.md | tail -3 && git add agent_logs/ex8_histogram.md PROMPTS.md && git commit -q -m "docs: add ex8 agent log and orchestrator review

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q origin Julio-Caballero 2>&1 | tail -2; git status -sb | head -1; H=$(git rev-parse --short HEAD); SID=$(cat media/agent_raw/ex8.sid); sed -i '' "s/^| 8 | en curso.*$/| 8 | ✅ hecho ($(date +%H:%M)) | c6a10fa..$H (7) | SID $SID; sin correcciones; push OK |/" "$P/ESTADO.md"; grep '^| 8' "$P/ESTADO.md"
```

<details><summary>resultado</summary>

```text
726:## Ejercicio 8 – Histograma YUV
ok
3651:## Ejercicio 8 – Histograma YUV
3792:### Revisión del orquestador
3810:### Qué tuve que arreglar a mano
## Julio-Caballero...origin/Julio-Caballero
| 8 | ✅ hecho (19:30) | c6a10fa..4437508 (7) | SID 8b1cfc8e-aedc-4a28-adcb-54f35284b639; sin correcciones; push OK |
```

</details>

⏺ Compruebo un detalle: la lista mostraba 5 commits del trabajador, no 6, y ninguno de tests.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; git show --stat --format='%h %s' c6a10fa a4001fc | grep -E '^[0-9a-f]{7} |tests/'
```

<details><summary>resultado</summary>

```text
c6a10fa feat(services): draw YUV histogram next to the video with ffmpeg
 tests/helpers.py              |  71 ++++++++++++++++
 tests/test_video_histogram.py | 191 ++++++++++++++++++++++++++++++++++++++++++
a4001fc feat(api): add POST /video/histogram
 tests/test_api_video_histogram.py | 92 +++++++++++++++++++++++++++++++++++++++
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; python3 - <<'EOF'
import pathlib
p = pathlib.Path("PROMPTS.md"); t = p.read_text()
old = "- **Commits**: 6 commits pequeños: service, endpoint, tests, README, resultados con captura y `PROMPTS.md`."
new = "- **Commits**: 5 commits: service, endpoint, README, resultados con captura y `PROMPTS.md`. A diferencia de los ejercicios anteriores, los tests no van en un commit `test:` aparte: los del service van con el service y los del endpoint con el endpoint. Es un detalle de estilo y no lo he devuelto por eso."
assert t.count(old) == 1; p.write_text(t.replace(old, new))
EOF
git add PROMPTS.md && git commit -q -m "docs: fix ex8 commit count in orchestrator review

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q origin Julio-Caballero 2>&1|tail -1; git log --oneline -1
```

<details><summary>resultado</summary>

```text
83a350c docs: fix ex8 commit count in orchestrator review
```

</details>

⏺ Lanzo el ej. 9 (el último; aquí vigilo que no escriba ninguna interpretación).

**🔧 Bash**

```text
$ /private/tmp/claude-501/s/452707220275/scratchpad/launch.sh 9
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; sleep 5; P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"; sed -i '' "s/^| 8 | ✅ hecho (19:30) | c6a10fa..4437508 (7) |/| 8 | ✅ hecho (19:30) | c6a10fa..83a350c (8) |/; s/^| 9 | pendiente | | |$/| 9 | en curso | | SID $(cat media\/agent_raw\/ex9.sid) |/" "$P/ESTADO.md"; for i in $(seq 1 6); do grep -q '"type":"result"' media/agent_raw/ex9.jsonl && break; sleep 90; done; wc -l media/agent_raw/ex9.jsonl; grep -c '"type":"result"' media/agent_raw/ex9.jsonl; git log --oneline -3
```

<details><summary>resultado</summary>

```text
Command running in background with ID: bf2lkz5ec. Output is being written to: /private/tmp/claude-501/-Users-juliocaballerocarrion-Desktop-Uni-Audio-Coding-P1-Ship-it-P1---Ship-it-/2b69b3d9-2c97-4cee-bb1b-57406b8c5eaa/tasks/bf2lkz5ec.output. You will be notified when it completes — do not poll that file or sleep while waiting. Read the file only if the user asks for progress, or if you need a line it prints before you can go on, such as a server's ready line or port.
```

</details>

<details><summary>resultado</summary>

```text
     153 media/agent_raw/ex9.jsonl
1
651bf45 docs: add S2 ex9 section to PROMPTS.md
1bb83f2 docs: add ex9 GOP explorer results
3cd423e docs: document POST /video/gop and /video/gop-encode in README
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; source .venv/bin/activate; tail -1 media/agent_raw/ex9.jsonl | python3 -c 'import json,sys; d=json.loads(sys.stdin.read()); print(d.get("type"),d.get("is_error")); r=d.get("result",""); i=r.find("## 2"); print(r[:1000]); print("..."); print(r[i:i+900])'; git log --oneline $(cat media/agent_raw/ex9.start)..HEAD; git status --short; git ls-files | grep -iE '\.(mp4|mkv|mov|avi|webm|aac|mp3|ac3|wav)$'; ls -la results/s2/ex9/; python -m pytest -q 2>&1 | tail -1; flake8 app services tests && echo FLAKE_OK; awk '/^## Ejercicio 9/,0' S2_RESULTS.md
```

<details><summary>resultado</summary>

```text
result False
## Ejercicio 9 – Explorador de GOP: terminado

Los dos endpoints funcionan, en local y en Docker. Los tests pasan (575 passed, 1 skipped; cobertura 99,45 %) y `flake8` no da errores. El párrafo de explicación de `S2_RESULTS.md` está marcado como **PENDIENTE** para que lo escribas tú sin IA. No he escrito ninguna interpretación en el repo.

### 1. Lo hecho y los commits

- **`POST /video/gop`** (`services/video_gop.py`, con `run_ffprobe`). Devuelve en JSON:
  - `sequence`: el tipo de cada fotograma como texto.
  - `frames`: por cada uno, `n`, `type`, `size`, `key_frame` y `time`.
  - `summary`: número, tamaño medio y total de I, P y B, las posiciones de los I (`i_positions`) y la longitud de cada GOP (`gop_lengths`).
- **`POST /video/gop-encode`**: recodifica con `libx264 -g <g> -bf <bf> -sc_threshold 0` y devuelve el MP4. Acepta `g` de 1 a 600 y `bf` de 0 a 16; fuera de ese rango da 422.
- **Experimento**: lo hice a través de la API en Docker con `bbb_20s.mp4`. Los 5 JSON están en `res
...
## 2. Problemas y dudas

- **El audio cambia al recodificar**: el original lleva AAC a 160 kb/s y lo recodificado a 128 kb/s. Por eso el tamaño del MP4 no compara solo el vídeo. Añadí `total_size` (la suma de `pkt_size`, el tamaño de cada fotograma comprimido) para comparar solo el vídeo. No lo pedía el enunciado; está apuntado en *Decisiones*.
- **El original no es un punto de partida justo**: está en Constrained Baseline, sin B, y con otra calidad que libx264 con CRF 23. La comparación limpia es entre las recodificadas.
- **`bf` es un máximo**: con `bf=2` libx264 a veces pone 1 B o ninguno (se ve en `IBBPBBPBPBP…`).
- **Un tropiezo durante la prueba**: el primer bucle de `curl` dio 422 porque zsh no partía las variables y `g` llegaba vacío. Lo repetí con `bash`. Al menos sirvió para ver que la validación funciona.
- **Lo que no he hecho**: no he añadido ninguna gráfica (el *Deliver* ac
651bf45 docs: add S2 ex9 section to PROMPTS.md
1bb83f2 docs: add ex9 GOP explorer results
3cd423e docs: document POST /video/gop and /video/gop-encode in README
cedee89 feat(api): add POST /video/gop and POST /video/gop-encode
33f4810 feat(services): read frame types and sizes and re-encode with a fixed GOP
?? .coverage
total 320
drwxr-xr-x@ 7 juliocaballerocarrion  staff    224 Dec 21 19:34 .
drwxr-xr-x@ 3 juliocaballerocarrion  staff     96 Dec 21 19:33 ..
… (69 líneas más)
```

</details>

⏺ Sin interpretaciones y con el hueco exacto. Prueba en Docker:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; git show --stat --format='%h %s' 33f4810 cedee89 | grep -E '^[0-9a-f]{7} |tests/'; docker compose up --build -d 2>&1 | tail -1; for i in $(seq 1 30); do curl -sf localhost:8000/health >/dev/null && break; sleep 2; done; curl -s -o media/orq_ex9.mp4 -w "encode %{http_code} %{size_download}\n" -F "file=@media/bbb_20s.mp4" -F g=48 -F bf=2 localhost:8000/video/gop-encode; curl -s -F "file=@media/orq_ex9.mp4" localhost:8000/video/gop | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["sequence"][:40]); s=d["summary"]; print({k:s[k] for k in s if k!="i_positions"}, s["i_positions"])'; curl -s -o /dev/null -w "g=0: %{http_code}\n" -F "file=@media/bbb_20s.mp4" -F g=0 -F bf=2 localhost:8000/video/gop-encode; curl -s -w " %{http_code}\n" -F "file=@media/orq_bad.txt" localhost:8000/video/gop; docker compose down 2>&1 | tail -1
```

<details><summary>resultado</summary>

```text
33f4810 feat(services): read frame types and sizes and re-encode with a fixed GOP
 tests/test_video_gop.py | 196 ++++++++++++++++++++++++++++++++++++
cedee89 feat(api): add POST /video/gop and POST /video/gop-encode
 tests/test_api_video_gop.py | 156 ++++++++++++++++++++++++++++++++++++++++++++
 Container practice1-api-1 Started 
encode 200 843713
IBBPBBPBBPBPBPBPPBBPBBPBBPBBPBBPBBPBBPBB
{'total_frames': 480, 'total_size': 509248, 'by_type': {'I': {'count': 10, 'avg_size': 11904.0, 'total_size': 119040}, 'P': {'count': 240, 'avg_size': 1416.3, 'total_size': 339914}, 'B': {'count': 230, 'avg_size': 218.7, 'total_size': 50294}}, 'gop_lengths': [48, 48, 48, 48, 48, 48, 48, 48, 48, 48]} [0, 48, 96, 144, 192, 240, 288, 336, 384, 432]
g=0: 422
{"detail":"El archivo no es un vídeo válido o está corrupto."} 400
 Network practice1_default Removed
```

</details>

⏺ Coincide con la tabla byte a byte. Cierro el ej. 9.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; S=/private/tmp/claude-501/s/452707220275/scratchpad; P="$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2"
cat > $S/rev9.md <<'EOF'
He revisado el trabajo del agente trabajador sin fiarme de su resumen:

- **Commits**: 5 commits: service, endpoints, README, resultados y `PROMPTS.md`. Como en el ex8, los tests van con el service (`tests/test_video_gop.py`) y con el endpoint (`tests/test_api_video_gop.py`), no en un commit `test:` aparte.
- **Git**: limpio salvo `.coverage`; ningún vídeo ni audio en git. Los 5 JSON de `results/s2/ex9/` pesan unos 32 KB cada uno, así que se han dejado completos.
- **Tests y estilo**: `python -m pytest -q` → `575 passed, 1 skipped`; `flake8 app services tests` sin errores.
- **Docker con BBB**: `curl -F file=@media/bbb_20s.mp4 -F g=48 -F bf=2 localhost:8000/video/gop-encode` → `200`, 843 713 B, el mismo tamaño que la tabla de `S2_RESULTS.md`. Ese MP4 a `/video/gop` → secuencia `IBBPBBPBBPBPBPBPP…`, 10 I / 240 P / 230 B, I en 0, 48, 96 … 432 y `gop_lengths` todo 48: coincide byte a byte con la fila `g=48, bf=2`. `g=0` → `422`; un archivo de texto a `/video/gop` → `400`. Después, `docker compose down`.
- **Sin interpretación**: he leído la sección del Ejercicio 9 de `S2_RESULTS.md` entera. Solo hay endpoints, comandos, la tabla y datos medidos (posiciones de los I, bitrates, tiempos), sin ninguna conclusión. Al final está exactamente `### Explicación (Julio, sin IA)` con `_PENDIENTE: este párrafo lo escribe Julio sin IA._`.
- **Documentación**: `PROMPTS.md` tiene las subsecciones en orden, con *Qué tuve que arreglar a mano* vacío.

**Qué le he devuelto:** nada; no ha hecho falta ninguna ronda de corrección.

**Pendiente o dudoso (para Julio):**

- **El párrafo de explicación lo tienes que escribir tú, sin IA.**
- Al recodificar, el audio pasa de AAC a 160 kb/s a 128 kb/s, así que el tamaño del MP4 no compara solo el vídeo. Por eso el trabajador añadió la columna *Bytes de vídeo* (`summary.total_size`), que no pedía el enunciado.
- El original no es directamente comparable (Constrained Baseline y otra calidad); las filas recodificadas sí se comparan entre ellas.
- `bf` es un máximo: libx264 no siempre pone todos los B que permite.
EOF
python3 "$P/log_to_md.py" media/agent_raw/ex9.jsonl agent_logs/ex9_gop.md "S2 – Ejercicio 9: Explorador de GOP (trabajador)" && python3 $S/docs.py 9 $S/rev9.md && grep -n '^### Revisión del orquestador\|^## Ejercicio 9 \|^### Qué tuve que arreglar a mano$' PROMPTS.md | tail -3 && git add agent_logs/ex9_gop.md PROMPTS.md && git commit -q -m "docs: add ex9 agent log and orchestrator review

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git push -q origin Julio-Caballero 2>&1 | tail -2; git status -sb | head -1; H=$(git rev-parse --short HEAD); SID=$(cat media/agent_raw/ex9.sid); sed -i '' "s/^| 9 | en curso.*$/| 9 | ✅ hecho ($(date +%H:%M)) | 33f4810..$H (6) | SID $SID; sin correcciones; párrafo PENDIENTE (Julio); push OK |/" "$P/ESTADO.md"; grep '^| 9' "$P/ESTADO.md"
```

<details><summary>resultado</summary>

```text
ok
3868:## Ejercicio 9 – Explorador de GOP
3971:### Revisión del orquestador
3991:### Qué tuve que arreglar a mano
## Julio-Caballero...origin/Julio-Caballero
| 9 | ✅ hecho (19:37) | 33f4810..4347a8c (6) | SID a326aa4f-babc-4769-bbd3-df37232a526e; sin correcciones; párrafo PENDIENTE (Julio); push OK |
```

</details>

⏺ Los 7 ejercicios están hechos. Paso a la sección 2: comprobación final completa.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; source .venv/bin/activate; git status --short; git ls-files | grep -iE '\.(mp4|mkv|mov|avi|webm|aac|mp3|ac3|wav|yuv)$'; python -m pytest -q 2>&1 | tail -1; flake8 app services tests && echo FLAKE_OK
docker compose up --build -d 2>&1 | tail -1; for i in $(seq 1 30); do curl -sf localhost:8000/health >/dev/null && break; sleep 2; done
c(){ curl -s -o "$1" -w "$2 %{http_code} %{size_download}B %{time_total}s\n" "${@:3}"; }
c media/fin_chroma.mp4 chroma -F file=@media/bbb_20s.mp4 -F mode=4:2:2 localhost:8000/video/chroma
c media/fin_info.json info -F file=@media/bbb_20s.mp4 localhost:8000/video/info
c media/bbb_container.mp4 container -F file=@media/bbb.mp4 localhost:8000/video/bbb-container
c media/fin_tracks.json tracks -F file=@media/bbb_container.mp4 localhost:8000/video/tracks
c media/fin_mv.mp4 motion -F file=@media/bbb_20s.mp4 localhost:8000/video/motion-vectors
c media/fin_hist.mp4 histogram -F file=@media/bbb_20s.mp4 localhost:8000/video/histogram
c media/fin_gopenc.mp4 gop-encode -F file=@media/bbb_20s.mp4 -F g=12 -F bf=2 localhost:8000/video/gop-encode
c media/fin_gop.json gop -F file=@media/fin_gopenc.mp4 localhost:8000/video/gop
c media/fin_resize.mp4 resize-ex2 -F file=@media/bbb_20s.mp4 -F width=640 -F height=360 localhost:8000/video/resize
python3 -c 'import json; print(json.load(open("media/fin_tracks.json"))["by_type"]); print(json.load(open("media/fin_gop.json"))["sequence"][:24])'
docker compose run --rm api pytest -q 2>&1 | tail -1
docker compose down 2>&1 | tail -1
```

<details><summary>resultado</summary>

```text
?? .coverage
s1/ex3 - yuv outputs/foto_411.yuv
s1/ex3 - yuv outputs/foto_420.yuv
s1/ex3 - yuv outputs/foto_422.yuv
s1/ex3 - yuv outputs/foto_444.yuv
575 passed, 1 skipped in 12.24s
FLAKE_OK
 Container practice1-api-1 Started 
chroma 200 821649B 3.448234s
info 200 498B 0.317980s
container 200 2541008B 1.485092s
tracks 200 735B 0.562891s
motion 200 1445542B 2.798396s
histogram 200 2454495B 10.745247s
gop-encode 200 1051697B 2.607108s
gop 200 32289B 0.626821s
resize-ex2 200 1459801B 8.282539s
{'video': 1, 'audio': 3}
IBBPBBPBBPBPIPBPPBBPBBPP
520 passed, 56 skipped in 68.44s (0:01:08)
 Network practice1_default Removed
```

</details>

⏺ Todo pasa, también dentro de Docker. Ahora la nota general en `PROMPTS.md` y la copia de las instrucciones.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; grep -n '^# S2 – MPEG-4 Lab' PROMPTS.md; sed -n "$(grep -n '^# S2 – MPEG-4 Lab' PROMPTS.md | cut -d: -f1),+8p" PROMPTS.md; grep -n -i 'orquestador' PROMPTS.md | head -3
```

<details><summary>resultado</summary>

```text
2076:# S2 – MPEG-4 Lab
# S2 – MPEG-4 Lab

## Ejercicio 1 – Dar contexto a la IA

### Prompt

~~~~markdown
Hola! Te pongo en contexto rápido y luego te explico qué quiero, ¿vale?

2508:**Modo no interactivo.** Te ha lanzado otro agente (el orquestador) con `claude -p`: **no puedes hacer preguntas** y nadie va a contestar. Si algo no está claro, elige la opción más simple que cumpla el enunciado, sigue adelante y apunta la decisión en la sección *Decisiones* de `PROMPTS.md` (ver abajo). Si algo es imposible (por ejemplo, a FFmpeg le falta un códec), no lo escondas: hazlo lo mejor posible y explícalo.
2530:  - `### Prompt` → escribe **solo** la línea `<!-- PROMPT_EXN -->` (con el número del ejercicio). El orquestador la sustituye por el prompt literal.
2531:  - `### Log del agente` → enlace a `agent_logs/exN_<nombre>.md` (lo genera el orquestador; usa el nombre que te indica el ejercicio).
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; cp "$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2/ORQUESTADOR.md" agent_logs/s2_orquestador_instrucciones.md; python3 - <<'EOF'
import pathlib
p = pathlib.Path("PROMPTS.md"); t = p.read_text()
h = "# S2 – MPEG-4 Lab\n"
assert t.count(h) == 1
nota = h + """
> **Cómo se hicieron los ejercicios 3 a 9.** Los ejercicios 1 y 2 los hice
> a mano con la IA. Los ejercicios 3 a 9 los hizo un **agente trabajador**
> (Claude Code en modo no interactivo, `claude -p`), lanzado y revisado por
> un **agente orquestador** (otra sesión de Claude Code) que seguía estas
> instrucciones: [`agent_logs/s2_orquestador_instrucciones.md`](agent_logs/s2_orquestador_instrucciones.md).
> En cada ejercicio, el orquestador le mandó al trabajador el prompt (que
> se copia literal en *Prompt*) y comprobó el resultado por su cuenta:
> tests, flake8, Docker con BBB y los fotogramas. Lo que revisó está en
> *Revisión del orquestador*. El log de cada trabajador está en
> `agent_logs/exN_*.md` y el del orquestador en
> [`agent_logs/s2_orquestador.md`](agent_logs/s2_orquestador.md).
> Después, Julio revisó todo y escribió *Qué tuve que arreglar a mano*.
"""
p.write_text(t.replace(h, nota))
EOF
sed -n 2076,2092p PROMPTS.md
```

<details><summary>resultado</summary>

```text
# S2 – MPEG-4 Lab

> **Cómo se hicieron los ejercicios 3 a 9.** Los ejercicios 1 y 2 los hice
> a mano con la IA. Los ejercicios 3 a 9 los hizo un **agente trabajador**
> (Claude Code en modo no interactivo, `claude -p`), lanzado y revisado por
> un **agente orquestador** (otra sesión de Claude Code) que seguía estas
> instrucciones: [`agent_logs/s2_orquestador_instrucciones.md`](agent_logs/s2_orquestador_instrucciones.md).
> En cada ejercicio, el orquestador le mandó al trabajador el prompt (que
> se copia literal en *Prompt*) y comprobó el resultado por su cuenta:
> tests, flake8, Docker con BBB y los fotogramas. Lo que revisó está en
> *Revisión del orquestador*. El log de cada trabajador está en
> `agent_logs/exN_*.md` y el del orquestador en
> [`agent_logs/s2_orquestador.md`](agent_logs/s2_orquestador.md).
> Después, Julio revisó todo y escribió *Qué tuve que arreglar a mano*.

## Ejercicio 1 – Dar contexto a la IA
```

</details>

⏺ Hago la nota neutra, para no hablar como si fuera Julio:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; python3 - <<'EOF'
import pathlib
p = pathlib.Path("PROMPTS.md"); t = p.read_text()
a = "> **Cómo se hicieron los ejercicios 3 a 9.** Los ejercicios 1 y 2 los hice\n> a mano con la IA. Los"
b = "> **Cómo se hicieron los ejercicios 3 a 9** (nota del orquestador). Los\n> ejercicios 1 y 2 los hizo Julio con la IA, de forma interactiva. Los"
assert t.count(a) == 1; t = t.replace(a, b); p.write_text(t)
EOF
sed -n 2078,2080p PROMPTS.md
```

<details><summary>resultado</summary>

```text
> **Cómo se hicieron los ejercicios 3 a 9** (nota del orquestador). Los
> ejercicios 1 y 2 los hizo Julio con la IA, de forma interactiva. Los ejercicios 3 a 9 los hizo un **agente trabajador**
> (Claude Code en modo no interactivo, `claude -p`), lanzado y revisado por
```

</details>

⏺ Ahora mi propio log:

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-"; ls -t ~/.claude/projects/*P1---Ship-it-*/*.jsonl | head -3; F=$(ls ~/.claude/projects/*P1---Ship-it-*/2b69b3d9-2c97-4cee-bb1b-57406b8c5eaa.jsonl); for s in media/agent_raw/*.sid; do grep -q "$(cat $s)" <<<"$F" && echo "ES DE UN TRABAJADOR"; done; python3 "$HOME/Desktop/Uni/Audio Coding/S2 prompts/s2/log_to_md.py" "$F" agent_logs/s2_orquestador.md "S2 – Orquestador (ejercicios 3 a 9)"; wc -l agent_logs/s2_orquestador.md; head -30 agent_logs/s2_orquestador.md
```

