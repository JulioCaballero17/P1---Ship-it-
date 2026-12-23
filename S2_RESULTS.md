# S2 – MPEG-4 Lab: resultados

## Ejercicio 3 – Chroma subsampling

Endpoint: `POST /video/chroma` (`file` + `mode` = `4:4:4` | `4:2:2` |
`4:2:0`). Devuelve un MP4 con H.264 (`libx264`) en `yuv444p` / `yuv422p` /
`yuv420p` y el audio en AAC. Comando (idéntico en los tres modos salvo
`-pix_fmt`):

```text
ffmpeg -y -i entrada -map 0:v:0 -map 0:a:0? -c:v libx264 -preset medium -crf 23 -pix_fmt <yuv444p|yuv422p|yuv420p> -c:a aac salida.mp4
```

Vídeo de prueba: `media/bbb_20s.mp4` (Big Buck Bunny, 20 s, 320x180,
24 fps, H.264 Constrained Baseline `yuv420p`, 2 054 511 bytes).

### 1. MP4 que devuelve el endpoint (en local, Mac)

```text
$ curl -s -o media/bbb_20s_chroma_444.mp4 -F "file=@media/bbb_20s.mp4" -F "mode=4:4:4" http://localhost:8000/video/chroma
```

| Modo  | Tamaño del MP4 | Bitrate total | Bitrate vídeo | Bitrate audio (AAC) | vs 4:2:0 (vídeo) |
|-------|---------------:|--------------:|--------------:|--------------------:|-----------------:|
| 4:4:4 | 757 895 B      | 303,0 kb/s    | 169,2 kb/s    | 128,1 kb/s          | 0,97 ×           |
| 4:2:2 | 821 427 B      | 328,4 kb/s    | 194,6 kb/s    | 128,1 kb/s          | 1,11 ×           |
| 4:2:0 | 772 912 B      | 309,0 kb/s    | 175,2 kb/s    | 128,1 kb/s          | 1 ×              |

En Docker (worker Alpine, 1 CPU) sale casi lo mismo: 761 439 / 821 649 /
773 134 bytes (vídeo 170,5 / 194,6 / 175,2 kb/s). La pequeña diferencia es
por la versión de libx264 y el número de hilos.

### 2. ffprobe de cada salida

```text
$ ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,profile,pix_fmt,width,height,bit_rate -of default=nw=1 media/bbb_20s_chroma_<m>.mp4
```

| Modo  | codec_name | profile               | pix_fmt | width x height | audio |
|-------|------------|-----------------------|---------|----------------|-------|
| 4:4:4 | h264       | High 4:4:4 Predictive | yuv444p | 320x180        | aac   |
| 4:2:2 | h264       | High 4:2:2            | yuv422p | 320x180        | aac   |
| 4:2:0 | h264       | High                  | yuv420p | 320x180        | aac   |

(El original es *Constrained Baseline*; libx264 elige High porque el
preset `medium` usa B-frames, CABAC y transformada 8x8, que Baseline no
permite.)

### 3. Un segundo SIN comprimir

```text
$ ffmpeg -v error -y -i media/bbb_20s.mp4 -t 1 -f rawvideo -pix_fmt <pix_fmt> media/raw_1s_<pix_fmt>.yuv
```

1 s = 24 fotogramas de 320 x 180 = 57 600 píxeles.

| Formato | Muestras Y + U + V por fotograma        | Bytes/píxel (teórico) | Teórico 1 s (24 fps) | Medido (`rawvideo`) | Bitrate crudo |
|---------|-----------------------------------------|----------------------:|---------------------:|--------------------:|--------------:|
| yuv444p | 57 600 + 57 600 + 57 600                | 3                     | 4 147 200 B          | 4 147 200 B         | 33,2 Mb/s     |
| yuv422p | 57 600 + 28 800 + 28 800 (160x180 c/u)  | 2                     | 2 764 800 B          | 2 764 800 B         | 22,1 Mb/s     |
| yuv420p | 57 600 + 14 400 + 14 400 (160x90 c/u)   | 1,5                   | 2 073 600 B          | 2 073 600 B         | 16,6 Mb/s     |

### 4. Tabla resumen

| Modo  | Crudo 1 s   | Proporción cruda | MP4 H.264 (solo vídeo, bitrate) | Proporción H.264 | Compresión (crudo / H.264) |
|-------|------------:|-----------------:|--------------------------------:|-----------------:|---------------------------:|
| 4:4:4 | 4 147 200 B | 3 (2,00 ×)       | 169,2 kb/s                      | 0,97 ×           | ≈ 196 : 1                  |
| 4:2:2 | 2 764 800 B | 2 (1,33 ×)       | 194,6 kb/s                      | 1,11 ×           | ≈ 114 : 1                  |
| 4:2:0 | 2 073 600 B | 1,5 (1 ×)        | 175,2 kb/s                      | 1 ×              | ≈ 95 : 1                   |

