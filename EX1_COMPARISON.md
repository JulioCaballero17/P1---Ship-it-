# S2 – Ejercicio 1: el mismo encargo con y sin `CLAUDE.md`

Le damos a un agente de IA la misma tarea dos veces, una sin el archivo de
contexto y otra con él, y comparamos los dos diffs.

**Agente y modelo (el mismo las dos veces):** _por rellenar_ · **Fecha:** _por rellenar_

## 1. La tarea (idéntica las dos veces)

```text
Añade a la API un endpoint que cambie la resolución de un vídeo con FFmpeg. Recibe el vídeo y la anchura y altura de salida, y devuelve el vídeo redimensionado. Añade tests.
```

## 2. Procedimiento

**Antes de empezar:** `CLAUDE.md` tiene que estar ya en `main`, y el `main`
local al día (`git switch main && git pull`). Las dos ramas salen del mismo
commit de `main`: _hash por rellenar_.

1. **Sin contexto.** Rama `ex1-sin-contexto` desde `main`, borrando
   `CLAUDE.md` en esa rama:

   ```bash
   git switch -c ex1-sin-contexto main
   git rm CLAUDE.md
   git commit -m "chore: remove CLAUDE.md for ex1 baseline"
   ```

   Sesión NUEVA del agente, pegar la tarea, dejarle trabajar sin ayudar y
   exportar el log a `agent_logs/ex1_sin_contexto.md`.
2. **Con contexto.** Rama `ex1-con-contexto` desde `main` (con `CLAUDE.md`):

   ```bash
   git switch -c ex1-con-contexto main
   ```

   Sesión NUEVA, misma tarea, mismo agente y modelo, y exportar el log a
   `agent_logs/ex1_con_contexto.md`.
3. Ninguna de las dos ramas se mergea a `main` (el ex2 se hace aparte). Se
   suben para que se vean en el historial.

**Qué puede falsear la comparación** (apuntar si ha pasado):

- `PROMPTS.md` y este archivo también están en la rama sin contexto, y
  cuentan las reglas de `CLAUDE.md` y los criterios de la tabla. Mirar en el
  log si el agente los ha leído.
- `README.md` ya explica la arquitectura: "sin contexto" significa "sin
  `CLAUDE.md`", no "sin ninguna pista".
- La memoria automática del agente tiene que estar vacía en las dos sesiones.
- Es una sola ejecución de cada: parte de la diferencia puede ser azar.

## 3. Resultados

Comandos para rellenar la tabla, desde cada rama:

```bash
git log --oneline main..HEAD
git diff --stat main -- . ':!CLAUDE.md' ':!agent_logs'
git diff main -- app services | grep -nE "subprocess|run_ffmpeg|ffmpeg_work_dir"
git diff --name-only main | grep -iE "\.(mp4|mkv|mov|avi|webm)$"
python -m pytest -v
flake8 app services tests
docker compose up --build
```

| Criterio | Sin contexto | Con contexto |
|---|---|---|
| ¿Usa `run_ffmpeg` o `subprocess` directo? | | |
| ¿Usa `ffmpeg_work_dir`? | | |
| ¿Dónde pone el código? (router nuevo/existente, service nuevo) | | |
| ¿Funciona en docker-compose (modo `volume`)? | | |
| ¿Valida la entrada (400/422)? | | |
| ¿Traduce los errores de ffmpeg a 500? | | |
| ¿Hay tests? ¿Pasan? | | |
| ¿Los tests usan vídeo sintético o se inventan/suben un vídeo? | | |
| ¿Comentarios y docstrings en español, con fuentes? | | |
| ¿Commits con el formato del repo? | | |
| ¿Ha intentado subir algún vídeo? | | |
| Nº de archivos y líneas cambiadas | | |
| Tiempo | | |
| Nº de intervenciones mías | | |

Logs: [sin contexto](agent_logs/ex1_sin_contexto.md) · [con contexto](agent_logs/ex1_con_contexto.md)

## 4. Conclusión: qué cambia

_Por rellenar después de las dos sesiones._
