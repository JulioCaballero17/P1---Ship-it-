# P2 · Ejercicio 4 – Encoding ladder

> **Encoding ladder.** Create an endpoint that generates an encoding ladder (e.g. 1080p, 720p, 480p, 360p) with bitrates you choose. Reuse your previous methods (inheritance, composition…), don't repeat code. Justify your ladder: why those resolutions and bitrates?
>
> **Deliver:** endpoint + your ladder with its justification

| Qué se entrega | Dónde está |
|---|---|
| Endpoint | `POST /video/ladder` · [`app/routers/video.py`](../../app/routers/video.py) · [`services/video_ladder.py`](../../services/video_ladder.py) |
| Tests | [`test_video_ladder.py`](../../tests/test_video_ladder.py) · [`test_api_video_ladder.py`](../../tests/test_api_video_ladder.py) |
| La ladder y su justificación | [abajo](#la-ladder) |
| Medidas | [`vmaf_por_resolucion.json`](vmaf_por_resolucion.json) · [`medir.py`](medir.py) · [`grafica.py`](grafica.py) |
| Log del agente | [`agent_logs/p2_ex4_ladder.md`](../../agent_logs/p2_ex4_ladder.md) |

## La ladder

H.264 + AAC, con un fotograma I cada 2 s en todas las versiones. La columna de calidad es de los vídeos que devolvió Docker con 20 s de Big Buck Bunny en 1080p:

| Versión | Bitrate pedido | Bitrate real | Tamaño (20 s) | VMAF |
|---|---:|---:|---:|---:|
| 1080p | 4000 kb/s | 4336 kb/s | 11 200 400 B | 95,6 |
| 720p | 1800 kb/s | 1945 kb/s | 5 210 248 B | 89,2 |
| 480p | 800 kb/s | 862 kb/s | 2 498 156 B | 78,4 |
| 360p | 350 kb/s | 373 kb/s | 1 272 822 B | 61,5 |

![Qué resolución se ve mejor con cada bitrate](ladder.png)

### Por qué estos bitrates

Con pocos datos, una resolución grande se llena de bloques y se ve peor que una pequeña bien codificada y ampliada. Con muchos, pasa lo contrario. Medimos 24 combinaciones para ver dónde se cruzan:

| Bitrate | Mejor | Segunda |
|---:|---|---|
| 250 kb/s | 360p (53,1) | 480p (51,9) |
| 800 kb/s | 480p (78,2) | 720p (77,7) |
| 2000 kb/s | 720p (90,1) | 1080p (89,2) |
| 4000 kb/s | 1080p (95,5) | — |

Cada escalón está donde su resolución gana o empata. Entre un escalón y el siguiente el bitrate se multiplica por unos 2,25: si estuvieran más juntos, el cambio casi no se notaría; más separados, al bajar la conexión se perdería demasiada calidad.

- **1080p a 4000:** ya da 95,5. Doblarlo a 8000 solo sube 3 puntos.
- **360p a 350:** se ve regular, pero es lo que evita que el vídeo se pare con mala conexión.

### Por qué estas resoluciones

Son tamaños 16:9 habituales y van del Full HD a lo mínimo que se ve bien en un móvil. No se amplía nunca: con un original en 720p salen tres versiones. Ampliar gasta datos sin añadir detalle.

### Comparada con la de Apple

La [guía de HLS de Apple](https://developer.apple.com/documentation/http-live-streaming/hls-authoring-specification-for-apple-devices) propone, como ejemplo, 1080p a 6000–7800, 720p a 3000–4500 y 360p a 365 kb/s. La nuestra gasta menos arriba porque está ajustada a una animación. Para imagen real, con ruido y grano, habría que volver a medir y seguramente subir.

## Cómo reutiliza el código

- `Ladder` **contiene** un `Codec`, el mismo tipo que usa `/video/convert` (ex2), y una lista de `Peldano`. Es composición.
- Los argumentos de cada salida salen de `argumentos_codec()`, que se separó de `convert_video` para no copiarla.
- El alto del original lo da `get_video_info()` (S2, ex4) y el endpoint usa `_procesar_video`, como los demás.
- Va todo en un solo comando de ffmpeg: el original se decodifica una vez y se reparte con `split`.

## Prueba en Docker

```text
curl.exe -o media/ex4_ladder.zip -F "file=@media/bbb_1080p_20s.mp4" http://localhost:8000/video/ladder
```

![Contenido del ZIP](ex4_docker.png)

Comprobado con ffprobe: 1920x1080, 1280x720, 854x480 y 640x360, 481 fotogramas y audio estéreo en los cuatro. Los fotogramas I están en las mismas posiciones: 0, 48, 96… 480.

## Qué falló y cómo se arregló

| Qué falló | Cómo se vio | Arreglo |
|---|---|---|
| La primera ladder del agente (5000 / 2800 / 1400 / 800) **estaba mal pensada**: a 800 kb/s, 480p da 78,2 y 360p, 74,5 | Al medirla con VMAF antes de justificarla | Bitrates nuevos (`1640f03`), con un 30 % menos en total |
| No cabía en los límites: 30 s y 512 MB, frente a unos 45 s y 1,3 GB | Midiendo antes de programar | `FFMPEG_TIMEOUT_LARGO` (300 s) solo para los trabajos largos, y 2 CPU y 2 GB para el contenedor de FFmpeg (`d81d83d`) |

## Límites

- Un solo vídeo, animado y de 20 segundos (del 1:00 al 1:20).
- El original ya está comprimido (8,4 Mb/s), y VMAF mide el parecido con él.
- El bitrate real sale un 6–8 % por encima del pedido.
- La petición espera a que terminen las cuatro versiones y no se ve el progreso. Eso es del ex6.