**Experimento extra** (no es el endpoint; solo vídeo, `-an`, para entender
el 4:4:4): libx264 guarda sus opciones dentro del stream (`strings
salida.mp4 | grep chroma_qp_offset`). Con el MISMO comando usa
`chroma_qp_offset=-2` en 4:2:0 y 4:2:2, pero **`+4` en 4:4:4**: x264 suma
+6 al QP del croma cuando el croma va en 4:4:4. Si se fuerza el mismo
offset efectivo (−2) en los tres (`-x264-params chroma-qp-offset=-6` solo
para 4:4:4):

| Modo  | MP4 solo vídeo, ajustes por defecto | Con el mismo `chroma_qp_offset` (−2) |
|-------|------------------------------------:|-------------------------------------:|
| 4:4:4 | 428 795 B (0,97 ×)                  | 536 405 B (**1,21 ×**)               |
| 4:2:2 | 492 327 B (1,11 ×)                  | 492 327 B (1,11 ×)                   |
| 4:2:0 | 443 812 B (1 ×)                     | 443 812 B (1 ×)                      |

Calidad de cada salida del endpoint frente al original (PSNR en dB,
comparando en `yuv444p`, filtro `psnr`):

| Modo  | Y     | U     | V     |
|-------|------:|------:|------:|
| 4:4:4 | 40,71 | 43,80 | 44,72 |
| 4:2:2 | 40,83 | 45,91 | 46,68 |
| 4:2:0 | 40,86 | 44,73 | 45,41 |

### Comentario

- **Crudos 3 : 2 : 1,5.** En crudo cada muestra es un byte (8 bits) y no
  hay compresión: el tamaño es solo contar muestras. La luma (Y) está
  siempre completa (1 byte/píxel). En 4:4:4, U y V también (1 + 1 + 1 = 3);
  en 4:2:2 tienen la mitad de columnas (1 + ½ + ½ = 2); en 4:2:0 la mitad
  de columnas y de filas (1 + ¼ + ¼ = 1,5). Lo medido con `-f rawvideo`
  coincide al byte con la teoría.
- **En H.264 la diferencia es mucho menor** (aquí −3 % / +11 % en vez de
  +100 % / +33 %), porque el codificador no guarda muestras sino
  **residuos cuantizados**: el croma es muy suave (poca energía en alta
  frecuencia), la predicción intra/inter lo predice casi entero, y tras la
  DCT y la cuantización casi todos sus coeficientes son 0 y CABAC los
  codifica en muy pocos bits. La mayor parte del bitrate se va en la luma
  (detalle, bordes, textura), que es igual en los tres modos. Además el
  vídeo comprime ≈ 100–200 : 1, así que lo que domina es el contenido, no
  el número de muestras.
- **Por qué aquí el 4:4:4 ocupa incluso menos que el 4:2:0**: no es porque
  sí. libx264 cuantiza el croma de 4:4:4 con 6 QP más (paso ×2), y el
  croma de BBB ya venía en 4:2:0 (ver abajo), así que los planos U/V a
  resolución completa son interpolaciones muy suaves que se predicen muy
  bien. Se ve en la PSNR: 4:4:4 tiene el PEOR croma de los tres. Con el
  mismo offset de croma el orden vuelve a ser el de la teoría (1,21 : 1,11
  : 1), aunque sigue lejos de 2 : 1,33 : 1.
- **El 4:4:4 de BBB no recupera color.** `media/bbb_20s.mp4` ya está en
  `yuv420p`: la información de color que se tiró al codificar el original
  no existe en el archivo. Pasar a `yuv444p` solo **interpola** (swscale)
  el croma de 160x90 a 320x180: más muestras, pero ninguna información
  nueva. Por eso los tres fotogramas se ven iguales y el 4:4:4 ocupa más
  bits "crudos" sin ganar calidad. Para que 4:4:4 tuviera sentido haría
  falta una fuente 4:4:4 o RGB (p. ej. un render o una captura de
  pantalla).
- **Compatibilidad.** 4:2:2 y 4:4:4 obligan a los perfiles High 4:2:2 y
  High 4:4:4 Predictive. Los decodificadores por hardware de móviles y
  navegadores solo hacen 4:2:0 (High como mucho), así que Chrome, Safari o
  Firefox normalmente no los reproducen (pantalla negra o error); VLC,
  ffplay o mpv sí, porque decodifican por software. Por eso en distribución
  se usa casi siempre 4:2:0, y 4:2:2 / 4:4:4 en producción (edición,
  chroma key, capturas de pantalla con texto de color).

