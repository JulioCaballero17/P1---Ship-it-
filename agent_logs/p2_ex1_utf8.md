# P2 – Ejercicio 1: primera tarea del agente

- **Agente**: Claude Opus 5.6, en la app de Claude, con una copia del repo en un entorno Linux (Python 3.13, ffmpeg 8.1).
- **Configuración**: la nueva (`CLAUDE.md`, `.claude/`), siguiendo los pasos de `/ejercicio` y `/verificar`.
- **Iteraciones**: 1. Intervenciones de la persona: ninguna.
- Los comandos y las salidas son los reales, recortados a lo importante.

## Encargo

> Primera tarea real: el fallo de las tildes en Windows que encontró Gemini en el ex10 del S2. `_run_local` llama a `subprocess.run(cmd, capture_output=True, text=True)` sin `encoding="utf-8"`.

## 1. Reproducir

Se simula Windows con un locale en cp1252 y un MP4 sintético con la pista de audio titulada `Español`:

```text
$ LC_ALL=es_ES.CP1252 PYTHONUTF8=0 PYTHONCOERCECLOCALE=0 python -c "... run_ffprobe([...]) ..."
CP1252
'Espa\xc3\xb1ol'
```

El modo `volume` (Docker) ya lee `<id>.out` con `encoding="utf-8", errors="replace"`, así que solo falla el modo `local`.

## 2. Tests primero

- Los dos tests que comprobaban `kwargs == {"capture_output": True, "text": True}` usan ahora `KWARGS_SUBPROCESS`, con el `encoding`.
- Nuevo: `test_local_lee_la_salida_como_utf8`, con un proceso de verdad que escribe `Español` y un byte que no es UTF-8.

Sin el arreglo:

```text
$ python -m pytest -q --no-cov tests/test_ffmpeg_runner.py
E       UnicodeDecodeError: 'utf-8' codec can't decode byte 0xf1 in position 9: unexpected end of data
FAILED test_local_ejecuta_ffmpeg_con_los_argumentos
FAILED test_ffprobe_local_devuelve_stdout
FAILED test_local_lee_la_salida_como_utf8
3 failed, 36 passed
```

## 3. Arreglo

```python
resultado = subprocess.run(cmd, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
```

## 4. Verificar

**Pasa**

```text
$ python -m pytest -q
576 passed, 1 skipped · cobertura 99.45 %
$ flake8 app services tests
(sin errores)
$ LC_ALL=es_ES.CP1252 ... count_tracks("/tmp/es.mp4")
CP1252
'Espa\xf1ol'
$ git ls-files | grep -iE '\.(mp4|mkv|...|yuv|ts|m4s)$'
(solo los 4 .yuv de s1/)
```

**Falla**: nada.

**No comprobado**: Windows real (solo simulado) y Docker (el cambio no toca ese camino).

## 5. Commit

`77109a9 fix(services): read ffmpeg and ffprobe output as UTF-8 on every OS`
