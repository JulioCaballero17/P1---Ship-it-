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
cat "$P/comun_trabajador.md" "$P/ex${N}_prompt.md" > "media/agent_raw/prompt_ex${N}.md"
SID=$(uuidgen | tr 'A-Z' 'a-z'); echo "$SID" > "media/agent_raw/ex${N}.sid"
RAW="media/agent_raw/ex${N}.jsonl"
python3 -c 'import json,sys; print(json.dumps({"type":"orchestrator_prompt","text":open(sys.argv[1]).read()}))' "media/agent_raw/prompt_ex${N}.md" >> "$RAW"
claude -p "$(cat "media/agent_raw/prompt_ex${N}.md")" \
  --session-id "$SID" --permission-mode auto \
  --disallowedTools "Bash(git push*)" "Bash(git switch*)" "Bash(git checkout*)" "Bash(git reset*)" "Bash(git rebase*)" \
  --output-format stream-json --verbose >> "$RAW" 2>> "media/agent_raw/ex${N}.err"
```

- El trabajador puede tardar 10-30 minutos: **lánzalo en segundo plano** (opción de ejecutar en background de tu herramienta Bash) y comprueba cada 1-2 minutos (`sleep 90`, `tail -c 1500 "$RAW"`, `wc -l "$RAW"`) hasta que aparezca una línea con `"type":"result"`. No leas el log entero: gasta mucho contexto.
- Si el resultado trae un error de **límite de uso** (usage limit, rate limit, 429, "limit reached"…): no reintentes en bucle. Apunta en `ESTADO.md` en qué ejercicio y paso te has quedado, con el `SID`, y termina.

### 1.2 Revisar (como Julio)

Comprueba tú mismo, sin fiarte del resumen del trabajador:

1. `git log --oneline` desde el inicio del ejercicio: commits pequeños, con el formato de `CLAUDE.md`, en `Julio-Caballero`.
2. `git status`: sin cambios sin commitear (salvo `.coverage`) y **ningún vídeo/audio en git**: `git ls-files | grep -iE '\.(mp4|mkv|mov|avi|webm|aac|mp3|ac3|wav|yuv)$'` solo puede dar los `.yuv` de `s1/`.
3. `python -m pytest -q` y `flake8 app services tests` limpios.
4. Prueba real en Docker con BBB: `docker compose up --build -d`, el `curl` principal del ejercicio contra `localhost:8000` guardando la salida en `media/`, y `docker compose down`. Comprueba la salida (`ffprobe` si es un vídeo; para los ejercicios 3, 7 y 8 extrae un fotograma y **míralo** con Read).
5. Lo que pide el *Deliver* del enunciado (al final del prompt del ejercicio) está en `S2_RESULTS.md` y las secciones de `PROMPTS.md` existen en el orden pedido, con *Qué tuve que arreglar a mano* **vacío**.
6. Específicos:
   - Ej. 7: la subsección *Primer comando de la IA* tiene que estar en un commit **anterior** a cualquier prueba (`git log -p -- S2_RESULTS.md`) y no haber sido modificada después.
   - Ej. 9: en `S2_RESULTS.md` no puede haber ninguna interpretación de los resultados; debe estar el hueco `_PENDIENTE: este párrafo lo escribe Julio sin IA._`.

### 1.3 Devolver si está mal (máximo 2 rondas)

Si algo falla, mándale al **mismo** trabajador un mensaje concreto (qué falla, el comando y su output) y deja que lo arregle él:

```bash
MSG="..."   # en español, concreto
python3 -c 'import json,sys; print(json.dumps({"type":"orchestrator_prompt","text":sys.argv[1]}))' "$MSG" >> "$RAW"
claude -p "$MSG" --resume "$(cat media/agent_raw/ex${N}.sid)" --permission-mode auto \
  --disallowedTools "Bash(git push*)" "Bash(git switch*)" "Bash(git checkout*)" "Bash(git reset*)" "Bash(git rebase*)" \
  --output-format stream-json --verbose >> "$RAW" 2>> "media/agent_raw/ex${N}.err"
```

Después de 2 rondas, si sigue mal, no insistas: déjalo apuntado y pasa al siguiente.

### 1.4 Documentar y cerrar el ejercicio

1. Log legible: `python3 "$P/log_to_md.py" "$RAW" agent_logs/<nombre que dice el ejercicio>.md "S2 – Ejercicio N: <nombre> (trabajador)"`.
2. En `PROMPTS.md`, sustituye la línea `<!-- PROMPT_EXN -->` por el prompt literal que se mandó (`media/agent_raw/prompt_exN.md`) dentro de un bloque `~~~~markdown` … `~~~~` (hazlo con un pequeño script de Python, no copiándolo a mano). Si mandaste mensajes de corrección, añádelos debajo con el título `Mensajes de corrección del orquestador`.
3. Añade en `PROMPTS.md`, justo antes de *Qué tuve que arreglar a mano*, una subsección `### Revisión del orquestador` con: qué comprobaste (con resultado), qué le devolviste al trabajador y por qué, y qué queda pendiente o dudoso. Escribe en primera persona del orquestador ("he comprobado…"), nunca como si fuera Julio.
4. Commit (`docs: add exN agent log and orchestrator review`) con los archivos por su nombre, y `git push origin Julio-Caballero`. Si el push falla, sigue igualmente y anótalo.
5. Actualiza `"$P/ESTADO.md"`: ejercicio N hecho (o con problemas), hora, commits, `SID`.

## 2. Al terminar todos

1. Comprobación final completa (sección 1.2, puntos 2-4) con todo junto, y `docker compose down`.
2. Asegúrate de que la primera vez que sale el orquestador en `PROMPTS.md` haya una nota general (debajo de `# S2 – MPEG-4 Lab` o al principio del ejercicio 3) que diga que **los ejercicios 3-9 los hizo un agente trabajador (Claude Code en modo `-p`) lanzado y revisado por un agente orquestador (otra sesión de Claude Code) siguiendo `ORQUESTADOR.md`**, y que Julio revisó todo después. Copia `ORQUESTADOR.md` a `agent_logs/s2_orquestador_instrucciones.md` y enlázalo ahí.
3. Tu propio log: busca tu transcript (el `.jsonl` más reciente en `~/.claude/projects/` cuya carpeta contenga `P1---Ship-it-` y que no sea de ningún `SID` de los trabajadores) y conviértelo con `log_to_md.py` a `agent_logs/s2_orquestador.md`. Si no lo encuentras, apúntalo en `ESTADO.md` (Julio hará `/export`).
4. Commit y push.
5. Escribe en `"$P/ESTADO.md"` un resumen final para Julio:
   - tabla ejercicio → estado, commits, problemas;
   - **lo que le toca a él**: el párrafo del ejercicio 9 (sin IA), revisar y escribir *Qué tuve que arreglar a mano* de cada ejercicio (con la revisión del orquestador como base), el ejercicio 10 (prompt battle con otra IA), y revisar todo antes de entregar;
   - cualquier decisión importante que deba conocer.

## 3. Reglas

- No hagas preguntas, no esperes respuestas. Ante la duda, la opción más simple que cumpla el enunciado, y anótala.
- Nunca: push a otra rama que no sea `Julio-Caballero`, tocar `main`, `git push --force`, borrar ramas, subir vídeos/audios, cambiar los límites salvo lo que pide el ejercicio 5, escribir el párrafo del ejercicio 9.
- Para uvicorn y `docker compose down` cuando acabes de usarlos (comparten el puerto 8000).
- Si el contexto se te llena, apóyate en `ESTADO.md` para no perder el hilo.