### Prueba visual

El mismo instante (t = 10 s) de cada salida del endpoint
(`ffmpeg -ss 10 -i media/bbb_20s_chroma_<m>.mp4 -frames:v 1 ...`):

- `screenshots/s2/ex3_chroma_444.png`
- `screenshots/s2/ex3_chroma_422.png`
- `screenshots/s2/ex3_chroma_420.png`

Los tres se ven iguales (prado, árboles y cielo rosado, sin manchas de
color): como el original es 4:2:0, ningún modo tiene más color que otro.

## Ejercicio 4 – Información de un vídeo

Endpoint: `POST /video/info` (`file`). Ejecuta ffprobe (en Docker, a
través del worker con un trabajo `.probe`) y devuelve un JSON:

```text
ffprobe -v error -print_format json -show_format -show_streams entrada
```

### Respuesta real con `media/bbb_20s.mp4`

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

### Qué es cada campo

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

### Comparación: la salida 4:4:4 del ex3

```text
$ curl -s -F "file=@media/bbb_20s_chroma_444.mp4" http://localhost:8000/video/info
"profile":"High 4:4:4 Predictive","level":12,"pix_fmt":"yuv444p","bit_rate":169208
```

El mismo vídeo recodificado en 4:4:4 cambia de perfil (libx264 lo elige
según el `pix_fmt`) y de nivel: 1.2 (libx264 elige el nivel más bajo en el
que cabe; el bitrate es mucho menor, 169 kb/s).

### Errores

| Entrada | Respuesta |
|---|---|
| archivo vacío | 400 `El archivo está vacío.` |
| texto (`no_video.txt`) | 400 `El archivo no es un vídeo válido o está corrupto.` (ffprobe sale con código 1) |
| WAV solo con audio | 400 `El archivo no tiene ninguna pista de vídeo.` |
| `bbb.mp4` (62 MB) | 413 `El archivo es demasiado grande (máximo 20 MB).` |
| sin `file` | 422 |
| worker parado / sin ffprobe | 500 |

## Ejercicio 5 – El contenedor de BBB (1 vídeo + 3 audios)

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

### El comando final (uno solo)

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

### Resultado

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

### Prueba visual

![Fotogramas 0, 240 y 479 con start=0 (arriba) y start=60 (abajo)](screenshots/s2/ex5_container.png)

`screenshots/s2/ex5_container.png`: arriba, `start=0` (el primer
fotograma es negro porque BBB empieza en negro: la luma media del
fotograma 0 del original es 16, el negro del rango limitado); abajo,
`start=60`, con el conejo ya en pantalla.

### Por qué un MP4 puede llevar varias pistas de audio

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

### Errores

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

## Ejercicio 6 – Contador de pistas

Endpoint: `POST /video/tracks` (`file`). Lee el archivo con
`ffprobe -v error -print_format json -show_format -show_streams` (la misma
función `probe` del ex4, `services/video_info.py`) y de la lista
`"streams"` saca cuántas pistas hay, un resumen por tipo y, de cada pista,
el tipo (`codec_type`) y el códec (`codec_name`), con idioma, título,
canales (audio) o tamaño (vídeo) si aplica (`services/video_tracks.py`).

### Con el MP4 del ejercicio 5 (`media/bbb_container.mp4`): 4 pistas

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

### Con `media/bbb_20s.mp4`: 2 pistas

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

### Otros casos

| Entrada | Respuesta |
|---|---|
| `sin_audio.mp4` (solo vídeo) | 200, `total: 1`, `by_type: {"video": 1}` |
| `solo_audio.wav` | 200, `total: 1`, `by_type: {"audio": 1}` (`pcm_s16le`, 1 canal) |
| archivo vacío | 400 `El archivo está vacío.` |
| texto (`no_video.txt`) | 400 `El archivo no es un vídeo válido o está corrupto.` |
| sin `file` | 422 |
| worker parado / sin ffprobe | 500 |

## Ejercicio 7 – Macroblocks y motion vectors

### Primer comando de la IA

Escrito antes de probar nada ni de mirar la ayuda de ffmpeg (se deja tal
cual; lo que estaba mal se explica en *Qué estaba mal*):

```bash
ffmpeg -flags2 +export_mvs -debug vis_mb_type -i media/bbb_20s.mp4 \
  -vf codecview=mv=pf+bf+bb -c:v libx264 -an media/bbb_mv.mp4
```

### Qué estaba mal

