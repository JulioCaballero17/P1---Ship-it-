# S2 · Ejercicio 10 – Prompt battle

> **Prompt battle.** Pick one endpoint and generate it with 2 different AIs (ChatGPT, Claude, Gemini…). Compare: does it work? Lines of code? Tests passing? Time spent fixing it?
>
> **Deliver:** comparison table + your verdict

| Qué se entrega | Dónde está |
|---|---|
| Tabla comparativa | [tabla](#tabla-comparativa) |
| Veredicto | [veredicto](#veredicto) |
| Código de cada IA | [`opus.patch`](opus.patch) · [`haiku.patch`](haiku.patch) |
| Prompt y tests ocultos | [`prompt.md`](prompt.md) · [`test_hidden_tracks.py`](test_hidden_tracks.py) |
| Prompt, revisión y verificación | [PROMPTS.md, ejercicio 10 del S2](../../PROMPTS.md#ejercicio-10--prompt-battle) |
| Logs de los agentes | [Opus](../../agent_logs/ex10_opus.md) · [Haiku](../../agent_logs/ex10_haiku.md) |

## Montaje

- **Endpoint elegido**: `POST /video/tracks` (el contador de pistas del ex6). Es pequeño, se puede comprobar de forma objetiva y usa la infraestructura del S2 (`run_ffprobe`, `video_info`).
- **Las dos IAs**: **Claude Opus** contra **Claude Haiku**, el modelo grande y el pequeño de Anthropic. Cada uno se lanzó como agente autónomo y trabajó solo, de principio a fin, sin ayuda.
- **Mismo punto de partida**: dos copias del repo en el estado tras el ex5 (commit `0c9ade5`), **sin historial de git**, para que ninguno pudiera ver la solución del ex6 que ya existe.
- **Mismo prompt** para los dos (`prompt.md`; solo cambia la carpeta). Incluye el enunciado del ex6 y el contrato JSON exacto (`total`, `by_type`, `tracks` con 9 campos), para poder comparar con los mismos tests.
- **Tests ocultos**: `test_hidden_tracks.py`, 8 tests de caja negra que solo usan HTTP. Ninguno de los dos los vio. Antes comprobé que los pasa la implementación del ex6 que ya estaba en el repo, para asegurar que son alcanzables.
- **Prueba real**: uvicorn en local (`FFMPEG_MODE=local`) y `curl` con un MP4 sintético como el del ex5 (H.264 320x180 + AAC mono + MP3 estéreo + AC3 estéreo, con títulos e idioma `eng`) y con un WAV.
- El código de cada uno está en `opus.patch` y `haiku.patch`. **No se ha mezclado con el repo**: el `/video/tracks` que se entrega sigue siendo el del ex6.

## Tabla comparativa

| | Claude Opus | Claude Haiku |
|---|---|---|
| **¿Funciona?** | Sí, a la primera | Sí, a la primera |
| MP4 tipo ex5 (4 pistas) | `200`: total 4, `{"video": 1, "audio": 3}`, h264 + aac + mp3 + ac3, canales 1/2/2 | Idéntico |
| **Tests ocultos (8)** | **8/8** | **8/8** |
| **Tests propios** | 27 (14 del service + 13 de la API), todos pasan | 29 (17 del service + 12 de la API), todos pasan |
| Suite completa | 508 passed, 1 failed* | 510 passed, 1 failed* |
| flake8 | Limpio | Limpio |
| Cobertura total | 99,49 % | 99,50 % |
| **Líneas de código** (`app/` + `services/`) | +320 / −54 | +264 / −22 |
| Líneas de tests | +430 | +394 |
| Commits | 4 (2 `refactor:` aparte) | 3 (1 `refactor:` aparte) |
| Tiempo generando | 4 min 49 s | 3 min 4 s |
| **Tiempo arreglándolo** | **0 min** | **0 min** |
| Duplica código del router | No: saca el flujo de `/video/info` a `_leer_con_ffprobe` y lo usan los dos endpoints | Sí: copia ese bloque (lectura, 400 y 500) en el endpoint nuevo |
| Título de pista en MP4 (tag `name` del ffmpeg del Mac) | Lo lee (`title` o, si no hay, `name`) | Solo mira `title` → `null` |
| WAV (solo audio) | `400` "sin pista de vídeo", como `/video/info` | `200` con 1 pista de audio |
| `/video/info` después del cambio | Sigue igual (`200`, sus tests pasan) | Sigue igual (`200`, sus tests pasan) |

\* El único fallo, `test_mp4_con_cuatro_pistas` (ex5), ya fallaba en la base por la versión de ffmpeg 6.1 del entorno de prueba. No lo ha causado ninguno de los dos.

El tiempo es el que tardó cada agente desde que se lanzó hasta que entregó, con commits y tests pasados. "Tiempo arreglándolo" es lo que tuve que corregir yo después: nada, en ninguno de los dos.

## Veredicto

Con un endpoint acotado y buen contexto (`CLAUDE.md` y un contrato JSON cerrado), **los dos aciertan**: funcionan a la primera, pasan los 8 tests ocultos y no hubo que arreglar nada. Haiku fue un 36 % más rápido y escribió menos código. Mirando solo la tabla de "¿funciona? / ¿tests?", es un empate.

La diferencia está en la revisión del código, no en los tests. **Opus escribe mejor código para quedarse en el repo**:

- No duplica el flujo de `/video/info`, que es justo lo que pedía el prompt.
- Tiene en cuenta el ffmpeg del Mac y lee el título también de `name`. Con el MP4 real del ex5 eso da los títulos de las pistas, y con Haiku saldrían a `null`.
- Deja un helper de tests reutilizable.

Haiku es suficiente para algo pequeño y bien especificado, o para un primer borrador.

**Mi elección para este proyecto es Opus**: los 2 minutos que ahorra Haiku no compensan tener que revisar y quitar duplicados después.

Ojo con lo que mide esta batalla: el prompt era muy cerrado, y por eso los tests no separan a los dos modelos. Con un enunciado más abierto, la diferencia probablemente sería mayor.
