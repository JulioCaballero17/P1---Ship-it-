# S2 · Ejercicio 4 – Información de un vídeo

> **Video info.** Create an endpoint that reads a video and returns at least 5 relevant data. Use ffprobe with JSON output: codec, profile/level, bitrate, fps, pix_fmt, duration…
>
> **Deliver:** endpoint + an example JSON response

| Qué se entrega | Dónde está |
|---|---|
| Endpoint | `POST /video/info` · [`app/routers/video.py`](../../app/routers/video.py) · [`services/video_info.py`](../../services/video_info.py) |
| Tests | [`test_video_info.py`](../../tests/test_video_info.py) · [`test_api_video_info.py`](../../tests/test_api_video_info.py) |
| Ejemplo de respuesta JSON | [respuesta real con BBB](#respuesta-real-con-mediabbb_20smp4) |
| Prompt, revisión y verificación | [PROMPTS.md, ejercicio 4 del S2](../../PROMPTS.md#ejercicio-4--información-de-un-vídeo) |
| Log del agente | [`ex4_info.md`](../../agent_logs/ex4_info.md) |

Endpoint: `POST /video/info` (`file`). Ejecuta ffprobe (en Docker, a
través del worker con un trabajo `.probe`) y devuelve un JSON:

```text
ffprobe -v error -print_format json -show_format -show_streams entrada
```

## Respuesta real con `media/bbb_20s.mp4`

```text
$ curl -s -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/info | python3 -m json.tool
```

(Misma respuesta en local y en Docker.)

```json
{
    "container": {
        "format_name": "mov,mp4,m4a,3gp,3g2,mj2",
        "format_long_name": "QuickTime / MOV",
        "duration_s": 20.011,
        "size_bytes": 2054511,
        "bit_rate": 821366,
        "nb_streams": 2
    },
    "video": {
        "codec_name": "h264",
        "codec_long_name": "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10",
        "profile": "Constrained Baseline",
        "level": 13,
        "width": 320,
        "height": 180,
        "fps": 24.0,
        "pix_fmt": "yuv420p",
        "bit_rate": 656143,
        "nb_frames": 480
    },
    "audio": {
        "codec_name": "aac",
        "sample_rate": 48000,
        "channels": 2,
        "channel_layout": "stereo",
        "bit_rate": 160874
    }
}
```

## Qué es cada campo

Contenedor (`format` de ffprobe):

- `format_name`: el **contenedor** (la "caja" que guarda las pistas, no
  cómo están comprimidas). ffprobe da la lista de formatos que entiende el
  mismo demuxer: MP4, MOV, 3GP... son todos de la familia ISO BMFF.
- `format_long_name`: el nombre largo del demuxer ("QuickTime / MOV").
- `duration_s`: duración total en segundos. 20,011 y no 20,000 porque el
  audio dura un poco más que el vídeo (20,0107 s): AAC trabaja en tramas
  de 1024 muestras y la última se rellena.
- `size_bytes`: tamaño del archivo (2 054 511 B = los 2 MB del recorte).
- `bit_rate`: bitrate **total** = tamaño x 8 / duración = 821 kb/s.
  Incluye vídeo + audio + cabeceras del contenedor (656 + 161 = 817 kb/s;
  el resto, ~4 kb/s, son las cajas del MP4).
- `nb_streams`: número de pistas (1 vídeo + 1 audio).

Vídeo (primera pista con `codec_type == "video"`):

- `codec_name` / `codec_long_name`: **H.264** = AVC = MPEG-4 Part 10, el
  códec de vídeo del estándar MPEG-4 (el "MPEG-4 Lab" del seminario).
- `profile`: **Constrained Baseline**. El perfil dice qué herramientas de
  codificación puede usar el encoder (y tiene que soportar el decoder).
  Baseline = solo fotogramas I y P (sin B), CAVLC en vez de CABAC, sin
  entrelazado; "Constrained" quita además FMO/ASO. Es el perfil más simple
  y compatible (móviles antiguos, videoconferencia). Main añade B-frames y
  CABAC; High añade la transformada 8x8 y matrices de cuantización; High
  4:2:2 / High 4:4:4 Predictive permiten más croma (ver ex3: el 4:4:4 sale
  `High 4:4:4 Predictive`, abajo).
- `level`: **13 = nivel 1.3** (ffprobe da el nivel x10). El nivel limita
  lo que el decoder tiene que aguantar: macrobloques por segundo, tamaño
  del fotograma y bitrate máximo. Nivel 1.3: hasta 11 880 MB/s y 768 kb/s
  (Baseline). Aquí: 320x180 = 20x12 = 240 MB (180 se redondea a 192 =
  12 MB de 16 píxeles) x 24 fps = 5 760 MB/s, y 656 kb/s < 768: cabe.
- `width` x `height`: 320 x 180 píxeles (16:9).
- `fps`: 24,0, calculado desde `avg_frame_rate` = "24/1" (fotogramas
  medios por segundo). Con NTSC saldría 23,976 (24000/1001).
- `pix_fmt`: **yuv420p** = Y'CbCr, submuestreo de croma **4:2:0** (Cb y
  Cr a mitad de ancho y de alto), 8 bits por muestra, "p" = planar (los
  tres planos por separado). Es lo que exige Baseline.
- `bit_rate`: bitrate de la pista de vídeo: 656 kb/s.
- `nb_frames`: 480 fotogramas = 20 s x 24 fps.

Audio (primera pista con `codec_type == "audio"`):

- `codec_name`: **AAC** (Advanced Audio Coding, perfil LC), el códec de
  audio de MPEG-4.
- `sample_rate`: 48 000 Hz (muestras por segundo y canal).
- `channels` / `channel_layout`: 2 canales, `stereo` (izquierdo y
  derecho).
- `bit_rate`: 161 kb/s.

Lo que ffprobe no da sale `null` (p. ej. un MKV no guarda `bit_rate` ni
`nb_frames` por pista; un vídeo sin audio da `"audio": null`).

## Comparación: la salida 4:4:4 del ex3

```text
$ curl -s -F "file=@media/bbb_20s_chroma_444.mp4" http://localhost:8000/video/info
"profile":"High 4:4:4 Predictive","level":12,"pix_fmt":"yuv444p","bit_rate":169208
```

El mismo vídeo recodificado en 4:4:4 cambia de perfil (libx264 lo elige
según el `pix_fmt`) y de nivel: 1.2 (libx264 elige el nivel más bajo en el
que cabe; el bitrate es mucho menor, 169 kb/s).

## Errores

| Entrada | Respuesta |
|---|---|
| archivo vacío | 400 `El archivo está vacío.` |
| texto (`no_video.txt`) | 400 `El archivo no es un vídeo válido o está corrupto.` (ffprobe sale con código 1) |
| WAV solo con audio | 400 `El archivo no tiene ninguna pista de vídeo.` |
| `bbb.mp4` (62 MB) | 413 `El archivo es demasiado grande (máximo 20 MB).` |
| sin `file` | 422 |
| worker parado / sin ffprobe | 500 |