Versiones: **ffmpeg 9.1** en el Mac y **ffmpeg 8.1.4** en el contenedor
(Alpine 3.24). Las dos tienen lo mismo para este ejercicio
(`codecview` con `block`, `-flags2 +export_mvs`,
`-export_side_data +venc_params`).

1. **`-debug vis_mb_type` ya no existe.** El primer comando no llega a
   arrancar:

   ```text
   [h264] [Eval] Undefined constant or missing '(' in 'vis_mb_type'
   [h264] Unable to parse "debug" option value "vis_mb_type"
   [h264] Error setting option debug to value vis_mb_type.
   Error applying decoder options: Invalid argument
   Exiting with exit code -22
   ```

   Era la forma antigua de pintar el tipo de macroblock (y `vis_qp`, `mv`
   dentro de `-debug`). FFmpeg la quitó del decoder (hace años; no he
   comprobado en qué versión exacta) y la visualización quedó en el
   filtro `codecview`. La IA (yo) se la sabía de tutoriales viejos.
2. **Quitando el `-debug`, salen vectores pero ningún bloque**:
   `codecview=mv=pf+bf+bb` solo pinta flechas. Para los macroblocks hay que
   pedirle `block=1` **y** que el decoder exporte los parámetros de cada
   bloque con `-export_side_data +venc_params`. Sin esa opción `block=1`
   no hace nada y ffmpeg no avisa (probado).
3. **Las opciones del decoder tienen que ir antes de `-i`.** Si
   `-flags2 +export_mvs` va detrás, es una opción de salida (del encoder),
   ffmpeg no da ningún error y simplemente no sale ninguna flecha
   (probado con el vídeo sintético).
4. **`bf+bb` no sirve con BBB**: es H.264 Constrained Baseline, sin
   fotogramas B (en `bbb_20s.mp4`: 40 I y 440 P). Solo hay vectores `pf`.
   Se deja `pf+bf+bb` para que funcione con vídeos que sí tengan B.
5. **Puntos fantasma por recodificar con CRF 23** (no lo vi hasta mirar
   fotogramas I). En un fotograma I del original no hay vectores, pero
   en el MP4 de salida salían puntos tenues en el cielo: libx264 codifica
   ese fotograma como B (fotograma 432 de la salida: `B`), copia los
   bloques del cielo de los vecinos (que sí llevan puntos) y, con CRF 23,
   no gasta bits en borrarlos. Con `-crf 18` casi desaparecen (y el MP4
   pasa de 0,82 a 1,45 MB). Comparación (CRF 23 / CRF 18 / sin
   recodificar), fotograma 432 (I en el original):

   ![](screenshots/s2/ex7_mv_ghost_crf.png)

6. **Lo que se ve no es "el movimiento"**: son los vectores que eligió el
   encoder para comprimir. En zonas lisas (el cielo del paneo inicial)
   hay flechas largas que no corresponden a nada que se mueva: el encoder
   escoge el bloque de referencia más barato, y en un cielo liso casi
   cualquiera vale.

### Comando final

```bash
ffmpeg -y -flags2 +export_mvs -export_side_data +venc_params \
  -i media/bbb_20s.mp4 -map 0:v:0 \
  -vf codecview=mv=pf+bf+bb:block=1 \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -an media/bbb_20s_mv.mp4
```

| Argumento | Qué hace |
|---|---|
| `-y` | Sobrescribe la salida si existe. |
| `-flags2 +export_mvs` | Opción del **decoder** (va antes de `-i`): guarda los vectores de movimiento de cada fotograma como *side data* (`AVMotionVector`: bloque, origen, destino). |
| `-export_side_data +venc_params` | Opción del decoder: exporta también los parámetros de codificación de cada bloque (posición, tamaño y QP). En H.264 FFmpeg da uno por **macroblock de 16x16**. |
| `-i …` | La entrada. |
| `-map 0:v:0` | Solo el primer vídeo (es una visualización: sin audio). |
| `-vf codecview=…` | Filtro que lee ese *side data* y lo dibuja. |
| `mv=pf+bf+bb` | Vectores hacia delante de los P (`pf`), hacia delante de los B (`bf`) y hacia atrás de los B (`bb`). Con BBB solo hay `pf`. |
| `block=1` | Dibuja el borde de cada bloque que viene en `venc_params`: la rejilla de macroblocks. |
| `-c:v libx264 -crf 18` | Hay que recodificar (los filtros trabajan con fotogramas decodificados). CRF 18 en vez de 23 para que las líneas de 1 px no se emborronen ni dejen puntos fantasma. |
| `-pix_fmt yuv420p` | 4:2:0 de 8 bits, el que reproduce cualquier navegador. |
| `-an` | Sin audio. |

