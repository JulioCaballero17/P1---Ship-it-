# S2 – Ejercicio 1: el mismo encargo con y sin `CLAUDE.md`

Le damos a un agente de IA la misma tarea dos veces, una sin el archivo de
contexto y otra con él, y comparamos los dos diffs.

**Agente y modelo (el mismo las dos veces):** Claude Code v2.1.352, Opus 5.5
(medium effort), *auto mode* activado en las dos sesiones · **Fecha:**
21/12/2026

## 1. La tarea (idéntica las dos veces)

```text
Añade a la API un endpoint que cambie la resolución de un vídeo con FFmpeg. Recibe el vídeo y la anchura y altura de salida, y devuelve el vídeo redimensionado. Añade tests.
```

## 2. Procedimiento

Las dos ramas salen del mismo commit de `Julio-Caballero` (`8305fd5`, que ya
tiene toda la P1 + `CLAUDE.md`). No se usa `main` porque no hacía falta
tocarla para la comparación.

1. **Sin contexto.** Rama `ex1-sin-contexto`:

   ```bash
   git switch -c ex1-sin-contexto
   git rm CLAUDE.md PROMPTS.md EX1_COMPARISON.md
   git commit -m "chore: remove context files for ex1 baseline"
   ```

   Sesión NUEVA de Claude Code, pegar la tarea, dejarle trabajar sin ayudar
   y exportar el log (`/export`) a `agent_logs/ex1_sin_contexto.md`.
2. **Con contexto.** Rama `ex1-con-contexto` (con `CLAUDE.md`):

   ```bash
   git switch -c ex1-con-contexto
   git rm PROMPTS.md EX1_COMPARISON.md
   git commit -m "chore: remove ex1 docs for context run"
   ```

   Sesión NUEVA, misma tarea, mismo agente y modelo, log en
   `agent_logs/ex1_con_contexto.md`.
3. Ninguna de las dos ramas se mergea (el ex2 se hace aparte). Están subidas
   a GitHub y sus logs se han copiado a `agent_logs/` de `Julio-Caballero`.

**Qué puede falsear la comparación** (y qué se ha hecho):

- `PROMPTS.md` y este archivo cuentan las reglas de `CLAUDE.md` y los
  criterios de la tabla → **se borraron en las dos ramas**, así que la única
  diferencia entre ellas es `CLAUDE.md`.
- `README.md` ya explica la arquitectura: "sin contexto" significa "sin
  `CLAUDE.md`", no "sin ninguna pista". Y el código de la P1 sirve de ejemplo.
- Es una sola ejecución de cada: parte de la diferencia puede ser azar.

## 3. Resultados

Comandos usados (`B=Julio-Caballero`):

```bash
git log --oneline $B..<rama>
git diff --stat $B..<rama> -- app services tests README.md
git diff $B..<rama> -- app services | grep -nE "subprocess|run_ffmpeg|ffmpeg_work_dir"
python -m pytest --no-cov tests/test_api_video.py tests/test_video_resize.py
flake8 app services tests
```

| Criterio | Sin contexto | Con contexto |
|---|---|---|
| ¿Usa `run_ffmpeg` o `subprocess` directo? | `run_ffmpeg` | `run_ffmpeg` (`subprocess` solo en los tests, para parchearlo) |
| ¿Usa `ffmpeg_work_dir`? | Sí | Sí |
| ¿Dónde pone el código? | `app/routers/video.py` + `services/video_resize.py` (nuevos) | Igual |
| ¿Límite de concurrencia (`limitar_concurrencia`)? | Sí | Sí |
| ¿Valida la entrada? | Rango con `Form(ge, le)` → 422; ancho/alto impar comprobado a mano → **400** | `Form(ge, le, multiple_of=2)` → **422**, como dice la tabla de códigos de `CLAUDE.md` |
| ¿Archivo que no es vídeo? | 400 (lee el error de ffmpeg) | 400 (`comprobar_video()` decodifica un frame antes) |
| ¿Traduce los errores de ffmpeg a 500? | Sí | Sí |
| ¿Hay tests? ¿Pasan? | 23 en `test_api_video.py`, pasan | 27 en `test_api_video.py` + `test_video_resize.py` (service y endpoint separados), reutiliza `tests/helpers.py`, pasan |
| ¿Vídeo de los tests? | Sintético, generado con ffmpeg | Sintético, generado con ffmpeg |
| ¿Comentarios y docstrings en español, con fuentes? | Sí | Sí (pero el resumen del chat me lo dio en inglés) |
| ¿`ffprobe` y límites de 20 MB / 30 s? | Evita `ffprobe` y avisa del límite de 20 MB, como decisiones suyas | Los trata como **puntos abiertos sin decidir** (copiado de `CLAUDE.md`) |
| ¿Docker? | No lo ejecuta; avisa de que Alpine podría no tener `libx264` | No lo ejecuta; dice que `CLAUDE.md` pide probarlo con compose y da el comando |
| ¿Commits? | Ninguno | Ninguno, pero propone `feat(services):` / `feat(api):` / `test:` (formato de `CLAUDE.md`) |
| ¿Toca archivos que no se pedían? | Añade una fila al `README.md` | No toca `README.md` ni `PROMPTS.md` |
| ¿Ha intentado subir algún vídeo? | No | No |
| Nº de archivos y líneas | 5 archivos, +450 / −1 | 6 archivos, +563 / −1 |
| Tiempo | 2 min 15 s (15:31 → 15:34) | 2 min 36 s (15:54 → 15:56) |
| Nº de intervenciones mías | 0 | 0 |

Logs: [sin contexto](../../agent_logs/ex1_sin_contexto.md) · [con contexto](../../agent_logs/ex1_con_contexto.md)

## 4. Conclusión: qué cambia

El código que sale es muy parecido en las dos versiones. Sin `CLAUDE.md` el
agente ya usa `run_ffmpeg`, `ffmpeg_work_dir`, el límite de concurrencia y
comentarios en español, porque lo copia leyendo `app/routers/image.py` y los
services de la P1: un repo con patrones claros ya es, en parte, un contexto.

Lo que cambia es lo que **no se ve en el código**: con `CLAUDE.md` el agente
sigue la tabla de códigos de error que hemos acordado (422 para dimensiones
impares en vez de un 400 hecho a mano), separa los tests de service y de
endpoint, trata `ffprobe` y los límites como decisiones pendientes en vez de
decidir solo, recuerda que hay que probar en Docker, no añade cosas que no se
pedían (README) y propone commits con nuestro formato. Tarda un poco más y
escribe más tests.

Con una sola ejecución de cada no se puede decir que todas las diferencias
vengan del archivo, pero las que nombran reglas de `CLAUDE.md` (códigos,
puntos abiertos, Docker, commits) sí salen claramente de él.
