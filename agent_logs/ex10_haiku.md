# S2 – Ejercicio 10: Prompt battle — Claude Haiku (agente)

Lanzado como subagente con el modelo **Claude Haiku**, con el prompt de `results/s2/ex10/prompt.md` (idéntico para los dos; solo cambia la carpeta de trabajo), en una copia del repo sin historial en el estado tras el ex5.

- **Duración y uso**: 184 s (3 min 4 s) · 22 llamadas a herramientas · 141 756 tokens (datos del propio lanzador de agentes).
- **Código generado**: `results/s2/ex10/haiku.patch`.
- La transcripción completa del agente no se pudo exportar desde la sesión; esto es su **informe final, literal**.

## Informe final del agente


Hecho: `POST /video/tracks` en /home/claude/battle/haiku (rama main, sin push).

(1) Qué he hecho y commits (de más antiguo a más reciente):
- 9cea115 refactor(services): expone texto y a_int de video_info para reutilizarlos. Renombra `_texto` -> `texto` y `_a_int` -> `a_int` en services/video_info.py (solo se usaban dentro de ese archivo). Sus tests siguen pasando (35/35).
- 88084fd feat(services): resumen de pistas de un MP4 con ffprobe. Nuevo services/video_tracks.py: `probe_streams` ejecuta run_ffprobe con `-v error -print_format json -show_streams` (sin -show_format), `summarize_tracks` es la función pura (total, by_type, tracks con los 9 campos; language "und" o ausente -> null; channels solo en audio; width/height solo en vídeo) y `get_tracks` une ambas. Tests en tests/test_video_tracks.py (17 tests: JSON escrito a mano + ffprobe real con MP4 de 1 vídeo + 2 audios, MKV con título, texto plano -> FFmpegError).
- db9078c feat(api): POST /video/tracks cuenta las pistas de un vídeo. TrackOut y TracksOut en app/schemas.py; ruta en app/routers/video.py (archivo en el campo `file`, vacío -> 400, ffprobe no lo lee -> 400, FFmpegTimeoutError/FileNotFoundError -> 500 con _error_500, sin archivo -> 422). Tests en tests/test_api_video_tracks.py (12 tests).

(2) Salidas finales:
- `python -m pytest -q`: última línea `1 failed, 510 passed in 19.82s`. El fallo es el que ya existía, tests/test_video_container.py::test_mp4_con_cuatro_pistas, que no he tocado.
- `flake8 app services tests`: sin salida, exit 0.

(3) Dudas y cosas que no me convencen:
- El campo `title` no sale en MP4: el muxer MP4 no guarda el tag `title` por pista (sí lo guarda MKV). El test de MP4 lo asume como null y hay un test de MKV que sí lo lee. Si el profe espera el título en MP4, eso no se puede conseguir con ffprobe.
- `texto()` convierte también "unknown" en null, así que un título literal "unknown" o "N/A" saldría null. Caso muy raro, lo dejo así.
- Si ffprobe no da `index`, uso la posición en la lista como respaldo; si da un valor no numérico, sale null, aunque TrackOut declara `index: int`. ffprobe siempre lo da, así que es teórico.
- Un MP4 sin ninguna pista devuelve total 0 con 200 (no 400). El enunciado no lo cubre; lo he tomado como vídeo válido sin contenido.
- Queda sin trackear un `.coverage` generado por pytest, que no he commiteado.
- No he tocado README.md, PROMPTS.md, S2_RESULTS.md ni agent_logs/, ni he probado con docker compose (no hay Docker aquí, como indica el enunciado).
