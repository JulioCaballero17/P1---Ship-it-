# P2 · Ejercicio 3 – Codec Wars

> **Codec Wars.** Encode BBB (20s) with the 4 codecs at the same bitrate. Measure: encoding time, file size and quality with VMAF (FFmpeg libvmaf). Table + chart. Then the analysis, written by you, without AI: when is AV1 worth it?
>
> **Deliver:** table + chart + your trade-off analysis

| Qué se entrega | Dónde está |
|---|---|
| Tabla | [resultados](#resultados) y [`medidas.json`](medidas.json) |
| Gráfica | [`codec_wars.png`](codec_wars.png) |
| Análisis | [¿cuándo merece la pena AV1?](#análisis-cuándo-merece-la-pena-av1) |
| Scripts | [`codec_wars.py`](codec_wars.py) · [`vmaf.py`](vmaf.py) · [`grafica.py`](grafica.py) |
| Log del agente | [`agent_logs/p2_ex3_codec_wars.md`](../../agent_logs/p2_ex3_codec_wars.md) |

## Resultados

![Calidad y tiempo de los cuatro códecs](codec_wars.png)

### A 300 kb/s

| Códec | Bitrate real | Tiempo | Tamaño del archivo | VMAF medio | Peor fotograma | VMAF a 180p |
|---|---:|---:|---:|---:|---:|---:|
| VP8 | 297 kb/s | 7,18 s | 1 014 645 B | **69,4** | 44,1 | 93,2 |
| VP9 | 296 kb/s | 6,62 s | 1 011 048 B | **81,9** | 59,2 | 95,4 |
| H.265 | 300 kb/s | 5,26 s | 1 086 539 B | **81,9** | 49,3 | 95,3 |
| AV1 | 303 kb/s | 4,20 s | 1 028 849 B | **84,8** | 69,5 | 95,9 |

### A 150 kb/s

| Códec | Bitrate real | Tiempo | Tamaño del archivo | VMAF medio | Peor fotograma | VMAF a 180p |
|---|---:|---:|---:|---:|---:|---:|
| VP8 | 152 kb/s | 7,42 s | 652 013 B | **51,4** | 26,4 | 87,5 |
| VP9 | 145 kb/s | 6,01 s | 635 078 B | **71,8** | 45,5 | 92,7 |
| H.265 | 150 kb/s | 4,65 s | 712 846 B | **72,2** | 34,4 | 92,8 |
| AV1 | 152 kb/s | 4,00 s | 652 071 B | **77,8** | 55,1 | 94,2 |

### A 500 kb/s

| Códec | Bitrate real | Tiempo | Tamaño del archivo | VMAF medio | Peor fotograma | VMAF a 180p |
|---|---:|---:|---:|---:|---:|---:|
| VP8 | 502 kb/s | 7,54 s | 1 526 253 B | **81,0** | 53,8 | 95,6 |
| VP9 | 491 kb/s | 6,92 s | 1 498 896 B | **87,6** | 68,2 | 96,5 |
| H.265 | 502 kb/s | 5,91 s | 1 591 687 B | **87,9** | 60,5 | 96,6 |
| AV1 | 505 kb/s | 4,35 s | 1 534 574 B | **89,4** | 78,6 | 96,8 |

El tamaño del archivo incluye el audio: Opus en WebM y AAC en MP4 (H.265). Por eso H.265 sale algo más grande con el mismo bitrate de vídeo.

Un trozo del mismo fotograma (segundo 17) a 150 kb/s. Arriba, VP8 y VP9; abajo, H.265 y AV1:

![Detalle a 150 kb/s](fotogramas_150.png)

## Análisis: ¿cuándo merece la pena AV1?

AV1 merece la pena cuando el ancho de banda es lo que manda. En nuestra
prueba gana en los tres bitrates, pero donde más se nota es con pocos datos:
a 150 kb/s saca casi 6 puntos de VMAF a VP9 y a H.265, y a 500 kb/s menos de
2. Mirando la gráfica, llega a la misma calidad que ellos a 300 kb/s con unos
240, un 20 % menos. En una plataforma con millones de visitas eso es mucho
dinero, y para alguien con mala conexión es verse bien o no verse.

No lo usaríamos para todo. Si el vídeo lo van a ver cuatro personas, el
ahorro no compensa, y si tiene que funcionar en cualquier aparato hace falta
otra versión en H.264, porque las teles y los móviles de hace unos años no
llevan decodificador de AV1. Lo normal sería ofrecer AV1 a quien pueda
reproducirlo y H.264 al resto.

Tampoco nos fiamos del todo de que sea el más rápido: usamos el preset 8, que
es de los rápidos, y los ajustes de los cuatro no son equivalentes. Además es
un solo vídeo, animado, de 20 segundos y muy pequeño. Antes de decidirlo en
un trabajo real lo repetiríamos en 1080p y con imagen real.

## Cómo se ha medido

- **Vídeo**: `media/bbb_20s.mp4`, 320x180, 24 fps, 480 fotogramas.
- **Codificación**: `POST /video/convert` (ex2) en Docker, con el worker limitado a 1 CPU, en el Windows de Alex.
- **Mismo bitrate de verdad**: lo que se pide es un objetivo y cada encoder se desvía. El script mide el bitrate real con `/video/gop` y corrige lo pedido. H.265 necesitó pedir 257 para dar 300. Todos quedan a menos de un 4 % del objetivo.
- **Tiempo**: mediana de 3 peticiones completas (subir, comprobar, codificar y bajar). El worker mira la cola cada 0,5 s, así que esa es la precisión.
- **Calidad**: VMAF con ffmpeg 8.1 y el modelo `vmaf_v0.6.1`, fuera de Docker, porque el ffmpeg de Alpine no trae `libvmaf`. Los dos vídeos se escalan a 1080p, que es para lo que está entrenado el modelo. A 180p casi todo pasa de 90 y apenas se distinguen.

## Qué falló y cómo se arregló

**La primera medida de VMAF estaba mal y cambiaba el ganador.** El agente dejó que `libvmaf` emparejara los fotogramas por tiempo. WebM redondea los tiempos a milisegundos y MP4 no, así que en VP8, VP9 y AV1 se comparaban fotogramas distintos. Se notó porque los tres tenían un peor fotograma de 0 y H.265 no.

Ensayo pidiendo 300 kb/s, con los mismos archivos:

| | VP8 | VP9 | H.265 | AV1 |
|---|---:|---:|---:|---:|
| VMAF mal medido | 65,5 | 70,9 | 83,9 | 72,7 |
| VMAF corregido | 76,4 | 82,5 | 83,9 | 84,6 |

Ahora se emparejan por número de fotograma (`settb=1/24,setpts=N`) y el script comprueba que sean 480.

## Límites de esta comparación

- Un solo vídeo, animado, corto y a 320x180. Con imagen real o en 1080p puede salir otra cosa.
- El original ya está comprimido en H.264. VMAF mide el parecido con él, no con la película sin comprimir.
- Los ajustes de velocidad son los del ex2 y no son equivalentes entre encoders. Con un preset más lento, cualquiera de ellos puede mejorar.
- **VP8 salió peor en Docker que en el ensayo** (69,4 frente a 76,6 a 300 kb/s) con el mismo comando. No sabemos por qué: son otra máquina y otra versión de ffmpeg. Los otros tres dieron lo mismo.
- No se ha medido el coste de reproducir (decodificar) cada códec.