**Macroblocks: qué es y qué no es la rejilla.** Es la de los macroblocks
que exporta el decoder (1 bloque de `venc_params` = 1 macroblock de
16x16), no una rejilla fija dibujada con `drawgrid`. Pero NO muestra la
partición interna de cada macroblock (16x8, 8x16, 8x8, 4x4): FFmpeg no la
exporta. En BBB la partición tampoco aporta mucho: hay unos 239 vectores
por fotograma P (9 560 bytes de *side data* / 40 bytes por vector) para
20 x 12 = 240 macroblocks, o sea, un vector por macroblock (el encoder
usó casi siempre 16x16).

Cómo leerlo: cada flecha sale del sitio del bloque en el fotograma de
referencia y la punta está en el bloque actual (apunta hacia donde se
mueve; comprobado con un cuadrado que va hacia la derecha). Un vector
cero (bloque quieto, típico de los *skip*) es un **punto** en el centro
del bloque. En los fotogramas I no hay ni flechas ni puntos.

### Resultado

Endpoint: `POST /video/motion-vectors` (`services/video_motion.py`).

| Entrada | Dónde | Respuesta |
|---|---|---|
| `media/bbb_20s.mp4` | local | 200, `video/mp4`, 1 445 550 B, 0,3 s |
| `media/bbb_20s.mp4` | Docker | 200, `video/mp4`, 1 445 542 B, 2,7 s |
| `media/bbb_60s_10s.mp4` (`-ss 60 -t 10` de BBB) | Docker | 200, 667 436 B, 1,9 s |
| `media/bbb.mp4` (BBB entero, 10 min) | Docker | 500 timeout a los 30 s |
| texto | los dos | 400 `El archivo no es un vídeo válido o está corrupto.` |
| archivo vacío | los dos | 400 `El archivo está vacío.` |
| sin `file` | local | 422 |

Salidas: `media/bbb_20s_mv_docker.mp4` y `media/bbb_60s_mv_docker.mp4` (no
se suben). `ffprobe`: `h264`, `High`, 320x180, 480 / 240 fotogramas, solo
una pista de vídeo.

Fotogramas (ampliados x2 sin suavizar para ver las líneas de 1 px):

- `screenshots/s2/ex7_mv_bunny.png`: recorte del minuto 60, fotograma 178.
  El conejo se mueve y tiene flechas largas casi verticales; las flores del
  primer plano y el cielo, quietos, solo tienen puntos.

  ![](screenshots/s2/ex7_mv_bunny.png)
- `screenshots/s2/ex7_mv_pan.png`: `bbb_20s`, fotograma 41 (paneo del
  principio). Flechas largas en el cielo liso: vectores del encoder, no
  movimiento real (ver punto 6 de arriba).

  ![](screenshots/s2/ex7_mv_pan.png)
- `screenshots/s2/ex7_mv_synthetic.png`: vídeo sintético (fondo gris
  quieto + cuadrado `testsrc` a 5 px/fotograma hacia la derecha), sin
  `block`, ampliado x4. Flechas hacia la derecha en el cuadrado, puntos
  en el fondo.

  ![](screenshots/s2/ex7_mv_synthetic.png)

Los fotogramas con más movimiento se buscaron automáticamente: se pinta
solo `codecview=mv=pf` (sin recodificar) y se cuentan los píxeles que
cambian respecto al original en cada fotograma (mediana 231 en
`bbb_20s`, máximo 2 992 en el fotograma 41).

## Ejercicio 8 – Histograma YUV

`POST /video/histogram` (`app/routers/video.py`, service
`services/video_histogram.py`). Entrada: un vídeo. Salida: MP4 de
**896x360** (H.264 High, `yuv420p`, sin audio). A la izquierda está el
vídeo (640x360) y a la derecha, para **cada fotograma**, su histograma
**Y, U, V** (256x360).

### Captura

`screenshots/s2/ex8_histogram.png`: segundo 6 de `media/bbb_20s.mp4`
(nubes rosas y árboles), sacado de la salida de **Docker**.

![](screenshots/s2/ex8_histogram.png)

### Comando

```bash
curl -F "file=@media/bbb_20s.mp4" -o media/ex8_hist_docker.mp4 \
  http://localhost:8000/video/histogram
```

Lo que ejecuta el worker (`FILTRO_HISTOGRAMA`, aquí en varias líneas):

```bash
ffmpeg -y -i entrada -filter_complex "
  [0:v:0]format=yuv420p|yuv422p|yuv444p,split=2[v][h];
  [v]scale=640:360:force_original_aspect_ratio=decrease:force_divisible_by=2,
     pad=640:360:(ow-iw)/2:(oh-ih)/2,setsar=1[izq];
  [h]histogram=display_mode=stack:level_height=108:scale_height=12:components=7[der];
  [izq][der]hstack=inputs=2,format=yuv420p[out]" \
  -map "[out]" -c:v libx264 -crf 18 -pix_fmt yuv420p -an salida.mp4
```

