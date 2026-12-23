# S2 · Ejercicio 5 – El contenedor de BBB (1 vídeo + 3 audios)

> **The BBB container.** Cut BBB into a 20 seconds video. Export its audio as AAC mono, as MP3 stereo with a lower bitrate, and as AC3. Package the video + the 3 audio tracks in a single .mp4 with FFmpeg.
>
> **Deliver:** endpoint + ffprobe output of the final MP4 showing 4 tracks

| Qué se entrega | Dónde está |
|---|---|
| Endpoint | `POST /video/bbb-container` · [`app/routers/video.py`](../../app/routers/video.py) · [`services/video_container.py`](../../services/video_container.py) |
| Tests | [`test_video_container.py`](../../tests/test_video_container.py) · [`test_api_video_container.py`](../../tests/test_api_video_container.py) |
| Salida de ffprobe con las 4 pistas | [resultado](#resultado) |
| Captura | [`ex5_container.png`](ex5_container.png) |
| Prompt, revisión y verificación | [PROMPTS.md, ejercicio 5 del S2](../../PROMPTS.md#ejercicio-5--el-contenedor-de-bbb-1-vídeo--3-audios) |
| Log del agente | [`ex5_container.md`](../../agent_logs/ex5_container.md) |

Endpoint: `POST /video/bbb-container` (`file` y, opcional, `start` en
segundos, por defecto 0). Recorta el vídeo a **20 s** y devuelve un MP4 con
**4 pistas** (`services/video_container.py`). Entrada: Big Buck Bunny
**completo** (`media/bbb.mp4`, 62 MB). Para que quepa, las rutas
`/video/` tienen ahora su propio límite de subida, **100 MB**
(`MAX_VIDEO_UPLOAD_BYTES`); el resto de la API sigue con 20 MB (ver
`app/limites.py`). Por eso la fila de `bbb.mp4 → 413` del ex4 ya no vale.

| Pista | Qué | Cómo |
|---|---|---|
| 0 | vídeo H.264 original, **sin recodificar** | `-c:v copy` |
| 1 | audio AAC **mono**, 64 kb/s (por defecto) | `-c:a:0 aac -ac:a:0 1 -b:a:0 64k` |
| 2 | audio MP3 **estéreo**, 96 kb/s (el original es AAC estéreo a 160 kb/s) | `-c:a:1 libmp3lame -ac:a:1 2 -b:a:1 96k` |
| 3 | audio AC-3 (Dolby Digital) estéreo, 192 kb/s | `-c:a:2 ac3 -ac:a:2 2 -b:a:2 192k` |

El ffmpeg de Alpine (contenedor `ffmpeg`) tiene los tres encoders; no ha
hecho falta cambiar nada:

```text
$ docker compose run --rm --entrypoint ffmpeg ffmpeg -hide_banner -encoders | grep -E " (aac|libmp3lame|ac3|ac3_fixed) "
 A....D aac                  AAC (Advanced Audio Coding)
 A....D ac3                  ATSC A/52A (AC-3)
 A....D ac3_fixed            ATSC A/52A (AC-3) (codec ac3)
 A....D libmp3lame           libmp3lame MP3 (MPEG audio layer 3) (codec mp3)
```

## El comando final (uno solo)

Lo que ejecuta el worker con `start=0` (`entrada` y `salida.mp4` están en
la carpeta de la petición, en el volumen):

```text
ffmpeg -y -ss 0.000 -i entrada -t 20 \
  -map 0:v:0 -map 0:a:0 -map 0:a:0 -map 0:a:0 \
  -c:v copy \
  -c:a:0 aac        -ac:a:0 1 -b:a:0 64k \
    -metadata:s:a:0 "title=AAC mono"             -metadata:s:a:0 language=eng -disposition:a:0 default \
  -c:a:1 libmp3lame -ac:a:1 2 -b:a:1 96k \
    -metadata:s:a:1 "title=MP3 estéreo 96 kb/s"  -metadata:s:a:1 language=eng -disposition:a:1 0 \
  -c:a:2 ac3        -ac:a:2 2 -b:a:2 192k \
    -metadata:s:a:2 "title=AC3 estéreo 192 kb/s" -metadata:s:a:2 language=eng -disposition:a:2 0 \
  salida.mp4
```

- `-ss` **antes** de `-i`: salta (rápido) al fotograma clave anterior a
  `start`. `-t 20` **después** de `-i`: duración de la salida.
- Cada `-map` crea una pista de salida: `0:a:0` tres veces = tres pistas
  de audio a partir del mismo audio original.
- `a:N` en `-c:a:N`, `-b:a:N`, `-ac:a:N`, `-metadata:s:a:N` y
  `-disposition:a:N` es la N-ésima pista de audio **de salida**.
- `-disposition`: solo el AAC queda como pista "por defecto" (sin esto
  ffmpeg marcaba las tres).

## Resultado

```text
$ curl -s -o media/bbb_container.mp4 -F "file=@media/bbb.mp4" http://localhost:8000/video/bbb-container
HTTP 200, 2541520 bytes, 0.27 s (local) / 1.82 s (Docker, worker con 1 CPU)
```

`ffprobe -hide_banner media/bbb_container.mp4`:

```text
[mov,mp4,m4a,3gp,3g2,mj2 @ 0x7b6b01c000] UDTA parsing failed retrying raw
    Last message repeated 2 times
Input #0, mov,mp4,m4a,3gp,3g2,mj2, from 'media/bbb_container.mp4':
  Metadata:
    major_brand     : isom
    minor_version   : 512
    compatible_brands: isomdby1iso2avc1mp41
    title           : Big Buck Bunny
    artist          : Blender Foundation
    composer        : Blender Foundation
    date            : 2008
    encoder         : Lavf63.16.100
  Duration: 00:00:20.04, start: 0.000000, bitrate: 1014 kb/s
  Stream #0:0[0x1](und): Video: h264 (Constrained Baseline) (avc1 / 0x31637661), yuv420p(progressive), 320x180 [SAR 1:1 DAR 16:9], 656 kb/s, 24 fps, 24 tbr, 12288 tbn (default)
    Metadata:
      handler_name    : VideoHandler
  Stream #0:1[0x2](eng): Audio: aac (LC) (mp4a / 0x6134706D), 48000 Hz, mono, fltp, 64 kb/s (default)
    Metadata:
      handler_name    : SoundHandler
      name            : AAC mono
  Stream #0:2[0x3](eng): Audio: mp3 (mp3float) (mp4a / 0x6134706D), 48000 Hz, stereo, fltp, 96 kb/s
    Metadata:
      handler_name    : SoundHandler
      name            : MP3 estéreo 96 kb/s
  Stream #0:3[0x4](eng): Audio: ac3 (ac-3 / 0x332D6361), 48000 Hz, stereo, fltp, 192 kb/s, start 0.016000
    Metadata:
      handler_name    : SoundHandler
      name            : AC3 estéreo 192 kb/s
    Side data:
      Audio Service Type: main
```

`ffprobe -v error -show_entries stream=index,codec_type,codec_name,channels,bit_rate -of json media/bbb_container.mp4`:

```json
{
    "streams": [
        {"index": 0, "codec_name": "h264", "codec_type": "video", "bit_rate": "656143"},
        {"index": 1, "codec_name": "aac", "codec_type": "audio", "channels": 1, "bit_rate": "64059"},
        {"index": 2, "codec_name": "mp3", "codec_type": "audio", "channels": 2, "bit_rate": "96000"},
        {"index": 3, "codec_name": "ac3", "codec_type": "audio", "channels": 2, "bit_rate": "192000",
         "side_data_list": [{}]}
    ]
}
```

(JSON compactado a una línea por pista; los valores son los reales.)

Cómo leerlo:

- **4 pistas**: 1 de vídeo (`h264`) + 3 de audio (`aac` mono, `mp3`
  estéreo, `ac3` estéreo), todas de 20 s.
- **El vídeo no se ha recodificado**: mismo perfil (Constrained
  Baseline), mismo `bit_rate` (656143 b/s, el mismo número exacto que el
  `bbb_20s.mp4` del ex4) y la petición tarda 0,27 s. Recodificar 20 s de
  H.264 llevaría bastante más.
- **Títulos**: en MP4, ffmpeg guarda `title` en la caja `name` de cada
  pista, y ffprobe lo enseña como `name`. El aviso `UDTA parsing failed
  retrying raw` lo da **ffprobe al leer** cuando el título tiene 5 o más
  letras (primero intenta leerlo como texto 3GPP, falla y lo lee en
  bruto): el título sale bien, no es un fallo del archivo.
- `start 0.016000` del AC-3: el encoder AC-3 añade un pequeño retardo
  inicial (*priming*); el contenedor lo apunta para que siga sincronizado.
- Las 3 pistas suenan igual que el original (`volumedetect` en los 20 s:
  original −26,4 dB de media; MP3 −26,9 dB y AC-3 −26,4 dB; el AAC mono,
  −24,7 dB porque la mezcla de L y R suma lo que es común a los dos
  canales).

Con `start=60` sale otro MP4 de 20,000 s exactos (4 pistas de 20 s). BBB
tiene un fotograma clave cada 0,5 s, así que un `start` entero corta
justo donde se pide aunque el vídeo se copie.

## Prueba visual

![Fotogramas 0, 240 y 479 con start=0 (arriba) y start=60 (abajo)](ex5_container.png)

`ex5_container.png`: arriba, `start=0` (el primer
fotograma es negro porque BBB empieza en negro: la luma media del
fotograma 0 del original es 16, el negro del rango limitado); abajo,
`start=60`, con el conejo ya en pantalla.

## Por qué un MP4 puede llevar varias pistas de audio

**Contenedor ≠ códec.** El **códec** (H.264, AAC, MP3, AC-3) dice cómo se
comprime una señal; el **contenedor** (MP4, MKV, MOV…) solo dice cómo se
guardan juntas varias señales ya comprimidas. Un MP4 (ISO Base Media File
Format, ISO/IEC 14496-12, derivado de QuickTime) es un árbol de cajas: en
`moov` hay una caja `trak` por pista, cada una con su tipo (`vide`,
`soun`), su descripción del códec (`avc1`, `mp4a`, `ac-3`), su idioma,
sus tiempos y la tabla de dónde están sus muestras dentro de `mdat`. El
formato no limita el número de `trak`: se pueden tener varias pistas de
audio (idiomas, comentarios del director, versiones en estéreo y 5.1…).
El reproductor elige una (la marcada `default`) y deja cambiar a las
demás. Lo único que pone el contenedor es la **lista de códecs que
admite**: MP3 va dentro de MP4 con la etiqueta `mp4a` (objectTypeIndication
de MPEG-1 Audio) y AC-3 con `ac-3` (ETSI TS 102 366, Anexo F). Por eso
`-c:v copy` funciona: el vídeo comprimido no cambia, solo se mete en un
contenedor nuevo junto a tres audios recién codificados.

## Errores

| Entrada | Respuesta |
|---|---|
| archivo vacío | 400 `El archivo está vacío.` |
| texto (`no_video.txt`) | 400 `El archivo no es un vídeo válido o está corrupto.` |
| vídeo sin audio | 400 `El vídeo no tiene audio: no hay nada que exportar a AAC, MP3 y AC3.` |
| `start=9999` | 400 `El recorte no puede empezar ahí: start=9999.0 s está fuera del vídeo (dura 596.458 s).` |
| `start=-1` | 422 |
| 101 MB | 413 `El archivo es demasiado grande (máximo 100 MB).` |
| `bbb.mp4` a `/image/resize` | 413 `... (máximo 20 MB).` (las imágenes siguen en 20 MB) |
| worker parado / sin ffmpeg / ffmpeg falla | 500 |
