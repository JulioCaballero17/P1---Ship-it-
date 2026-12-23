# P2 – Ejercicio 4: encoding ladder

- **Agente**: Claude Opus 5.6, en la app de Claude, con una copia del repo en Linux (Python 3.13, ffmpeg 8.1). Prueba final en el Docker de Alex.
- **Iteraciones**: 2 en los bitrates (los primeros no aguantaron la medida) y 1 en el código.

## 1. Medir el coste

Cuatro salidas en un comando, 20 s sintéticos en 1080p:

```text
1 CPU  veryfast  52s   660MB
2 CPU  veryfast  28s   901MB
2 CPU  fast      44s  1281MB
2 CPU  medium    48s  1481MB
```

Se elige `fast` con 2 CPU. El contenedor tenía 1 CPU, 512 MB y 30 s de espera, así que se añade un límite aparte para los trabajos largos.

## 2. Código

```text
d81d83d feat(services): add a longer worker timeout and more resources for heavy jobs
0744078 refactor(services): share codec arguments and let convert run as a long job
fa057f1 feat(services): add encoding ladder reusing the converter codecs
2e8aa78 feat(api): add POST /video/ladder

$ python -m pytest -q
627 passed, 1 skipped · cobertura 99.49 %
$ flake8 app services tests
(sin errores)
```

Con la API en modo `volume` y el `worker.sh` de verdad: ladder de 1080p en 47,6 s, y `/video/convert` de 20 s en 1080p a H.265 en 41,8 s (en el ex2 daba 500).

## 3. La ladder no aguanta la medida

VMAF (escalado a 1080p) de Big Buck Bunny, del 1:00 al 1:20:

```text
360 800   74.5     <- el escalón de 360p
480 800   78.2     <- 480p es mejor con los mismos datos
480 1400  84.6     <- el escalón de 480p
720 1400  86.6     <- 720p es mejor con los mismos datos
```

Dos de los cuatro escalones sobraban. Se miden más puntos y se cambian los bitrates a 4000 / 1800 / 800 / 350 (`1640f03`).

## 4. Un peor fotograma de 0

En 480p y 360p el peor fotograma da 0, la misma señal que en el ex3 delataba un error. Se mira fotograma a fotograma:

```text
360 481 fotogramas, por debajo de 20: [(480, 0)]
480 481 fotogramas, por debajo de 20: [(480, 0)]
1080 481 fotogramas, por debajo de 20: []
```

Esta vez es real: es solo el último, justo después de un cambio de plano (19,96 s).

## 5. Docker, en el Windows de Alex

```text
1080 1920x1080 real 4336 kb/s  I [0, 48, 96, ... 480]  VMAF 95.6
720  1280x720  real 1945 kb/s  I [0, 48, 96, ... 480]  VMAF 89.2
480   854x480  real  862 kb/s  I [0, 48, 96, ... 480]  VMAF 78.4
360   640x360  real  373 kb/s  I [0, 48, 96, ... 480]  VMAF 61.5
```

**No comprobado**: el tiempo de la petición en Docker (no se guardó) y otros vídeos.