| Pieza | Qué hace |
|---|---|
| `format=yuv420p\|yuv422p\|yuv444p` | Hace que `histogram` reciba YUV de 8 bits. Si la entrada ya es uno de esos tres formatos (BBB es `yuv420p`), no se toca y U/V se cuentan con las muestras de croma reales. Si no, se convierte (ver abajo). |
| `split=2[v][h]` | Duplica el vídeo: una copia para mostrarlo y otra para medirlo. El histograma se mide **antes** de escalar, así cuenta los píxeles originales y no los interpolados. |
| `scale=...:force_original_aspect_ratio=decrease:force_divisible_by=2` | Hace que el vídeo quepa en 640x360 sin deformarlo, con un tamaño par. |
| `pad=640:360:(ow-iw)/2:(oh-ih)/2` | Lo centra y rellena con negro si no es 16:9. |
| `setsar=1` | Deja los píxeles cuadrados en la salida. |
| `histogram=display_mode=stack` | Pone las 3 gráficas una **debajo** de otra (`parade` las pondría en fila, y `overlay` las pintaría una encima de otra). |
| `level_height=108:scale_height=12` | Cada gráfica mide 108 px de alto, más una barra de 12 px. En total, 3 x (108 + 12) = **360**, el mismo alto que el vídeo. `hstack` lo necesita. |
| `components=7` | Máscara de bits: 1 (Y) + 2 (U) + 4 (V) = 7. El 8 sería el alfa. |
| `hstack=inputs=2` | Pone el vídeo y el histograma uno al lado del otro: 640 + 256 = 896. |
| `format=yuv420p` (al final) | `histogram` saca `yuv444p` (comprobado con ffprobe), y se pasa a 4:2:0 para que lo reproduzca cualquier navegador. |
| `-map "[out]"`, `-an` | La salida es solo lo que sale del grafo, sin audio (como en el ex7). |
| `-c:v libx264 -crf 18` | Las barras son líneas de 1 px: con más calidad se emborronan menos (el mismo motivo que en el ex7). |

### Por qué lo que se dibuja es Y, U, V y no R, G, B

`histogram` **no convierte nada**: dibuja los planos del formato de píxel
que le llega. Prueba con un vídeo rojo puro guardado en RGB (FFV1 `gbrp`),
leyendo en qué columna está el pico de cada gráfica:

| Filtro | Picos de las 3 gráficas |
|---|---|
| `histogram` (sin `format` delante) | 254, 0, 0 → son los planos RGB |
| `format=yuv420p\|yuv422p\|yuv444p,histogram` | **81, 90, 240** → Y, Cb y Cr del rojo en BT.601 (rango limitado) |

Con BBB (H.264 `yuv420p`) daría igual, porque ya es YUV. Pero con el
`format` delante el endpoint dibuja YUV con cualquier entrada. Lo
comprueban `test_real_entrada_rgb_tambien_dibuja_yuv` y
`test_real_rojo_dibuja_y_u_v`.

Las barras de escala bajo cada gráfica también lo dicen:

- la de Y va de negro a blanco;
- la de U va de verde-amarillo a azul-violeta (Cb = diferencia de azul);
- la de V va de verde a rojo-rosa (Cr = diferencia de rojo).

Si fueran R, G y B, las barras serían rojo, verde y azul.

### Cómo se lee el histograma

- **Eje X** (256 columnas): el valor de la componente, de 0 a 255, de
  izquierda a derecha.
- **Altura de cada columna**: cuántos píxeles del fotograma tienen ese
  valor. Es una escala lineal, normalizada al pico más alto de esa
  gráfica, así que solo se comparan formas, no alturas entre gráficas.
- El histograma cambia en **cada fotograma**: en el vídeo se ve moverse al
  cambiar el plano.

Medidas reales de `bbb_20s.mp4` (fotograma decodificado en `yuv420p` y
contado con numpy; p5–p95 es el rango donde cae el 90 % central):

| t | Escena | Y: media / moda / p5–p95 | U: p5–p95 (en 128 ± 16) | V: p5–p95 (en 128 ± 16) |
|---|---|---|---|---|
| 1 s | título, casi negro | 59 / 60 / 47–65 | 125–129 (100 %) | 125–131 (100 %) |
| 6 s | nubes rosas + árboles (captura) | 171 / 203 / 85–229 | 102–137 (88 %) | 102–149 (57 %) |
| 17 s | pájaro, cielo azul | 150 / 157 / 77–214 | 98–155 (46 %) | 111–148 (87 %) |

