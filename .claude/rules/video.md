---
paths:
  - "services/video_*.py"
  - "app/routers/video.py"
  - "ffmpeg/**"
---

# Vídeo y FFmpeg

- Antes de elegir un encoder, comprueba que está en el ffmpeg del contenedor: `docker compose run --rm --entrypoint ffmpeg ffmpeg -hide_banner -encoders`. Que esté en tu máquina no vale.
- Opciones del decoder, antes de `-i`. Mapea las pistas de forma explícita (`-map 0:v:0 -map 0:a:0?`).
- Al comparar, cambia una sola cosa y di qué se queda fijo (bitrate, preset, versión).
- Reutiliza los flujos comunes del router (`_procesar_video`, `_analizar_con_ffprobe`). Si no encajan, amplíalos en un `refactor:` aparte.
- Comprueba la salida con ffprobe y mira al menos un fotograma.
- Mide el tiempo en Docker con BBB 20 s y apúntalo.
