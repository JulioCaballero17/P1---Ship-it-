# S2 – Ejercicio 10: Prompt battle — Claude Opus (agente)

Lanzado como subagente con el modelo **Claude Opus**, con el prompt de `results/s2/ex10/prompt.md` (idéntico para los dos; solo cambia la carpeta de trabajo), en una copia del repo sin historial en el estado tras el ex5.

- **Duración y uso**: 289 s (4 min 49 s) · 26 llamadas a herramientas · 142 753 tokens (datos del propio lanzador de agentes).
- **Código generado**: `results/s2/ex10/opus.patch`.
- La transcripción completa del agente no se pudo exportar desde la sesión; esto es su **informe final, literal**.

## Informe final del agente

**(1) Lo que he hecho**

Ya está `POST /video/tracks`. Recibe el archivo en el campo `file` (multipart) y devuelve `{total, by_type, tracks}` con la forma pedida. Cada pista lleva siempre los 9 campos. `channels` solo se rellena en audio y `width`/`height` solo en vídeo; en el resto de pistas van a `null`. `language` sale `null` si falta o vale `"und"`. `by_type` solo incluye los tipos presentes, en el orden en que aparecen.

- **Service:** `services/video_tracks.py`, con `count_tracks(datos)` (función pura) y `get_video_tracks(ruta)`. Reutiliza `probe()` de `services/video_info.py`, que ya llama a `run_ffprobe` con `-print_format json -show_streams`. Reutiliza también la conversión de valores de ffprobe a número y a texto: he hecho públicas `_a_int` → `a_int` y `_texto` → `texto`, y la excepción `SinPistaDeVideoError`.
- **Router:** en `app/routers/video.py` he sacado el flujo de `/video/info` a una función común, `_leer_con_ffprobe`. La usan `/video/info` y `/video/tracks`, así que los dos dan los mismos errores (vacío, ilegible o sin pista de vídeo → 400; timeout del worker o ffprobe no instalado → 500; sin archivo → 422). Los tests de `/video/info` siguen pasando sin tocarlos.
- **Esquemas:** `TrackOut` y `VideoTracksOut` en `app/schemas.py`. Todos los campos son obligatorios, para que siempre aparezcan.
- **Tests:** `tests/test_video_tracks.py` (14 tests: JSON escrito a mano, el comando de ffprobe con `subprocess.run` parcheado, y ffprobe de verdad) y `tests/test_api_video_tracks.py` (13 tests: MP4 con 1 vídeo + 2 audios, MKV con título, vídeo sin audio, texto y bytes aleatorios → 400, vacío → 400, sin archivo → 422, sin pista de vídeo → 400, timeout/no instalado → 500, nombre de entrada fijo y OpenAPI). En `tests/helpers.py` añade `generar_video_multipista(formato="mp4"|"matroska")`: H.264 + AAC mono (spa, título "Castellano") + AC3 estéreo.

Commits en `main` (sin push):
```
09a09fe refactor(services): make a_int and texto public in video_info for reuse
b2575fa feat(services): add video_tracks service to count and describe tracks with ffprobe
b35437e refactor(api): extract the ffprobe-only flow of /video/info into a helper
205bd16 feat(api): add POST /video/tracks to count tracks with their type and codec
```

**(2) Verificación**
- `python -m pytest -q`: `1 failed, 508 passed in 22.80s`. El único fallo es `tests/test_video_container.py::test_mp4_con_cuatro_pistas`, que ya fallaba antes de empezar. Cobertura 99,49 %.
- `flake8 app services tests`: sin salida (código 0).

**(3) Dudas**
- **El título en MP4 no se puede leer en este entorno.** ffmpeg guarda el título de la pista en una caja `name`; el ffprobe 6.1 de aquí no la lee. Según `video_container.py`, el ffmpeg del Mac sí la enseña como tag `name`. Por eso uso `title` y, si no está, `name`. La rama de `name` solo está probada con JSON escrito a mano; hay que comprobarla en el Mac o con docker compose.
- **Un archivo solo de audio (WAV, M4A) da 400 "sin pista de vídeo"**, igual que en `/video/info`, por coherencia. Si se prefiere contarlo, basta con quitar esa comprobación en `count_tracks`.
- `probe()` también pide `-show_format`; lo dejé así para no duplicar la llamada a ffprobe.
- Si ffprobe no da el tipo, `type` vale `"unknown"`; si falta `index`, uso la posición.
- No he probado con docker compose (no hay Docker aquí).