**Forma de Y (luma = brillo).** En la captura (6 s), Y está muy cargada
a la **derecha**, con un pico alto hacia 200–230: es el cielo y las nubes,
casi blancos, que ocupan media imagen. Hay una cola larga y baja hacia la
izquierda, que son los árboles, más oscuros y con mucha textura (muchos
valores distintos, pocos píxeles en cada uno). La forma de Y es la
exposición de la imagen:

- cargada a la izquierda = imagen oscura. En el título (1 s), todo Y cae
  en 47–65 y es un pico estrecho;
- cargada a la derecha = imagen clara;
- estrecha = poco contraste;
- ancha = mucho contraste.

Y nunca baja de 16 ni sube de 235 (mín. 15, máx. 237 por el redondeo del
encoder): es **rango limitado** (`tv`), donde 16 es el negro y 235 el
blanco.

**Por qué U y V se concentran alrededor de 128.** U = Cb (azul menos luma)
y V = Cr (rojo menos luma) son **diferencias de color**, con un offset de
128. Un gris (R = G = B) da U = V = 128 exactos (lo comprueba
`test_real_gris_tiene_u_y_v_en_128`). Cuanto más lejos de 128, más
saturado está el color:

- U > 128 tira a azul y U < 128 a amarillo;
- V > 128 tira a rojo y V < 128 a verde.

BBB es poco saturado (cielo claro, nubes pastel, sombras grises), así que
la mayoría de píxeles tiene poco color. En la captura, el 88 % de U está
a menos de 16 de 128 y U solo usa 102–137 de su rango (16–240), mientras
que Y usa 85–229. Aun así se ven detalles:

- V tiene un pico en **146** (> 128): son las **nubes rosas** (algo de
  rojo).
- U tiene la moda en 119 (< 128): los árboles verde-amarillos.
- A los 17 s, U se va hacia **154**: es el **cielo azul** detrás del
  pájaro.

**Relación con la compresión.** Esto explica por qué el submuestreo de
croma del ex3 apenas se nota. U y V tienen mucha menos información que Y
(un histograma estrecho quiere decir poca varianza): guardarlas a 1/4
de resolución (4:2:0) pierde poco. Y Y, que es la que tiene el detalle y
el rango, se queda entera.

### Límite de duración (Docker, worker con 1 CPU)

Hay que recodificar 896x360 a 24 fps, y el worker espera como mucho 30 s
(`FFMPEG_TIMEOUT`):

| Entrada (320x180) | Resultado | Tiempo total de la petición |
|---|---|---|
| `bbb_20s.mp4` (20 s) | 200 | 10,7 s |
| primeros 40 s de `bbb.mp4` | 200 | 21,3 s |
| primeros 60 s de `bbb.mp4` | **500** (timeout) | 30,5 s |

En local (Mac, todos los núcleos) los 20 s tardan 0,7 s.

### Errores

| Caso | Dónde | Respuesta |
|---|---|---|
| `media/no_video.txt` | local y Docker | 400 `El archivo no es un vídeo válido o está corrupto.` |
| archivo vacío | local y Docker | 400 `El archivo está vacío.` |
| sin `file` | local | 422 |
| vídeo demasiado largo (60 s) | Docker | 500 (timeout del worker) |

