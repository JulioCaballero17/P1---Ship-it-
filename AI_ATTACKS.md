# AI_ATTACKS — P1, ejercicio 10: la IA como atacante

Le pedimos a una IA que buscara formas de romper nuestra API. Aquí está
cada ataque, si funcionó de verdad (lo probamos todos, no nos fiamos de lo
que "debería" pasar) y, si funcionó, cómo lo arreglamos, con el enlace al
commit.

**Herramienta:** Claude (Opus 5.5) en la app de Claude, con acceso a la
carpeta del repo, en la rama `Carrascal`.

**Cómo se atacó:** la API de verdad, en modo volumen (como en docker
compose: uvicorn + `worker.sh` + ffmpeg), midiendo el tiempo de respuesta
y el pico de memoria del proceso de la API (`VmHWM`). Después de los
arreglos, otra vez en local y en mi PC con Windows dentro de Docker, con
el script `ataques/ataques.py` (se puede repetir, ver el README).

## 1. Prompt

Mi mensaje fue *"ya"* (empezar el ejercicio 10) y *"ok"* (aceptar el plan
de arreglos). El encargo que siguió la IA:

```text
Ejercicio 10 de la P1: AI as attacker.

Enunciado: Ask the AI to find ways to break your API: huge files, corrupt
images, ../../etc/passwd as filename, 100 requests at once… Try every
attack for real. Fix the ones that work. AI_ATTACKS.md: attack -> did it
work? -> fix (link to commit). Best attack found AND fixed -> extra points.

1. Leer cómo recibe cada endpoint los archivos y los parámetros (routers,
   ffmpeg_runner, worker.sh) y sacar una lista de ataques: tamaño,
   imágenes corruptas o engañosas, bombas de descompresión, nombres con
   "../", inyección en los campos que acaban en ffmpeg, formatos que
   ffmpeg interpreta (HLS), JSON raros, formularios con miles de campos,
   muchas peticiones a la vez.
2. Lanzarlos TODOS contra la API de verdad (modo volumen con el worker
   real), midiendo tiempo y memoria. Si un resultado es raro, comprobar
   que no es culpa de la herramienta de ataque antes de darlo por bueno.
3. Enseñarme la tabla (funciona / no funciona) y un plan de arreglos, y
   no tocar nada hasta que diga que sí.
4. Arreglar los que funcionen, con commits separados para poder
   enlazarlos, y tests de cada arreglo. Elegir los límites con medidas,
   no a ojo.
5. Repetir todos los ataques con los arreglos y apuntar el antes y el
   después. Dejar un script para repetirlos contra Docker.
```

## 2. Resultado: ataque → ¿funcionó? → arreglo

