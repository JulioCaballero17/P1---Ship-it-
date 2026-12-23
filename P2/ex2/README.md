# P2 · Ejercicio 2 – Conversor de códecs

> **Codec converter.** Create an endpoint to convert any input video into VP8, VP9, H.265 and AV1. Let your agent build it. You review it.
>
> **Deliver:** endpoint + what the agent did and what you had to fix

| Qué se entrega | Dónde está |
|---|---|
| Endpoint | `POST /video/convert` · [`app/routers/video.py`](../../app/routers/video.py) · [`services/video_convert.py`](../../services/video_convert.py) |
| Tests | [`test_video_convert.py`](../../tests/test_video_convert.py) · [`test_api_video_convert.py`](../../tests/test_api_video_convert.py) |
| Qué hizo el agente | [abajo](#qué-hizo-la-ia) |
| Qué hubo que arreglar | [abajo](#qué-falló-y-cómo-se-arregló) |
| Log del agente | [`agent_logs/p2_ex2_convert.md`](../../agent_logs/p2_ex2_convert.md) |

## Cómo se usa

Recibe `file`, `codec` (`vp8`, `vp9`, `h265` o `av1`) y `bitrate` en kb/s (50 a 8000, por defecto 500):

```text
curl.exe -o salida.webm -F "file=@media/bbb_20s.mp4" -F "codec=av1" -F "bitrate=500" http://localhost:8000/video/convert
```

| Códec | Encoder | Contenedor | Audio | Ajustes de velocidad |
|---|---|---|---|---|
| VP8 | `libvpx` | WebM | Opus | `-deadline good -cpu-used 2` |
| VP9 | `libvpx-vp9` | WebM | Opus | `-deadline good -cpu-used 4 -row-mt 1` |
| H.265 | `libx265` | MP4 (`hvc1`) | AAC | `-preset medium` |
| AV1 | `libsvtav1` | WebM | Opus | `-preset 8 -svtav1-params lp=1` |

H.265 va en MP4 porque WebM no lo admite.

## Resultados con Big Buck Bunny (20 s, 320x180)

En Docker (worker con 1 CPU), en el Windows de Alex, a 500 kb/s:

| Códec | HTTP | Tiempo | Tamaño total | Bitrate real del vídeo |
|---|---|---:|---:|---:|
| VP8 | 200 | 7,59 s | 1 475 941 B | 482 kb/s |
| VP9 | 200 | 6,98 s | 1 436 523 B | 466 kb/s |
| H.265 | 200 | 6,15 s | 1 785 714 B | 579 kb/s |
| AV1 | 200 | 4,40 s | 1 534 574 B | 505 kb/s |

Los cuatro tienen 480 fotogramas, `yuv420p` y audio estéreo, y se decodifican enteros sin errores (comprobado con ffprobe y ffmpeg 8.1).

![Las cuatro conversiones en Docker](ex2_docker.png)

El mismo instante (17 s) en VP8, VP9, H.265 y AV1:

![Fotograma en los cuatro códecs](ex2_fotogramas.png)

## Qué hizo la IA

- Midió los encoders con 1 CPU antes de elegir los ajustes. VP9 con `-cpu-used 2` tardaba 28,5 s, demasiado cerca de los 30 s de espera al worker, y se quedó en `-cpu-used 4` (16,5 s).
- Amplió `_procesar_video` para que admita otros contenedores, en vez de copiar el bloque (`98cffdc`).
- Escribió el service (`8bcd2d0`), el endpoint (`9a86094`) y 33 tests.

## Qué falló y cómo se arregló

| Qué falló | Cómo se vio | Arreglo |
|---|---|---|
| H.265 no codificaba vídeos de **tamaño impar** | Prueba con un vídeo de 65x49 | `crop` a tamaño par (quita como mucho 1 píxel) |
| VP8, VP9 y AV1 fallaban con **audio 5.1** (`Invalid channel layout 5.1(side)`) | La misma prueba, con AC3 5.1 | `-ac 2`: se mezcla a estéreo |
| El enlace a Big Buck Bunny que dio la IA **no existía**: se descargó una página de error 404 con nombre de vídeo | Las cuatro conversiones daban `HTTP 000` | Alex lo descargó de la web oficial |
| Docker seguía con los **contenedores de la P1**, de hacía 13 días | `docker compose ps` | `docker compose up --build -d` |

Los dos primeros tienen su test (`test_real_tamano_impar_y_audio_5_1`).

## Límites

- **Un vídeo largo o grande no cabe en los 30 s de espera.** 20 s en 1080p a H.265 dan 500 por timeout. Se resuelve en el ex4, que necesita 1080p.
- **AV1 no admite vídeos de menos de 64 píxeles de lado** (es del encoder).
- **El bitrate es un objetivo.** H.265 se pasa un 16 % en este vídeo. Hay que tenerlo en cuenta en el ex3, que compara a igual bitrate.