## Ejercicio 9 – Explorador de GOP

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
$ curl -F "file=@media/ex9_g12_bf2.mp4" -o results/s2/ex9/g12_bf2.json http://localhost:8000/video/gop
```

JSON completos (con la lista de fotogramas, ~32 KB cada uno):
`results/s2/ex9/original.json`, `g12_bf0.json`, `g12_bf2.json`,
`g48_bf2.json`, `g250_bf3.json`.

### Resultados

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

### Explicación (Julio, sin IA)

_PENDIENTE: este párrafo lo escribe Julio sin IA._

## Ejercicio 10 – Prompt battle

> **Prompt battle.** Pick one endpoint and generate it with 2 different AIs (ChatGPT, Claude, Gemini…). Compare: does it work? Lines of code? Tests passing? Time spent fixing it?
> Deliver: comparison table + your verdict

### Montaje

- **Endpoint elegido**: `POST /video/tracks` (el contador de pistas del ex6). Es pequeño, se puede comprobar de forma objetiva y usa la infraestructura del S2 (`run_ffprobe`, `video_info`).
- **Las dos IAs**: **Claude Opus** contra **Claude Haiku**, el modelo grande y el pequeño de Anthropic. Cada uno se lanzó como agente autónomo y trabajó solo, de principio a fin, sin ayuda.
- **Mismo punto de partida**: dos copias del repo en el estado tras el ex5 (commit `0c9ade5`), **sin historial de git**, para que ninguno pudiera ver la solución del ex6 que ya existe.
- **Mismo prompt** para los dos (`results/s2/ex10/prompt.md`; solo cambia la carpeta). Incluye el enunciado del ex6 y el contrato JSON exacto (`total`, `by_type`, `tracks` con 9 campos), para poder comparar con los mismos tests.
- **Tests ocultos**: `results/s2/ex10/test_hidden_tracks.py`, 8 tests de caja negra que solo usan HTTP. Ninguno de los dos los vio. Antes comprobé que los pasa la implementación del ex6 que ya estaba en el repo, para asegurar que son alcanzables.
- **Prueba real**: uvicorn en local (`FFMPEG_MODE=local`) y `curl` con un MP4 sintético como el del ex5 (H.264 320x180 + AAC mono + MP3 estéreo + AC3 estéreo, con títulos e idioma `eng`) y con un WAV.
- El código de cada uno está en `results/s2/ex10/opus.patch` y `haiku.patch`. **No se ha mezclado con el repo**: el `/video/tracks` que se entrega sigue siendo el del ex6.

### Tabla comparativa

| | Claude Opus | Claude Haiku |
|---|---|---|
| **¿Funciona?** | Sí, a la primera | Sí, a la primera |
| MP4 tipo ex5 (4 pistas) | `200`: total 4, `{"video": 1, "audio": 3}`, h264 + aac + mp3 + ac3, canales 1/2/2 | Idéntico |
| **Tests ocultos (8)** | **8/8** | **8/8** |
| **Tests propios** | 27 (14 del service + 13 de la API), todos pasan | 29 (17 del service + 12 de la API), todos pasan |
| Suite completa | 508 passed, 1 failed* | 510 passed, 1 failed* |
| flake8 | Limpio | Limpio |
| Cobertura total | 99,49 % | 99,50 % |
| **Líneas de código** (`app/` + `services/`) | +320 / −54 | +264 / −22 |
| Líneas de tests | +430 | +394 |
| Commits | 4 (2 `refactor:` aparte) | 3 (1 `refactor:` aparte) |
| Tiempo generando | 4 min 49 s | 3 min 4 s |
| **Tiempo arreglándolo** | **0 min** | **0 min** |
| Duplica código del router | No: saca el flujo de `/video/info` a `_leer_con_ffprobe` y lo usan los dos endpoints | Sí: copia ese bloque (lectura, 400 y 500) en el endpoint nuevo |
| Título de pista en MP4 (tag `name` del ffmpeg del Mac) | Lo lee (`title` o, si no hay, `name`) | Solo mira `title` → `null` |
| WAV (solo audio) | `400` "sin pista de vídeo", como `/video/info` | `200` con 1 pista de audio |
| `/video/info` después del cambio | Sigue igual (`200`, sus tests pasan) | Sigue igual (`200`, sus tests pasan) |

\* El único fallo, `test_mp4_con_cuatro_pistas` (ex5), ya fallaba en la base por la versión de ffmpeg 6.1 del entorno de prueba. No lo ha causado ninguno de los dos.

El tiempo es el que tardó cada agente desde que se lanzó hasta que entregó, con commits y tests pasados. "Tiempo arreglándolo" es lo que tuve que corregir yo después: nada, en ninguno de los dos.

### Veredicto

Con un endpoint acotado y buen contexto (`CLAUDE.md` y un contrato JSON cerrado), **los dos aciertan**: funcionan a la primera, pasan los 8 tests ocultos y no hubo que arreglar nada. Haiku fue un 36 % más rápido y escribió menos código. Mirando solo la tabla de "¿funciona? / ¿tests?", es un empate.

La diferencia está en la revisión del código, no en los tests. **Opus escribe mejor código para quedarse en el repo**:

- No duplica el flujo de `/video/info`, que es justo lo que pedía el prompt.
- Tiene en cuenta el ffmpeg del Mac y lee el título también de `name`. Con el MP4 real del ex5 eso da los títulos de las pistas, y con Haiku saldrían a `null`.
- Deja un helper de tests reutilizable.

Haiku es suficiente para algo pequeño y bien especificado, o para un primer borrador.

**Mi elección para este proyecto es Opus**: los 2 minutos que ahorra Haiku no compensan tener que revisar y quitar duplicados después.

Ojo con lo que mide esta batalla: el prompt era muy cerrado, y por eso los tests no separan a los dos modelos. Con un enunciado más abierto, la diferencia probablemente sería mayor.
