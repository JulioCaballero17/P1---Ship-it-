# P2 – Ejercicio 2: conversor de códecs

- **Agente**: Claude Opus 5.6, en la app de Claude, con una copia del repo en Linux (Python 3.13, ffmpeg 8.1).
- **Iteraciones**: 1 en el código. En la prueba con Docker hicieron falta 3 intentos (enlace roto, contenedores viejos y, a la tercera, bien).
- Los comandos y las salidas son los reales, recortados a lo importante.

## 1. Medir antes de elegir

1 CPU (`taskset -c 0`), vídeo sintético con ruido, 320x180, 20 s, 500 kb/s:

```text
vp8_cpu2       9.3s    40MB
vp8_cpu4       2.2s    40MB
vp9_cpu2      28.5s    64MB
vp9_cpu4      16.5s    64MB
x265_medium    8.9s    88MB
svt6           8.0s    88MB
svt8           6.2s    85MB
svt8lp1        5.2s    78MB
```

1920x1080, 5 s, 4000 kb/s:

```text
vp8_cpu2      20.9s   141MB
vp9_cpu4      21.3s   292MB
x265_medium   23.1s   511MB
svt8lp1       11.0s   574MB
```

En 1080p, x265 y SVT-AV1 llegan a los 512 MB del contenedor: queda apuntado para el ex4.

## 2. Entradas raras

Vídeo de 65x49 en 4:4:4 con audio AC3 5.1:

```text
libvpx     Invalid channel layout 5.1(side) for specified mapping family -1.  -> 234
libvpx-vp9 (igual)                                                           -> 234
libx265    Picture width must be an integer multiple of the specified chroma subsampling -> 183
libsvtav1  (igual que libvpx)                                                -> 234
```

De ahí salen el `crop` a tamaño par y el `-ac 2`.

## 3. Código y tests

```text
98cffdc refactor(api): let _procesar_video return other containers
8bcd2d0 feat(services): convert videos to VP8, VP9, H.265 and AV1
9a86094 feat(api): add POST /video/convert

$ python -m pytest -q
609 passed, 1 skipped · cobertura 99.47 %
$ flake8 app services tests
(sin errores)
```

## 4. Simulación del worker (sin Docker)

API en `FFMPEG_MODE=volume` y `ffmpeg/worker.sh` de verdad con 1 CPU:

```text
vp8  HTTP 200 video/webm 1539411 B 9.42 s
vp9  HTTP 200 video/webm 1635391 B 11.48 s
h265 HTTP 200 video/mp4  1528363 B 9.32 s
av1  HTTP 200 video/webm 1570262 B 5.52 s
texto -> 400 · codec=h264 -> 422 · 20 s en 1080p a H.265 -> 500 (timeout, 30.5 s)
```

## 5. Docker, en el Windows de Alex

Primer intento: el enlace de descarga que dio el agente no existía y `bbb.mp4` era una página 404 de 146 bytes.

```text
vp8 HTTP 000 0 B 0.000000 s   (y los otros tres igual)
```

Segundo: `docker compose ps` enseñaba contenedores de hacía 13 días, los de la P1. Con `docker compose up --build -d` y el vídeo bueno (64 657 027 bytes, el mismo que en el S2):

```text
vp8  HTTP 200 1475941 B 7.594744 s
vp9  HTTP 200 1436523 B 6.983182 s
h265 HTTP 200 1785714 B 6.148316 s
av1  HTTP 200 1534574 B 4.401339 s
```

Salidas revisadas con ffprobe y ffmpeg 8.1: `vp8`, `vp9`, `hevc` (`hvc1`) y `av1`, 320x180, `yuv420p`, 480 fotogramas, audio estéreo, sin errores al decodificar.

**No comprobado**: reproducirlos en Safari o QuickTime.
