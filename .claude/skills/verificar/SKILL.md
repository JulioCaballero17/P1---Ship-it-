---
name: verificar
description: Comprueba que el repo está listo para una Pull Request (tests, estilo, Docker, archivos prohibidos y enlaces). Úsala antes de dar por terminado un cambio.
---

Ejecuta cada paso y enseña su output. No arregles nada sin decirlo.

1. `python -m pytest -q` y `flake8 app services tests`.
2. `git ls-files | grep -iE '\.(mp4|mkv|mov|avi|webm|aac|mp3|ac3|wav|yuv|ts|m4s)$'`: solo pueden salir los `.yuv` de `s1/`.
3. Si el cambio toca ffmpeg o el worker: `docker compose up --build -d`, el `curl` del endpoint con `media/bbb_20s.mp4`, ffprobe de la salida y `docker compose down`.
4. Los enlaces de los `.md` que has tocado llevan a archivos que existen.
5. Resultado en tres listas: **pasa**, **falla** y **no comprobado** (con el motivo). Lo que no hayas ejecutado va en la tercera, nunca en la primera.
