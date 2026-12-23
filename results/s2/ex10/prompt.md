# S2 "MPEG-4 Lab" – Prompt battle: genera el endpoint POST /video/tracks

Trabajas en el repo `{DIR}` (y solo ahí). Es una API FastAPI "JPEG as a Service" que ya tiene endpoints de imagen y de vídeo; el vídeo lo procesa un contenedor/worker de FFmpeg a través de `services/ffmpeg_runner.py`. **Lee primero `CLAUDE.md`**: ahí están la estructura, el estilo de código y el formato de los commits.

## Enunciado del profe

> **Track counter.** Create an endpoint that reads an MP4 and says how many tracks it contains. And the type and codec of each track.

## Qué quiero

- `POST /video/tracks` en `app/routers/video.py`, que recibe el archivo en el campo `file` (multipart), como los demás `/video/*`.
- La lógica en un service nuevo `services/video_tracks.py`, usando `run_ffprobe` (ya existe) con `-show_streams` en JSON. Reutiliza lo que puedas de `services/video_info.py` sin duplicar código (si refactorizas algo, que sus tests sigan pasando).
- Respuesta con `response_model` (en `app/schemas.py`) con **exactamente** esta forma:

```json
{
  "total": 3,
  "by_type": {"video": 1, "audio": 2},
  "tracks": [
    {"index": 0, "type": "video", "codec": "h264", "codec_long_name": "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10",
     "language": null, "title": null, "channels": null, "width": 320, "height": 180},
    {"index": 1, "type": "audio", "codec": "aac", "codec_long_name": "AAC (Advanced Audio Coding)",
     "language": "spa", "title": null, "channels": 1, "width": null, "height": null}
  ]
}
```

  - Cada pista lleva siempre los 9 campos; los que no aplican van a `null` (`channels` solo en audio, `width`/`height` solo en vídeo).
  - `language`: el tag `language` de la pista; `null` si no tiene o si es `"und"`.
  - `title`: el tag `title` de la pista (si no hay, `null`).
  - `by_type`: cuántas pistas hay de cada tipo, solo los tipos presentes.
- Errores como en `/video/info`: archivo que no es un vídeo válido (texto, bytes aleatorios, vacío) → `400` con `{"detail": ...}`; sin archivo → `422`; los fallos/timeouts del worker como ya hace `/video/info`.
- Tests con vídeos sintéticos (mira `tests/helpers.py` y `tests/conftest.py`, p. ej. la fixture `ffmpeg_de_verdad`): al menos un MP4 con 1 vídeo + 2 audios, uno sin audio, y los errores. Nada de Big Buck Bunny: en este entorno no hay vídeos en `media/` ni Docker; usa solo vídeos sintéticos y el ffmpeg/ffprobe local.

## Reglas

- `python -m pytest -q` y `flake8 app services tests` tienen que pasar al terminar. Ojo: **antes de empezar ya falla un test**, `tests/test_video_container.py::test_mp4_con_cuatro_pistas`, por la versión de ffmpeg de este entorno; no es tuyo, no lo toques.
- No toques `README.md`, `PROMPTS.md`, `S2_RESULTS.md` ni `agent_logs/`: solo código y tests.
- Commits pequeños con el formato de `CLAUDE.md` en la rama `main` de este repo (no hay remoto: no hagas push).
- No uses internet ni mires otros directorios fuera de `{DIR}`.
- Hazlo tú solo de principio a fin, sin preguntar nada.

Al terminar, responde con: (1) qué has hecho y la lista de commits, (2) la salida final de `pytest -q` (última línea) y de `flake8`, (3) dudas o cosas que no te convencen.
