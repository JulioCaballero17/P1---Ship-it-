# P2 – Ejercicio 5: HLS y reproductor

- **Agente**: Claude Opus 5.6, en la app de Claude, con una copia del repo en Linux (Python 3.13, ffmpeg 8.1, Chrome).
- **Iteraciones**: 1 en el empaquetado, 2 en el reproductor.

## 1. ¿Cuánto cuesta empaquetar?

Con los cuatro MP4 que devolvió el Docker de Alex en el ex4, `-c copy -f hls`: 0,25 s. No hace falta recodificar.

## 2. Código

```text
1a637f2 refactor(api): split _con_video out of _procesar_video
5d5dea7 feat(services): package the ladder as HLS
a2e6cd8 feat(api): add POST /video/hls, stream files and an adaptive player

$ python -m pytest -q
651 passed, 1 skipped · cobertura 99.54 %
$ flake8 app services tests
(sin errores)
```

## 3. Primera versión del reproductor: se para

La conexión lenta se simulaba en el navegador, retrasando la entrega de cada trozo ya descargado. En Chrome:

```text
           calidad  segundo  búfer
3.5s       1080p    3.3      6,9 s
mala+4 s   1080p    7.4      2,7 s
mala+6 s   1080p    9.4      0,7 s
mala+8 s   1080p    10.0     0,0 s   <- parado
```

hls.js abandona un trozo si ve que va lento **mientras** se descarga. Con el retraso al final no ve nada hasta que ya es tarde.

## 4. Segunda versión: el servidor envía despacio

`GET /streams/.../seg_005.ts?kbps=800` manda el archivo a esa velocidad:

```text
3.5s       1080p    3.3      6,9 s
mala+4 s   1080p    7.4      6,7 s
mala+6 s   1080p    9.4      4,7 s
mala+8 s   360p     11.4     4,7 s   <- cambia sin pararse
```

También se bajó la memoria del estimador de hls.js (`abrEwmaFastVoD: 1, abrEwmaSlowVoD: 3`) para que vuelva a subir antes.

## 5. Prueba completa

API en modo `volume` con el `worker.sh` de verdad y 60 s de Big Buck Bunny en 1080p (del 1:00 al 2:00):

```text
POST /video/hls -> 200, 106.5 s, 56 MB en disco

registro del reproductor (46 s grabados, 0 fotogramas perdidos):
 0,0 s · 720p
 2,1 s · 1080p
 6,7 s · conexión a 0,8 Mb/s
14,1 s · 360p
20,6 s · conexión a 3 Mb/s
32,6 s · conexión sin límite
36,1 s · 480p
44,1 s · 720p
```

## 6. Docker, en el Windows de Alex

El stream se crea y el reproductor funciona (`P2/ex5/ex5_docker.png`). En la captura hay dos trozos sin pintar en el mapa. El agente no consiguió repetir el fallo en su Chrome (los 26 trozos salían pintados), pero cambió el evento con el que se pintan: `FRAG_LOADED` en vez de `FRAG_BUFFERED`.

**No comprobado**: Safari, iPhone y Firefox.
