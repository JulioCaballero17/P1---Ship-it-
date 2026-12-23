# S2 · Ejercicio 3 – Chroma subsampling

> **Chroma subsampling.** Create an endpoint to change the chroma subsampling of a video. Compare file sizes: 4:4:4 vs 4:2:2 vs 4:2:0.
>
> **Deliver:** endpoint + prompt + size comparison

| Qué se entrega | Dónde está |
|---|---|
| Endpoint | `POST /video/chroma` · [`app/routers/video.py`](../../app/routers/video.py) · [`services/video_chroma.py`](../../services/video_chroma.py) |
| Tests | [`test_video_chroma.py`](../../tests/test_video_chroma.py) · [`test_api_video_chroma.py`](../../tests/test_api_video_chroma.py) |
| Comparación de tamaños | [tabla resumen](#4-tabla-resumen) |
| Capturas | [4:4:4](ex3_chroma_444.png) · [4:2:2](ex3_chroma_422.png) · [4:2:0](ex3_chroma_420.png) |
| Prompt, revisión y verificación | [PROMPTS.md, ejercicio 3 del S2](../../PROMPTS.md#ejercicio-3--chroma-subsampling) |
| Log del agente | [`ex3_chroma.md`](../../agent_logs/ex3_chroma.md) |

Endpoint: `POST /video/chroma` (`file` + `mode` = `4:4:4` | `4:2:2` |
`4:2:0`). Devuelve un MP4 con H.264 (`libx264`) en `yuv444p` / `yuv422p` /
`yuv420p` y el audio en AAC. Comando (idéntico en los tres modos salvo
`-pix_fmt`):

```text
ffmpeg -y -i entrada -map 0:v:0 -map 0:a:0? -c:v libx264 -preset medium -crf 23 -pix_fmt <yuv444p|yuv422p|yuv420p> -c:a aac salida.mp4
```

Vídeo de prueba: `media/bbb_20s.mp4` (Big Buck Bunny, 20 s, 320x180,
24 fps, H.264 Constrained Baseline `yuv420p`, 2 054 511 bytes).

## 1. MP4 que devuelve el endpoint (en local, Mac)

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

## 2. ffprobe de cada salida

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

## 3. Un segundo SIN comprimir

```text
$ ffmpeg -v error -y -i media/bbb_20s.mp4 -t 1 -f rawvideo -pix_fmt <pix_fmt> media/raw_1s_<pix_fmt>.yuv
```

1 s = 24 fotogramas de 320 x 180 = 57 600 píxeles.

| Formato | Muestras Y + U + V por fotograma        | Bytes/píxel (teórico) | Teórico 1 s (24 fps) | Medido (`rawvideo`) | Bitrate crudo |
|---------|-----------------------------------------|----------------------:|---------------------:|--------------------:|--------------:|
| yuv444p | 57 600 + 57 600 + 57 600                | 3                     | 4 147 200 B          | 4 147 200 B         | 33,2 Mb/s     |
| yuv422p | 57 600 + 28 800 + 28 800 (160x180 c/u)  | 2                     | 2 764 800 B          | 2 764 800 B         | 22,1 Mb/s     |
| yuv420p | 57 600 + 14 400 + 14 400 (160x90 c/u)   | 1,5                   | 2 073 600 B          | 2 073 600 B         | 16,6 Mb/s     |

## 4. Tabla resumen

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

## Comentario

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

## Prueba visual

El mismo instante (t = 10 s) de cada salida del endpoint
(`ffmpeg -ss 10 -i media/bbb_20s_chroma_<m>.mp4 -frames:v 1 ...`):

| 4:4:4 | 4:2:2 | 4:2:0 |
|---|---|---|
| ![4:4:4](ex3_chroma_444.png) | ![4:2:2](ex3_chroma_422.png) | ![4:2:0](ex3_chroma_420.png) |

Los tres se ven iguales (prado, árboles y cielo rosado, sin manchas de
color): como el original es 4:2:0, ningún modo tiene más color que otro.
