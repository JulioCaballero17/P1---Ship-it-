# S2 · Ejercicio 9 – Explorador de GOP

> **GOP explorer.** Create an endpoint that returns the frame type sequence (I / P / B) and the size of each frame. Encode BBB with different -g and -bf values and compare. Explain what you see in one paragraph, written by you, without AI.
>
> **Deliver:** JSON or chart + your own paragraph

| Qué se entrega | Dónde está |
|---|---|
| Endpoints | `POST /video/gop` y `POST /video/gop-encode` · [`app/routers/video.py`](../../app/routers/video.py) · [`services/video_gop.py`](../../services/video_gop.py) |
| Tests | [`test_video_gop.py`](../../tests/test_video_gop.py) · [`test_api_video_gop.py`](../../tests/test_api_video_gop.py) |
| JSON | [`original`](original.json) · [`g12_bf0`](g12_bf0.json) · [`g12_bf2`](g12_bf2.json) · [`g48_bf2`](g48_bf2.json) · [`g250_bf3`](g250_bf3.json) |
| Párrafo de explicación | [explicación](#explicación) |
| Prompt, revisión y verificación | [PROMPTS.md, ejercicio 9 del S2](../../PROMPTS.md#ejercicio-9--explorador-de-gop) |
| Log del agente | [`ex9_gop.md`](../../agent_logs/ex9_gop.md) |

Endpoints:

- `POST /video/gop` (`file`): JSON con `sequence`, `frames` (`n`, `type`,
  `size`, `key_frame`, `time`) y `summary` (`total_frames`, `total_size`,
  `by_type` con `count` / `avg_size` / `total_size` de I, P y B,
  `i_positions`, `gop_lengths`).
- `POST /video/gop-encode` (`file` + `g` 1..600 + `bf` 0..16): MP4
  recodificado.

Comandos:

```text
ffprobe -v error -select_streams v:0 -show_frames -show_entries frame=pict_type,pkt_size,key_frame,best_effort_timestamp_time -print_format json entrada
ffmpeg -y -i entrada -map 0:v:0 -map 0:a:0? -c:v libx264 -g <g> -bf <bf> -sc_threshold 0 -pix_fmt yuv420p -c:a aac salida.mp4
```

Vídeo de prueba: `media/bbb_20s.mp4` (Big Buck Bunny, 20 s, 320x180,
24 fps, H.264 Constrained Baseline + AAC, 2 054 511 bytes). Todo hecho a
través de la API en Docker (`docker compose up`, el worker de FFmpeg
ejecuta ffmpeg y ffprobe):

```text
$ curl -F "file=@media/bbb_20s.mp4" -F g=12 -F bf=2 -o media/ex9_g12_bf2.mp4 http://localhost:8000/video/gop-encode
$ curl -F "file=@media/ex9_g12_bf2.mp4" -o S2/ex9/g12_bf2.json http://localhost:8000/video/gop
```

JSON completos (con la lista de fotogramas, ~32 KB cada uno):
`original.json`, `g12_bf0.json`, `g12_bf2.json`,
`g48_bf2.json`, `g250_bf3.json`.

## Resultados

- *Tamaño MP4*: el archivo entero (vídeo + audio + contenedor).
- *Bytes de vídeo*: `summary.total_size`, la suma de `pkt_size` de los
  480 fotogramas.
- Tamaños medios en bytes. GOP: valores distintos de `gop_lengths`.

| Combinación | Tamaño MP4 | Bytes de vídeo | I / P / B | Media I | Media P | Media B | GOP | Primeros 30 fotogramas |
|---|---:|---:|---|---:|---:|---:|---|---|
| original (sin recodificar) | 2 054 511 B | 1 640 359 B | 40 / 440 / 0 | 15 829,0 | 2 289,1 | — | 12 | `IPPPPPPPPPPPIPPPPPPPPPPPIPPPPP` |
| `g=12, bf=0` | 1 089 664 B | 757 257 B | 40 / 440 / 0 | 11 315,4 | 692,4 | — | 12 | `IPPPPPPPPPPPIPPPPPPPPPPPIPPPPP` |
| `g=12, bf=2` | 1 051 697 B | 717 024 B | 40 / 235 / 205 | 11 764,5 | 859,4 | 217,0 | 12 | `IBBPBBPBBPBPIPBPPBBPBBPPIBBPBB` |
| `g=48, bf=2` | 843 713 B | 509 248 B | 10 / 240 / 230 | 11 904,0 | 1 416,3 | 218,7 | 48 | `IBBPBBPBBPBPBPBPPBBPBBPBBPBBPB` |
| `g=250, bf=3` | 770 979 B | 435 826 B | 2 / 221 / 257 | 8 694,5 | 1 606,4 | 246,7 | 250, 230 | `IBBBPBBPBPBPBPBPPBBBPBBPBBBPBB` |

Posiciones de los I: original y `g=12` → 0, 12, 24, … 468;
`g=48` → 0, 48, 96, … 432; `g=250` → 0, 250.

Audio (ffprobe): el original lleva AAC a 160 874 b/s; las versiones
recodificadas, AAC a 128 190 b/s (el encoder AAC de ffmpeg por defecto).
Bitrate del vídeo según ffprobe: original 656 143 b/s, `g=12, bf=0`
302 902 b/s, `g=250, bf=3` 174 330 b/s.

Tiempos en Docker (worker con 1 CPU): `/video/gop-encode` 2,3–3,1 s por
combinación; `/video/gop` 0,6 s. `/video/gop` con `media/bbb.mp4` entero
(10 min, 14 315 fotogramas): HTTP 200 en 1,7 s, JSON de ~1 MB.

## Explicación

Lo primero que se ve es que los I son los que más pesan (unos 11 800 bytes
de media con g=12, bf=2), después van los P (unos 860) y los B son los más
pequeños (unos 220). Es lógico porque un I guarda la imagen entera, un P solo lo
que cambia respecto a un fotograma anterior y un B puede fijarse en el
anterior y en el siguiente. Al permitir B (de bf=0 a bf=2, con g=12),
casi la mitad de los P pasan a ser B y el vídeo baja un 5 %. Pero lo que más
ahorra es alargar el GOP: de g=12 a g=48 pasamos de 40 I a 10 y el vídeo
baja un 29 %. Con g=250, bf=3 es cuando menos ocupa, pero solo hay 2 I en
20 segundos: para saltar a un punto hay que decodificar desde el I anterior,
y un error puede arrastrarse hasta el siguiente I. También vemos que bf es
un máximo: en algunos trozos el encoder casi no usa B.

