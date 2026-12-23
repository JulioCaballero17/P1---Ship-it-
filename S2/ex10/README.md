# S2 · Ejercicio 10 – Prompt battle

> **Prompt battle.** Pick one endpoint and generate it with 2 different AIs (ChatGPT, Claude, Gemini…). Compare: does it work? Lines of code? Tests passing? Time spent fixing it?
>
> **Deliver:** comparison table + your verdict

| Qué se entrega | Dónde está |
|---|---|
| Tabla comparativa | [tabla](#tabla-comparativa) |
| Veredicto | [veredicto](#veredicto) |
| Código de cada IA | [`gemini.patch`](gemini.patch) · [`opus.patch`](opus.patch) · [`haiku.patch`](haiku.patch) |
| Prompt y tests ocultos | [`prompt.md`](prompt.md) · [`test_hidden_tracks.py`](test_hidden_tracks.py) |
| Prompt, revisión y verificación | [PROMPTS.md, ejercicio 10 del S2](../../PROMPTS.md#ejercicio-10--prompt-battle) |
| Logs de los agentes | [Gemini](../../agent_logs/ex10_gemini.md) · [Opus](../../agent_logs/ex10_opus.md) · [Haiku](../../agent_logs/ex10_haiku.md) |

## Montaje

- **Endpoint elegido**: `POST /video/tracks` (el contador de pistas del ex6). Es pequeño, se puede comprobar de forma objetiva y usa la infraestructura del S2 (`run_ffprobe`, `video_info`).
- **Las IAs**: **Gemini** (Gemini Helium High, de Google) contra **Claude Opus**, de Anthropic. Como tercera referencia está **Claude Haiku**, el modelo pequeño de Anthropic. Cada una trabajó sola como agente, de principio a fin, sin ayuda.
- **Dónde corrió cada una**: Opus y Haiku, como agentes en Linux con `pytest` y `flake8`. Gemini, en Antigravity, en el Windows de Alex, sin `pytest` ni `flake8`.
- **Mismo punto de partida**: tres copias del repo en el estado tras el ex5 (commit `0c9ade5`), **sin historial de git**, para que ninguna pudiera ver la solución del ex6 que ya existe.
- **Mismo prompt** para las tres (`prompt.md`; solo cambia la carpeta). Incluye el enunciado del ex6 y el contrato JSON exacto (`total`, `by_type`, `tracks` con 9 campos), para poder comparar con los mismos tests.
- **Tests ocultos**: `test_hidden_tracks.py`, 8 tests de caja negra que solo usan HTTP. Ninguna los vio. Antes comprobé que los pasa la implementación del ex6 que ya estaba en el repo, para asegurar que son alcanzables.
- **Prueba real**: uvicorn en local (`FFMPEG_MODE=local`) y `curl` con un MP4 sintético como el del ex5 (H.264 320x180 + AAC mono + MP3 estéreo + AC3 estéreo, con títulos e idioma `eng`) y con un WAV.
- El código de cada una está en `gemini.patch`, `opus.patch` y `haiku.patch`. **No se ha mezclado con el repo**: el `/video/tracks` que se entrega sigue siendo el del ex6.

## Tabla comparativa

| | Gemini Helium High | Claude Opus | Claude Haiku |
|---|---|---|---|
| **¿Funciona?** | Sí, a la primera | Sí, a la primera | Sí, a la primera |
| MP4 tipo ex5 (4 pistas) | `200`: total 4, `{"video": 1, "audio": 3}`, h264 + aac + mp3 + ac3 | Idéntico | Idéntico |
| **Tests ocultos (8)** | **8/8** | **8/8** | **8/8** |
| **Tests propios** | 22 (11 del service + 11 de la API), todos pasan | 27 (14 + 13), todos pasan | 29 (17 + 12), todos pasan |
| Suite completa* | 503 passed, 1 skipped | 508 passed, 1 skipped | 510 passed, 1 skipped |
| flake8 | Limpio | Limpio | Limpio |
| Cobertura total | 99,50 % | 99,49 % | 99,50 % |
| **Líneas de código** (`app/` + `services/`) | +257 / −29 | +320 / −54 | +264 / −22 |
| Líneas de tests | +493 | +430 | +394 |
| Commits | 4 (1 `refactor:` aparte) | 4 (2 `refactor:` aparte) | 3 (1 `refactor:` aparte) |
| Tiempo generando** | 9 min 40 s | 4 min 49 s | 3 min 4 s |
| **Tiempo arreglándolo** | **0 min** | **0 min** | **0 min** |
| Duplica código del router | Sí: copia el bloque de `/video/info` (lectura, 400 y 500) | No: lo saca a `_leer_con_ffprobe` y lo usan los dos endpoints | Sí: copia ese mismo bloque |
| Título de las pistas en MP4 (tag `name`) | Lo lee | Lo lee | Solo mira `title` → `null` |
| WAV (solo audio) | `200` con 1 pista, como el ex6 | `400` "sin pista de vídeo" | `200` con 1 pista, como el ex6 |
| `/video/info` después del cambio | Sigue igual | Sigue igual | Sigue igual |

\* Medido en los tres con **ffmpeg 8.1**, la rama que usa el contenedor. Con ffmpeg 6.1, que no devuelve el título de las pistas, falla en los tres `test_mp4_con_cuatro_pistas` (ex5, ya fallaba en la base) y, por el mismo motivo, 2 tests de Gemini que comprueban el título.

\*\* **El tiempo de Gemini no se puede comparar directamente.** Corrió en otro entorno (Antigravity en Windows, sin `pytest` ni `flake8` instalados), así que no pudo ejecutar los tests. Opus y Haiku sí podían.

"Tiempo arreglándolo" es lo que hubo que corregir después: nada, en ninguno de los tres.

## Veredicto

Con un endpoint acotado y buen contexto (`CLAUDE.md` y un contrato JSON cerrado), **los tres aciertan**: funcionan a la primera, pasan los 8 tests ocultos y no hubo que arreglar nada. La diferencia está en los detalles.

**Nos quedamos con Gemini:**

- Es el único que se comporta como nuestro `/video/tracks` del ex6 en todo lo que hemos probado: lee los títulos de las pistas y también cuenta las de un WAV. Haiku falla en lo primero y Opus en lo segundo.
- Es el que menos código añade en `app/` y `services/`.
- No pudo ejecutar `pytest`, y lo dijo en su mensaje final en vez de dar los tests por buenos. Aun así, pasaron todos.
- Encontró un problema del repo que no le habíamos pedido buscar: `services/ffmpeg_runner.py` lee la salida de ffprobe sin fijar `encoding="utf-8"`, y en Windows los títulos con tildes o ñ salen mal. No lo tocó, para no romper los tests que comprueban esa llamada, y nos avisó.

**En qué pierde:** copia en el endpoint nuevo el bloque de lectura y errores de `/video/info`, cuando el prompt pedía no duplicar código. Ahí **Opus es mejor**, porque lo saca a una función común. También fue el más lento, con el matiz de arriba.

**Haiku** fue el más rápido y sirve para un primer borrador, pero deja los títulos vacíos y además duplica código.

Ojo con lo que mide esta batalla: es una sola ejecución de cada IA y el prompt era muy cerrado, así que los tests no las separan. Con un enunciado más abierto, las diferencias podrían ser otras.
