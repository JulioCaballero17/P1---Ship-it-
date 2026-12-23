# P2 · Ejercicio 8 – Refactor with AI

> **Refactor with AI.** Use AI to reduce and improve your code. Measure before and after: lines of code (`cloc`), test coverage and complexity (`radon`).
>
> **Deliver:** `git diff --stat` + a metrics table

| Qué se entrega | Dónde está |
|---|---|
| `git diff --stat` | [Más abajo](#git-diff---stat) |
| Tabla de métricas | [Más abajo](#métricas) |
| Comparación de respuestas | [`comparar.py`](comparar.py) |
| Log del agente | [`agent_logs/p2_ex8_refactor.md`](../../agent_logs/p2_ex8_refactor.md) |

## Métricas

| | Antes (`e1c5740`) | Después (`c2d680f`) | Cambio |
|---|---:|---:|---:|
| Código en `app` y `services` (cloc) | 2339 | 2256 | −83 (−3,5 %) |
| Código en `tests` (cloc) | 3765 | 3704 | −61 (−1,6 %) |
| `app/routers/video.py` (cloc) | 331 | 258 | −73 (−22 %) |
| Funciones con complejidad B o peor (radon) | 14 | 10 | −4 |
| Función más compleja (radon) | C (12) | B (9) | −3 |
| Complejidad media (radon) | 2,28 | 2,13 | −0,15 |
| Mantenibilidad media, sobre 100 (radon) | 69,9 | 69,9 | igual |
| Cobertura | 99,60 % | 99,59 % | igual |
| Tests | 667 pasan | 667 pasan | igual |

La cobertura baja una centésima porque hay menos líneas: las que no se prueban son las mismas 6.

## git diff --stat

```text
$ git diff --stat e1c5740 c2d680f
 app/routers/video.py          | 267 ++++++++++++++++--------------------------
 services/ffmpeg_runner.py     |  28 +++--
 services/video_container.py   |  59 ++++++----
 services/video_gop.py         |  20 ++--
 services/zigzag.py            |  53 ++++-----
 tests/helpers.py              |  19 +++
 tests/test_chroma.py          |  16 +--
 tests/test_ffmpeg_runner.py   |  21 ++--
 tests/test_resize.py          |  16 +--
 tests/test_video_chroma.py    |  19 +--
 tests/test_video_container.py |   6 +-
 tests/test_video_convert.py   |  18 +--
 tests/test_video_gop.py       |  21 +---
 tests/test_video_histogram.py |  20 +---
 tests/test_video_hls.py       |   6 +-
 tests/test_video_info.py      |  16 +--
 tests/test_video_ladder.py    |   6 +-
 tests/test_video_motion.py    |  22 +---
 tests/test_video_resize.py    |  20 +---
 tests/test_video_tracks.py    |  14 +--
 20 files changed, 262 insertions(+), 405 deletions(-)
```

## Qué cambió

- **Un solo flujo de errores en `/video`.** Había tres copias de «guardar la subida, procesarla y traducir el error a 400 o 500». Ahora está una vez, en `_entrada_temporal`, y los mensajes en la tabla `ERRORES_400`. Un error nuevo es una línea.
- **Zigzag.** Las dos funciones repetían el mismo recorrido con cuatro bucles. Ahora se calcula una vez (`POSICIONES`) y lo usan las dos.
- **Funciones largas partidas** en `video_gop.py`, `video_container.py` y `ffmpeg_runner.py`.
- **Tests.** `_proceso` estaba copiada en 11 archivos y `hay_ffmpeg` en 9. Ahora están en `tests/helpers.py`.

## ¿Sigue haciendo lo mismo?

- El cambio de la API pasó los 667 tests antes de tocar ninguno.
- El `openapi.json` es idéntico.
- 55 llamadas a la API, con Big Buck Bunny y con vídeos sin audio, sin imagen, rotos y vacíos: mismo código y mismo mensaje en todas, y los mismos bytes en 53. Las otras dos son WebM, que lleva un identificador al azar en cada archivo. En una de las dos se comprobó que el vídeo de dentro es idéntico.

## Qué no se tocó

- **Los comandos de ffmpeg.** Varios services repiten `-c:v libx264 -pix_fmt yuv420p`. Juntarlos ahorraba pocas líneas, y cada comando dejaría de leerse entero en su archivo.
- **Los comentarios.** `cloc` los cuenta aparte, y quitarlos no mejora el código.

## Qué falló y cómo se arregló

| Qué falló | Cómo se vio | Arreglo |
|---|---|---|
| `summarize_gop` seguía en C (11) tras partirla | Al volver a medir con radon | Mover también el filtro por tipo a la función nueva |
| El cambio automático de los tests dejó 17 imports sin usar | `flake8` | Quitarlos |
| Dos WebM no coincidían con los de antes | En la comparación de respuestas | No era un fallo: el código viejo tampoco repite el mismo archivo dos veces |

## Límites

- La reducción total es pequeña: el código no tenía mucho que sobrara, salvo en el router de vídeo.
- La comparación se hizo con ffmpeg 8.1 en local, no en Docker.
