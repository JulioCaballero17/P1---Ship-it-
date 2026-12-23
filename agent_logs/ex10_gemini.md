# S2 – Ejercicio 10: Prompt battle, Gemini

- **Modelo**: Gemini Helium High, en Antigravity (Windows).
- **Prompt**: [`S2/ex10/prompt.md`](../S2/ex10/prompt.md), pegado tal cual en un chat nuevo.
- **Tiempo**: 9 min 40 s.
- **Resultado**: [`S2/ex10/gemini.patch`](../S2/ex10/gemini.patch), 4 commits:
  - `refactor(services): expose helpers and show_format flag in video_info`
  - `feat(services): add video_tracks service using ffprobe -show_streams`
  - `feat(api): add POST /video/tracks endpoint and response schemas`
  - `test: add unit and API tests for video tracks`

> Esto **no es el log completo**: el chat entero de Antigravity no está
> exportado. Lo que hay es la última parte de su mensaje final, en captura.

## Mensaje final (apartado 3, "Dudas o cosas que no me convencen")

![Final del mensaje de Gemini](../S2/ex10/gemini_mensaje_final.png)

En resumen, avisa de tres cosas:

1. Lee el título de `name` si no hay `title`, porque ffmpeg lo guarda ahí en los MP4.
2. `services/ffmpeg_runner.py` no fija `encoding="utf-8"`, y en Windows `Español` sale mal. No lo arregla para no romper `tests/test_ffmpeg_runner.py`.
3. No ha podido ejecutar `pytest` ni `flake8` porque no estaban instalados.
