# S2 · Ejercicio 2 – Resolución

> **Resolution.** Create an endpoint to change the resolution of Big Buck Bunny (FFmpeg in the backend). Free interpretation: output as you want.
>
> **Deliver:** endpoint + prompt in PROMPTS.md

| Qué se entrega | Dónde está |
|---|---|
| Endpoint | `POST /video/resize` · [`app/routers/video.py`](../../app/routers/video.py) · [`services/video_resize.py`](../../services/video_resize.py) |
| Tests | [`test_video_resize.py`](../../tests/test_video_resize.py) · [`test_api_video.py`](../../tests/test_api_video.py) |
| Captura | [`ex2_docs_video_resize.png`](ex2_docs_video_resize.png) |
| Prompt, revisión y verificación | [PROMPTS.md, ejercicio 2 del S2](../../PROMPTS.md#ejercicio-2--resolución) |
| Log del agente | [`ex2_resolution.md`](../../agent_logs/ex2_resolution.md) |

## Comando

```text
ffmpeg -y -i entrada -map 0:v:0 -map 0:a:0? -vf scale=<W>:<H>,setsar=1 -c:v libx264 -pix_fmt yuv420p -c:a aac salida.mp4
```

Se usa así:

```text
$ curl -s -o media/bbb_20s_640x360.mp4 -F "file=@media/bbb_20s.mp4" -F width=640 -F height=360 http://localhost:8000/video/resize
```

## Resultados

`media/bbb_20s.mp4` (Big Buck Bunny, 20 s, 320x180) por la API en Docker
(worker con 1 CPU). El tamaño de salida está comprobado con ffprobe:

| Pedido | Respuesta | Tamaño del MP4 | Tiempo |
|---|---|---:|---:|
| 160x90 | 200, h264 160x90 `yuv420p` + AAC | 451 846 B | 1,72 s |
| 640x360 | 200, h264 640x360 `yuv420p` | 1 459 801 B | 7,67 s |
| 960x540 | 200, h264 960x540 `yuv420p` | 2 242 078 B | 16,96 s |
| 641x360 | 422 (el ancho tiene que ser par) | — | — |
| 1280x720 | 422 (máximo 960x540) | — | — |
| `no_video.txt` | 400 `El archivo no es un vídeo válido o está corrupto.` | — | — |

**Por qué el máximo es 960x540**: en Docker, 1280x720 tardaba 26,7 s y
1920x1080 pasaba de los 30 s de espera al worker (500). El original es
320x180, así que ampliar más tampoco añade detalle.

## Captura

`/docs` con el endpoint funcionando en Docker (640x360, 200, 1 459 801 B):

![Endpoint /video/resize en /docs](ex2_docs_video_resize.png)
