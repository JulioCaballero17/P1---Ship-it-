# S2 · Ejercicio 6 – Contador de pistas

> **Track counter.** Create an endpoint that reads an MP4 and says how many tracks it contains. And the type and codec of each track.
>
> **Deliver:** endpoint tested with your MP4 from exercise 5

| Qué se entrega | Dónde está |
|---|---|
| Endpoint | `POST /video/tracks` · [`app/routers/video.py`](../../app/routers/video.py) · [`services/video_tracks.py`](../../services/video_tracks.py) |
| Tests | [`test_video_tracks.py`](../../tests/test_video_tracks.py) · [`test_api_video_tracks.py`](../../tests/test_api_video_tracks.py) |
| Prueba con el MP4 del ejercicio 5 | [respuesta con 4 pistas](#con-el-mp4-del-ejercicio-5-mediabbb_containermp4-4-pistas) |
| Prompt, revisión y verificación | [PROMPTS.md, ejercicio 6 del S2](../../PROMPTS.md#ejercicio-6--contador-de-pistas) |
| Log del agente | [`ex6_tracks.md`](../../agent_logs/ex6_tracks.md) |

Endpoint: `POST /video/tracks` (`file`). Lee el archivo con
`ffprobe -v error -print_format json -show_format -show_streams` (la misma
función `probe` del ex4, `services/video_info.py`) y de la lista
`"streams"` saca cuántas pistas hay, un resumen por tipo y, de cada pista,
el tipo (`codec_type`) y el códec (`codec_name`), con idioma, título,
canales (audio) o tamaño (vídeo) si aplica (`services/video_tracks.py`).

## Con el MP4 del ejercicio 5 (`media/bbb_container.mp4`): 4 pistas

```text
$ curl -s -F "file=@media/bbb_container.mp4" http://localhost:8000/video/tracks
HTTP 200
```

```json
{
  "total": 4,
  "by_type": {
    "video": 1,
    "audio": 3
  },
  "tracks": [
    {
      "index": 0,
      "type": "video",
      "codec": "h264",
      "codec_long_name": "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10",
      "language": null,
      "title": null,
      "channels": null,
      "width": 320,
      "height": 180
    },
    {
      "index": 1,
      "type": "audio",
      "codec": "aac",
      "codec_long_name": "AAC (Advanced Audio Coding)",
      "language": "eng",
      "title": "AAC mono",
      "channels": 1,
      "width": null,
      "height": null
    },
    {
      "index": 2,
      "type": "audio",
      "codec": "mp3",
      "codec_long_name": "MP3 (MPEG audio layer 3)",
      "language": "eng",
      "title": "MP3 estéreo 96 kb/s",
      "channels": 2,
      "width": null,
      "height": null
    },
    {
      "index": 3,
      "type": "audio",
      "codec": "ac3",
      "codec_long_name": "ATSC A/52A (AC-3)",
      "language": "eng",
      "title": "AC3 estéreo 192 kb/s",
      "channels": 2,
      "width": null,
      "height": null
    }
  ]
}
```

1 vídeo H.264 + 3 audios: AAC mono, MP3 estéreo y AC3 estéreo, con el
título y el idioma (`eng`) que les puso el ex5. El título sale de la
etiqueta `name`: en MP4, ffmpeg guarda `-metadata:s:a:N title=...` en la
caja `udta/name` de la pista y ffprobe lo devuelve como `name` (en MKV
saldría como `title`; el service mira las dos). El vídeo tiene idioma
`und` (*undetermined*), que se devuelve como `null`.

## Con `media/bbb_20s.mp4`: 2 pistas

```text
$ curl -s -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/tracks
HTTP 200
```

```json
{
  "total": 2,
  "by_type": {
    "video": 1,
    "audio": 1
  },
  "tracks": [
    {
      "index": 0,
      "type": "video",
      "codec": "h264",
      "codec_long_name": "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10",
      "language": null,
      "title": null,
      "channels": null,
      "width": 320,
      "height": 180
    },
    {
      "index": 1,
      "type": "audio",
      "codec": "aac",
      "codec_long_name": "AAC (Advanced Audio Coding)",
      "language": null,
      "title": null,
      "channels": 2,
      "width": null,
      "height": null
    }
  ]
}
```

En Docker (el `ffprobe` lo ejecuta el contenedor de FFmpeg, trabajo
`.probe`) las dos respuestas son idénticas a las de local.

## Otros casos

| Entrada | Respuesta |
|---|---|
| `sin_audio.mp4` (solo vídeo) | 200, `total: 1`, `by_type: {"video": 1}` |
| `solo_audio.wav` | 200, `total: 1`, `by_type: {"audio": 1}` (`pcm_s16le`, 1 canal) |
| archivo vacío | 400 `El archivo está vacío.` |
| texto (`no_video.txt`) | 400 `El archivo no es un vídeo válido o está corrupto.` |
| sin `file` | 422 |
| worker parado / sin ffprobe | 500 |
