# P2 – Ejercicio 3: Codec Wars

- **Agente**: Claude Opus 5.6, en la app de Claude. Codificación en el Docker de Alex; VMAF, en el entorno Linux del agente (ffmpeg 8.1).
- **Iteraciones**: 2 en la medida de VMAF (la primera estaba mal). 1 en el experimento de Docker.
- El enunciado pide el análisis sin IA. El texto lo redactó el agente (IA).

## 1. ¿Hay VMAF en Docker?

```text
$ docker compose run --rm --entrypoint ffmpeg ffmpeg -hide_banner -filters | findstr vmaf
 .. vmafmotion        V->V       Calculate the VMAF Motion score.
```

Solo `vmafmotion`, no `libvmaf`. Se codifica en Docker y se mide fuera.

## 2. Ensayo, con la medida mal

`libvmaf` con `setpts=PTS-STARTPTS`, escalado a 1080p:

```text
300 vp8  real=293 vmaf1080=65.5 min=0.0
300 vp9  real=310 vmaf1080=70.9 min=0.0
300 h265 real=353 vmaf1080=83.9 min=52.7
300 av1  real=304 vmaf1080=72.7 min=0.0
```

Un mínimo de 0 en los tres WebM y en el MP4 no: los fotogramas no se corresponden.

## 3. Corregido, con los mismos archivos

`settb=1/24,setpts=N`:

```text
300 vp8  real=293 vmaf1080=76.4 min=36.4
300 vp9  real=310 vmaf1080=82.5 min=62.7
300 h265 real=353 vmaf1080=83.9 min=52.7
300 av1  real=304 vmaf1080=84.6 min=71.1
```

También se ve que H.265 se pasaba de bitrate (353 en vez de 300). De ahí sale la calibración de `codec_wars.py`.

## 4. Experimento en Docker (Windows de Alex)

![Salida de codec_wars.py](../P2/ex3/ex3_docker.png)

## 5. VMAF de los vídeos de Docker

```text
vp8_150.webm   VMAF 51.4 (peor 26.4, a 180p 87.5)
vp9_150.webm   VMAF 71.8 (peor 45.5, a 180p 92.7)
h265_150.mp4   VMAF 72.2 (peor 34.4, a 180p 92.8)
av1_150.webm   VMAF 77.8 (peor 55.1, a 180p 94.2)
vp8_300.webm   VMAF 69.4 (peor 44.1, a 180p 93.2)
vp9_300.webm   VMAF 81.9 (peor 59.2, a 180p 95.4)
h265_300.mp4   VMAF 81.9 (peor 49.3, a 180p 95.3)
av1_300.webm   VMAF 84.8 (peor 69.5, a 180p 95.9)
vp8_500.webm   VMAF 81.0 (peor 53.8, a 180p 95.6)
vp9_500.webm   VMAF 87.6 (peor 68.2, a 180p 96.5)
h265_500.mp4   VMAF 87.9 (peor 60.5, a 180p 96.6)
av1_500.webm   VMAF 89.4 (peor 78.6, a 180p 96.8)
```

**No comprobado**: por qué VP8 sale peor en Docker que en el ensayo, y cuánto cuesta decodificar cada códec.