| # | Ataque | ¿Funcionó? | Antes | Arreglo | Después |
|---|---|---|---|---|---|
| A1 | Archivo de **300 MB** | ✅ **Sí** | 400, pero la API lo cargaba **entero en memoria**: de 60 a **364 MB** por petición | Middleware que corta cualquier cuerpo de más de 20 MB ([7e5a20c](https://github.com/JulioCaballero17/P1---Ship-it-/commit/7e5a20cac94a62d2eccd15a64dd1b4a5384a21c0)) | **413 en 0,1 s**, memoria sin cambios (62 MB) |
| A1b | Lo mismo **sin Content-Length** (chunked) | ✅ **Sí** | Igual que A1 | El mismo middleware cuenta los bytes según llegan ([7e5a20c](https://github.com/JulioCaballero17/P1---Ship-it-/commit/7e5a20cac94a62d2eccd15a64dd1b4a5384a21c0)) | **413**, memoria 63 MB |
| A2 | **Bomba de descompresión**: PNG de 379 KB y 20000x20000 (400 MP) | ✅ **Sí** | Pillow lanza `DecompressionBombError`, no se capturaba: **500 Internal Server Error** | Mirar los píxeles en la cabecera antes de decodificar y capturar la excepción ([750d86c](https://github.com/JulioCaballero17/P1---Ship-it-/commit/750d86c807ea51d28af327c0a226a350e2c26afd)) | **413 en 0,01 s** en los 4 endpoints |
| **A3** | **Bomba "pequeña"**: PNG de **77 KB** y 9000x9000 (81 MP, por debajo del límite de Pillow) | ✅ **Sí — el peor** | `/jpeg/encode`: **89 s al 96 % de CPU y 2,1 GB de RAM** con una sola petición | Límite de 4 MP comprobado en la cabecera ([750d86c](https://github.com/JulioCaballero17/P1---Ship-it-/commit/750d86c807ea51d28af327c0a226a350e2c26afd)) | **413 en 0,00 s**, memoria 62 MB |
| A4 | `filename=../../../../tmp/HACKEADO.png` y `../../etc/passwd` | ❌ No | 200: el nombre que manda el cliente no se usa; la API siempre guarda `entrada` en su carpeta temporal. No se creó nada fuera | — | — |
| A5 | JPEG cortado por la mitad | ❌ No | 400 en `/image/resize`, `/jpeg/encode` y `/battle` | — | — |
| A6 | Cabecera PNG + basura | ❌ No | 400 | — | — |
| A7 | Lista HLS (`.m3u8`) que pide `file:///etc/passwd` (ataque clásico a ffmpeg) | ❌ No | 400: Pillow la rechaza y **no llega a ffmpeg** (0 trabajos en el worker) | — | — |
| A8 | Inyección en los campos: `mode=4:2:0; rm -rf /`, `factor=2 -i /etc/passwd`, `factor=2\n-y` | ❌ No | 422: el Enum de `mode` y el `int` de `factor` no dejan pasar nada; además el worker nunca usa `eval` ni `sh -c` | — | — |
| A9 | 2000 campos en un formulario | ❌ No | 400 (límite de 1000 de Starlette) | — | — |
| A10 | JSON gigante en `/color` | ⚠️ Parcial | 18 MB: 200 (ignora lo que sobra), pero lo lee entero: es A1 con JSON | El mismo límite de 20 MB ([7e5a20c](https://github.com/JulioCaballero17/P1---Ship-it-/commit/7e5a20cac94a62d2eccd15a64dd1b4a5384a21c0)) | 25 MB: **413** |
| A11 | `/color` con `1e308`, `1.5`, `null`, una lista | ❌ No | 422 | — | — |
| A12 | **300 peticiones a la vez** | ✅ **Sí** | Acaban dando 200, pero los 40 hilos de la API se llenan y **`/health` no responde en más de 30 s** (con 100 a la vez, 6 s: más que el timeout de 5 s del healthcheck) | `/health` asíncrono + máximo 4 peticiones pesadas a la vez, las demás 503 con `Retry-After` ([7e5a20c](https://github.com/JulioCaballero17/P1---Ship-it-/commit/7e5a20cac94a62d2eccd15a64dd1b4a5384a21c0), [750d86c](https://github.com/JulioCaballero17/P1---Ship-it-/commit/750d86c807ea51d28af327c0a226a350e2c26afd)) | `/health` y `/color` responden en **0,00 s** durante el ataque; 4 x 200 y 296 x 503 inmediatos |

Además, como red de seguridad por si algo se escapa: **límites de memoria
y CPU** en el compose (API 2,5 GB y 2 CPUs, FFmpeg 512 MB y 1 CPU) con
`restart: unless-stopped`
([bf244d7](https://github.com/JulioCaballero17/P1---Ship-it-/commit/bf244d7e060258366cee5dca39b2956f7082531d)).
Era la sugerencia R10 que aplazamos en el ejercicio 9.

Tests de todos los arreglos
([9b73c9a](https://github.com/JulioCaballero17/P1---Ship-it-/commit/9b73c9a81fd82671f2b2eb86e82576040d11af29))
y el script de los ataques
([5ae1d89](https://github.com/JulioCaballero17/P1---Ship-it-/commit/5ae1d898a5abc96b1564b0d752f0088cf65a86af)).

## 3. El mejor ataque: A3, la bomba de 77 KB

Un PNG de 9000x9000 píxeles todos negros. Como todas las filas son
iguales, comprime muchísimo: **77 KB**. Pero son 81 millones de píxeles,
justo por debajo del límite a partir del cual Pillow avisa (89 MP), así
que nadie lo paraba:

- `load_grayscale` lo convierte a un array de float64: 81 M x 8 bytes =
  648 MB, más las copias que hace el mini-JPEG.
- El mini-JPEG recorre 1,26 millones de bloques 8x8 en Python.
- Resultado: **89 segundos al 96 % de CPU y 2,1 GB de RAM por una
  petición de 77 KB** (una amplificación de casi 30 000 veces). Con 2 o 3
  a la vez, el contenedor se queda sin memoria.

Por qué es el mejor: es barato para el atacante (77 KB), pasa todas las
validaciones que teníamos (es un PNG perfectamente válido, Pillow lo abre
sin quejarse) y no hace falta mandar muchas peticiones.

**El arreglo** (`comprobar_pixeles` en `app/limites.py`): `Image.open` es
perezoso, solo lee la cabecera; ahí ya está el tamaño. Si pasa de 4 MP
(2048x2048), 413 **antes de decodificar un solo píxel**. Hay un test que
lo garantiza: sustituye `Image.load` por una función que falla y comprueba
que igualmente sale el 413.

**Cómo elegimos 4 MP** (medido, no a ojo): con 16 MP, `/battle` llegaba a
1,7 GB y `/jpeg/encode` tardaba 20 s; con 8 MP, 933 MB. Con 4 MP (unas 3
veces la foto del S1): `/battle` 514 MB y 4 s, `/jpeg/encode` 173 MB y
4 s. Con el máximo de 4 a la vez, el peor caso son 1,85 GB, dentro de
los 2,5 GB del compose.

## 4. Lo que tuvimos que arreglar a mano por el camino

- **El primer arreglo de A1b daba 400 y no 413.** Al cortar un envío
  chunked, FastAPI capturaba nuestra excepción mientras leía el
  formulario y la convertía en "There was an error parsing the body". La
  memoria ya no subía (la defensa funcionaba), pero el código era
  incorrecto. El middleware ahora descarta esa respuesta y manda él el
  413.
- **Un falso positivo de curl en A8.** Con `curl -F "mode=4:2:0; rm -rf /"`
  la API respondió **200**: parecía que la inyección pasaba. Pero curl usa
  el `;` dentro de `-F` como separador de sus propias opciones y solo
  mandaba `4:2:0`. Con `--form-string` (que manda el texto tal cual) da
  **422**. Por eso el script de ataques monta el multipart a mano.
- **La medida de A12 nos obligó a elegir.** Antes las 300 peticiones
  acababan saliendo, pero la API parecía muerta mientras tanto. Ahora la
  API sigue respondiendo y el cliente recibe un 503 con `Retry-After` y
  tiene que reintentar. Es lo normal en un servidor saturado, pero es un
  cambio de comportamiento y lo dejamos dicho (también en el README).

## 5. Verificación

En el entorno de la IA:

```text
python -m pytest -q        323 passed, cobertura 99.27 %
                           (16 tests nuevos en tests/test_limites.py)
python ataques/ataques.py  26 pruebas, 0 ataques que funcionan (7.9 s)
```

En mi PC con Windows, con docker compose:

```text
docker compose run --rm api pytest -q
    304 passed, 19 skipped in 7.71s, cobertura 99.27 %

docker run --rm --network practice1_default -v "${PWD}:/repo" \
    python:3.13-slim-trixie python /repo/ataques/ataques.py --url http://api:8000
    A1  300 MB con Content-Length:  HTTP 413 en 1.34 s
    A1b 300 MB chunked:             HTTP 413 en 1.04 s
    A2  bomba 20000x20000:          HTTP 413 en 0.00-0.02 s (4 endpoints)
    A3  bomba 9000x9000:            HTTP 413 en 0.00 s (4 endpoints)
    A12 300 a la vez: /health HTTP 200 en 0.00 s; 4 x 200, 296 x 503
    26 pruebas, 0 ataques que funcionan.

docker stats --no-stream   (justo después de los ataques)
    NAME                 MEM USAGE / LIMIT     NET I/O
    practice1-api-1      98.36MiB / 2.5GiB     680MB / 1.97MB
    practice1-ffmpeg-1   38.26MiB / 512MiB     2.17kB / 126B
```

La API ha recibido 680 MB por la red (los dos archivos de 300 MB, el JSON
de 25 MB y las bombas) y sigue usando menos de 100 MB de memoria: los
cuerpos grandes se cortan sin llegar a guardarse. También se ven los
límites del compose (2,5 GiB y 512 MiB).

Capturas en `screenshots/p1/ex10_tests.png`, `ex10_ataques.png` y
`ex10_docker_stats.png`.
