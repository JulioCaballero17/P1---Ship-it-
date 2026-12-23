# P2 – Ejercicio 6: GUI

- **Agente**: Claude Opus 5.6, en la app de Claude, con una copia del repo en Linux (Python 3.13, ffmpeg 8.1, Chrome).
- **Iteraciones**: 1 en la cola, 2 en la web.
- **Encargo de Alex**: hacer la web sin decidir él el estilo. El agente eligió la estética de rack de estudio, oscura, por encajar con un productor musical.

## 1. ¿Da ffmpeg un progreso fiable con cuatro salidas?

`-progress archivo` durante la ladder de 20 s en 1080p, mirado cada 5 s:

```text
out_time_us=1416667   speed=0.313x
out_time_us=6291667   speed=0.432x
out_time_us=11291667  speed=0.458x
out_time_us=15791667  speed=0.462x
out_time_us=19958333  speed=0.453x
```

Sí: avanza de forma regular hasta la duración del vídeo.

## 2. Código

```text
624134f feat(services): add a job queue with real ffmpeg progress
656f0c3 feat: add web GUI to upload, convert, follow progress and play

$ python -m pytest -q
667 passed, 1 skipped · cobertura 99.60 %
$ flake8 app services tests
(sin errores)
```

## 3. Prueba en Chrome, con el `worker.sh` de verdad

```text
bbb_20s.mp4 -> AV1
  Codificando en AV1 0, 19, 36, 53, 66 -> AV1 listo 100 (4,1 s)
bbb_1080p_20s.mp4 -> ladder
  Ladder lista (59,9 s), se reproduce a 1080p
Móvil (390 px de ancho): sin desplazamiento horizontal
```

En la primera pasada la prueba de la ladder no acababa: el agente pulsaba el primer texto que contenía «ladder», que era el rótulo, así que se convirtió a AV1.

**No comprobado**: Safari, Firefox y la reproducción de H.265.
