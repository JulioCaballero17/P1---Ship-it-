# practice1 · JPEG as a Service

API hecha con FastAPI y Docker para la práctica P1 de Sistemes de Codificació (UPF). Coge lo que hicimos en el seminario S1 ("Build your own JPEG": conversión de color, submuestreo de croma, un mini-JPEG con DCT, la batalla JPEG vs JPEG 2000…) y lo pone detrás de una API, en contenedores.

Son dos contenedores que se levantan juntos con `docker compose`:

- **api**: la API en Python (FastAPI + uvicorn). Hace todo lo que es numpy/Pillow: color, mini-JPEG y la batalla.
- **ffmpeg**: un contenedor que solo tiene ffmpeg y un script que va haciendo los trabajos que le deja la API (resize y croma).

Se comunican por un volumen compartido, no por la red. Abajo está el diagrama.

La entrega del S2 (MPEG-4 Lab), ejercicio por ejercicio, está en [`S2/`](S2/README.md).

La de la P2 (Codec Wars & the Monster API) está en [`P2/`](P2/README.md).

## Endpoints

| Método y ruta | Qué hace | Entrada | Salida |
|---|---|---|---|
| `GET /health` | Comprueba que la API está viva | nada | `{"status": "ok"}` |
| `POST /color/rgb-to-yuv` | Convierte un color RGB a YUV (YCbCr de JPEG) | JSON `r`, `g`, `b` (0..255) | JSON `y`, `u`, `v` |
| `POST /image/resize` | Hace la imagen N veces más pequeña (con ffmpeg) | imagen + `factor` (2..16) | PNG |
| `POST /image/chroma` | Pasa la imagen por 4:4:4, 4:2:2 o 4:2:0 (con ffmpeg) | imagen + `mode` | PNG |
| `POST /jpeg/encode` | Nuestro mini-JPEG del S1 (en gris): tamaño estimado y PSNR | imagen + `q` (1..100, por defecto 50) | JSON |
| `POST /battle` | JPEG vs JPEG 2000 con un tamaño máximo: PSNR y SSIM de cada uno | imagen + `target_bytes` (500..20 000 000) | JSON |
| `POST /video/resize` | Cambia la resolución de un vídeo a `width`x`height` exactos (con ffmpeg; si la proporción cambia, se deforma) | vídeo (máx. 100 MB) + `width` (16..960, par) + `height` (16..540, par) | MP4 (H.264 + AAC) |
| `POST /video/chroma` | Recodifica un vídeo en H.264 con el submuestreo de croma elegido (mismos ajustes en los tres modos; 4:4:4 y 4:2:2 no se ven en muchos navegadores) | vídeo (máx. 100 MB) + `mode` (`4:4:4`, `4:2:2` o `4:2:0`) | MP4 (H.264 `yuv444p`/`yuv422p`/`yuv420p` + AAC) |
| `POST /video/info` | Lee un vídeo con ffprobe y devuelve sus datos principales: contenedor, duración, tamaño, bitrate; codec, profile, level, tamaño, fps, `pix_fmt` y fotogramas del vídeo; codec, frecuencia, canales y bitrate del audio (lo que ffprobe no dé sale `null`) | vídeo (máx. 100 MB) | JSON |
| `POST /video/bbb-container` | Recorta el vídeo a 20 s y lo empaqueta en un MP4 con 4 pistas: el vídeo original sin recodificar + audio AAC mono + MP3 estéreo 96 kb/s + AC3 192 kb/s (un solo comando de ffmpeg; el vídeo tiene que tener audio) | vídeo (máx. 100 MB) + `start` (segundos, >= 0, por defecto 0) | MP4 (4 pistas) |
| `POST /video/tracks` | Cuenta las pistas del archivo con ffprobe y da el tipo (video/audio/subtitle/data) y el códec de cada una, con idioma, título, canales o tamaño si aplica, y un resumen por tipo (`{"video": 1, "audio": 3}`) | vídeo (máx. 100 MB) | JSON |
| `POST /video/motion-vectors` | Dibuja sobre el vídeo la rejilla de macroblocks (16x16) y los vectores de movimiento que guardó el encoder (`codecview`; un bloque quieto sale como un punto). Solo códecs que exportan vectores (H.264, MPEG-2, MPEG-4 Part 2); tiene que procesarse en < 30 s (~20 s de vídeo a 320x180 va sobrado) | vídeo (máx. 100 MB) | MP4 (H.264, sin audio) |
| `POST /video/histogram` | El vídeo (escalado a 640x360 sin deformar) con su histograma Y, U, V al lado (filtro `histogram`; siempre se mide en YUV, aunque la entrada sea RGB). Tiene que procesarse en < 30 s (~40 s de vídeo a 320x180) | vídeo (máx. 100 MB) | MP4 896x360 (H.264, sin audio) |
| `POST /video/gop` | Explorador de GOP: tipo (I/P/B) y tamaño de cada fotograma con `ffprobe -show_frames`, la secuencia como texto (`"IBBP..."`) y un resumen (número y tamaño medio de I, P y B, posiciones de los I y longitud de cada GOP) | vídeo (máx. 100 MB) | JSON |
| `POST /video/gop-encode` | Recodifica el vídeo con `libx264`, GOP máximo `g` y hasta `bf` fotogramas B seguidos, con `-sc_threshold 0` (los I salen solo cada `g`). Tiene que codificarse en < 30 s (20 s de BBB tardan ~3 s en Docker) | vídeo (máx. 100 MB) + `g` (1..600) + `bf` (0..16) | MP4 (H.264 + AAC) |
| `POST /video/convert` | Convierte el vídeo a VP8, VP9, H.265 o AV1 al bitrate pedido. Tiene que codificarse en < 300 s (20 s de BBB a 320x180 tardan 4–8 s en Docker) | vídeo (máx. 100 MB) + `codec` (`vp8`, `vp9`, `h265` o `av1`) + `bitrate` en kb/s (50..8000, por defecto 500) | WebM (Opus); H.265, en MP4 (AAC) |
| `POST /video/ladder` | Encoding ladder: el vídeo en 1080p, 720p, 480p y 360p (H.264, un fotograma I cada 2 s), sin ampliar nunca. Tiene que codificarse en < 300 s | vídeo (máx. 100 MB) | ZIP con los MP4 y `ladder.json` |
| `POST /video/loudness` | Mide el volumen del audio: LUFS integrados, rango (LRA) y pico real (dBTP) | vídeo con audio (máx. 100 MB) | JSON |
| `POST /video/normalize` | Lleva el audio a unos LUFS sin que el pico pase de -1 dBTP y sin recodificar la imagen. El audio sale en estéreo | vídeo con audio (máx. 100 MB) + `target_lufs` (-31..-9, por defecto -14) | MP4 o WebM según el códec (MKV si no cabe en ninguno). Lo que mide el resultado, en `X-Loudness-LUFS` y `X-True-Peak-dBTP` |
| `GET /` | **La web**: subir un vídeo, elegir códec o ladder, ver el progreso y reproducir el resultado | nada | página web |
| `POST /video/hls` | La misma ladder, empaquetada en HLS con trozos de 2 s y lista para ver en streaming. Se guardan los 5 últimos streams | vídeo (máx. 100 MB) | JSON con `master_url` y `player_url` |
| `POST /video/jobs` | Lo mismo que `/video/convert` o `/video/hls`, pero en segundo plano: contesta al momento con un id | vídeo (máx. 100 MB) + `output` (`vp8`, `vp9`, `h265`, `av1` o `ladder`) + `bitrate` en kb/s | JSON (202) |
| `GET /video/jobs/{id}` y `GET /video/jobs/{id}/file` | Cómo va un trabajo (estado y % real) y el vídeo convertido | nada | JSON y vídeo |
| `GET /player` | Reproductor web con calidad automática y conexión simulada. `?id=` elige el stream; sin él, el último | nada | página web |
| `GET /streams` y `GET /streams/{id}/{ruta}` | Lista de streams, y sus playlists y trozos. `?kbps=` los envía a esa velocidad | nada | JSON, `.m3u8` o `.ts` |

La documentación interactiva (Swagger) está en **http://localhost:8000/docs**: desde ahí se puede probar todo sin escribir ningún comando.

## Arquitectura

```mermaid
flowchart LR
    cliente["Cliente<br/>curl · navegador · /docs"] -->|"HTTP :8000"| main

    subgraph api["Contenedor api · FastAPI · UID 1000"]
        main["app/main.py<br/>GET /health"] --> rcolor["routers/color.py<br/>POST /color/rgb-to-yuv"]
        main --> rimage["routers/image.py<br/>POST /image/resize<br/>POST /image/chroma"]
        main --> rjpeg["routers/jpeg.py<br/>POST /jpeg/encode"]
        main --> rbattle["routers/battle.py<br/>POST /battle"]

        rcolor --> scolor["services/color.py"]
        rjpeg --> smini["services/mini_jpeg.py"]
        rbattle --> smini
        rbattle --> sbattle["services/battle.py<br/>Pillow: JPEG + JPEG 2000"]
        smini --> sdct["services/dct.py"]
        smini --> szig["services/zigzag.py"]
        smini --> srle["services/rle.py"]
        smini --> smetrics["services/metrics.py<br/>PSNR · SSIM"]
        sbattle --> smetrics

        rimage --> sresize["services/resize.py"]
        rimage --> schroma["services/chroma.py"]
        rimage -->|"ffmpeg_work_dir()"| runner["services/ffmpeg_runner.py"]
        sresize -->|"run_ffmpeg()"| runner
        schroma -->|"run_ffmpeg()"| runner
    end

    subgraph vol["Volumen shared-data, montado en /data en los dos"]
        work[("/data/work/req-…/<br/>entrada · salida.png")]
        jobs[("/data/jobs/<br/>id.job → id.done / id.err")]
    end

    runner -->|"1 · guarda la imagen"| work
    runner -->|"2 · deja id.job<br/>(argumentos de ffmpeg)"| jobs
    jobs -->|"3 · lo recoge (cada 0,5 s)"| worker
    work <-->|"4 · lee la entrada<br/>y escribe salida.png"| ffmpeg
    worker -->|"5 · deja id.done o id.err"| jobs
    jobs -.->|"6 · la API lo ve y lee salida.png"| runner

    subgraph ff["Contenedor ffmpeg · sin puertos · UID 1000"]
        worker["worker.sh"] --> ffmpeg["ffmpeg"]
    end
```

Cómo funciona una petición de `/image/resize` o `/image/chroma` dentro de Docker:

1. La API guarda la imagen subida en una carpeta nueva dentro del volumen (`/data/work/req-…/`).
2. Deja en `/data/jobs/` un archivo `id.job` con los argumentos de ffmpeg, uno por línea. La imagen no viaja en el trabajo: el worker la encuentra en la misma ruta, porque el volumen está montado en `/data` en los dos contenedores.
3. El `worker.sh` del contenedor de FFmpeg mira la carpeta cada medio segundo, coge el trabajo y lanza ffmpeg.
4. ffmpeg lee la entrada y escribe `salida.png` en esa misma carpeta.
5. El worker deja `id.done` si ha ido bien, o `id.err` con el error.
6. La API, que estaba esperando, lee `salida.png`, la devuelve al cliente y borra la carpeta. Si en 30 s no hay respuesta (por ejemplo, el contenedor de FFmpeg está parado), devuelve un 500.

El resto de endpoints no usan ffmpeg: se resuelven dentro de la API. Sin docker compose (en local), la API llama a ffmpeg directamente si lo tienes instalado. Por qué elegimos el volumen compartido está en [EX5_JUSTIFICATION.md](EX5_JUSTIFICATION.md).

## Cómo arrancarlo (con Docker)

Solo necesitas **git** y **Docker Desktop** (en Linux, Docker Engine con el plugin de compose). No hace falta tener Python ni ffmpeg instalados.

1. Abre Docker Desktop y espera a que ponga *Engine running*.
2. Clona el repo y entra en la carpeta:

   ```bash
   git clone https://github.com/JulioCaballero17/P1---Ship-it-.git
   cd P1---Ship-it-
   ```

3. Construye y levanta los dos contenedores (la primera vez tarda un par de minutos):

   ```bash
   docker compose up --build -d
   docker compose ps
   ```

   Tienen que salir `api` y `ffmpeg` en estado *Up*.

4. Comprueba que responde:

   ```bash
   curl http://localhost:8000/health
   ```

   Respuesta: `{"status":"ok"}`. Ya puedes abrir **http://localhost:8000/docs**.

5. Para pararlo todo:

   ```bash
   docker compose down
   ```

Si quieres ver lo que va haciendo el contenedor de FFmpeg: `docker compose logs -f ffmpeg`.

## Ejemplos con curl

Los ejemplos usan la foto del S1 (`s1/foto.jpeg`) y se lanzan desde la raíz del repo, con los contenedores levantados.

> **En Windows (PowerShell)** usa la versión de PowerShell que va debajo de cada ejemplo: escribe `curl.exe` (en PowerShell, `curl` es otro comando) y pon cada comando en una sola línea (la `\` del final de línea solo funciona en bash, la terminal de macOS y Linux).

### GET /health

```bash
curl http://localhost:8000/health
```

En PowerShell: `curl.exe http://localhost:8000/health`

```json
{"status":"ok"}
```

### POST /color/rgb-to-yuv

```bash
curl -X POST http://localhost:8000/color/rgb-to-yuv \
     -H "Content-Type: application/json" \
     -d '{"r": 255, "g": 0, "b": 0}'
```
```json
{"y":76.24499999999999,"u":84.97232,"v":255.5}
```

En PowerShell (aquí mejor `Invoke-RestMethod` que curl, por las comillas del JSON):

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8000/color/rgb-to-yuv `
  -ContentType "application/json" -Body '{"r": 255, "g": 0, "b": 0}'
```

Los valores no se redondean (el `76.24499999999999` es 0.299 x 255 con el error normal de un float). El rojo puro da `v = 255.5`, que no cabe en 8 bits, y la API lo devuelve tal cual a propósito: es la pregunta del ejercicio 2 del S1.

### POST /image/resize

```bash
curl -X POST http://localhost:8000/image/resize \
     -F "file=@s1/foto.jpeg" -F "factor=4" \
     -o foto_cuarto.png
```

En PowerShell (en una sola línea):

```powershell
curl.exe -X POST http://localhost:8000/image/resize -F "file=@s1/foto.jpeg" -F "factor=4" -o foto_cuarto.png
```

Guarda en `foto_cuarto.png` la foto 4 veces más pequeña (de 1138x1161 a 284x290).

### POST /image/chroma

```bash
curl -X POST http://localhost:8000/image/chroma \
     -F "file=@s1/foto.jpeg" -F "mode=4:2:0" \
     -o foto_420.png
```

En PowerShell (en una sola línea):

```powershell
curl.exe -X POST http://localhost:8000/image/chroma -F "file=@s1/foto.jpeg" -F "mode=4:2:0" -o foto_420.png
```

Devuelve un PNG del mismo tamaño, pero con el color guardado a una cuarta parte de resolución. `mode` puede ser `4:4:4`, `4:2:2` o `4:2:0`.

### POST /jpeg/encode

```bash
curl -X POST http://localhost:8000/jpeg/encode \
     -F "file=@s1/foto.jpeg" -F "q=50"
```

En PowerShell (en una sola línea):

```powershell
curl.exe -X POST http://localhost:8000/jpeg/encode -F "file=@s1/foto.jpeg" -F "q=50"
```
```json
{"quality":50,"width":1136,"height":1160,"rle_pairs":76519,"estimated_size_bytes":153038,"psnr_db":46.83…}
```

Ojo: el mini-JPEG no genera un archivo de verdad (no tiene Huffman ni cabeceras). `estimated_size_bytes` es solo una estimación (pares RLE x 2 bytes) y la imagen se recorta a múltiplo de 8.

### POST /battle

```bash
curl -X POST http://localhost:8000/battle \
     -F "file=@s1/foto.jpeg" -F "target_bytes=30000"
```

En PowerShell (en una sola línea):

```powershell
curl.exe -X POST http://localhost:8000/battle -F "file=@s1/foto.jpeg" -F "target_bytes=30000"
```
```json
{"target_bytes":30000,"width":1138,"height":1161,"raw_size_bytes":1321218,
 "jpeg":{"parameter":"quality=27","size_bytes":29693,"within_target":true,"psnr_db":42.95…,"ssim":0.978…},
 "jpeg2000":{"parameter":"ratio=44.94","size_bytes":29392,"within_target":true,"psnr_db":49.58…,"ssim":0.992…},
 "winner_psnr":"jpeg2000","winner_ssim":"jpeg2000"}
```

Para cada codec busca la mejor calidad que cabe en `target_bytes` (archivos de verdad, hechos con Pillow) y compara la calidad con PSNR y SSIM. Con objetivos pequeños JPEG ni siquiera llega (con esta foto no baja de unos 17 KB) y gana JPEG 2000.

### Si algo va mal

| Código | Cuándo |
|---|---|
| 400 | El archivo no es una imagen, está vacío o es demasiado pequeño |
| 413 | El archivo pesa más de 20 MB (100 MB en `/video/*`) o la imagen tiene más de 4 megapíxeles (2048x2048) |
| 422 | Falta un campo o un valor está fuera de rango (por ejemplo `factor=1` o `r=300`) |
| 500 | ffmpeg ha fallado o el contenedor de FFmpeg no responde |
| 503 | La API ya está procesando 4 imágenes a la vez: vuelve a intentarlo en unos segundos (cabecera `Retry-After`) |

Los límites (413 y 503) están para que nadie pueda tumbar la API con archivos enormes, "bombas" de imágenes o muchas peticiones a la vez. Los ataques que probamos y cómo los arreglamos están en [AI_ATTACKS.md](AI_ATTACKS.md).

## Tests

Dentro de Docker (con la imagen ya construida):

```bash
docker compose run --rm api pytest
```

Sale el resultado de los tests y una tabla de cobertura; falla si la cobertura baja del 70 %. Ahora mismo está en el 99 %. Los tests de `/image/resize` y `/image/chroma` mandan el trabajo de verdad al contenedor de FFmpeg (se ve en `docker compose logs ffmpeg`).

## Ataques (ejercicio 10)

`ataques/ataques.py` lanza contra la API todos los ataques que probamos (archivos enormes, bombas de descompresión, nombres con `../`, inyección en los campos, 300 peticiones a la vez…) y dice cuáles funcionan. Solo usa la biblioteca estándar de Python, así que se puede lanzar en un contenedor desechable, en la misma red que la API (con los contenedores levantados):

```bash
docker run --rm --network practice1_default -v "${PWD}:/repo" python:3.13-slim-trixie python /repo/ataques/ataques.py --url http://api:8000
```

(Ese mismo comando funciona en PowerShell.) Tiene que terminar con `0 ataques que funcionan`. Los resultados y los arreglos están en [AI_ATTACKS.md](AI_ATTACKS.md).

## Sin Docker (para programar)

Hace falta **Python 3.13** (el mismo que la imagen) y, para `/image/resize` y `/image/chroma`, **ffmpeg** instalado en el sistema.

```bash
python3.13 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload      # API en http://localhost:8000
python -m pytest                   # tests + cobertura
flake8 app services tests          # estilo (PEP 8)
```

En local, la API llama a ffmpeg directamente (no hace falta el worker).

## Configuración

Variables de entorno que lee la API (en `docker-compose.yml` ya están puestas):

| Variable | Por defecto | Para qué |
|---|---|---|
| `FFMPEG_MODE` | `local` | `local`: ffmpeg en la misma máquina. `volume`: lo hace el contenedor de FFmpeg |
| `FFMPEG_SHARED_DIR` | `/data` | Dónde está montado el volumen compartido |
| `FFMPEG_TIMEOUT` | `30` | Segundos que la API espera al worker antes de dar un 500 |
| `FFMPEG_TIMEOUT_LARGO` | `300` | Lo mismo, para los trabajos largos (`/video/convert` y `/video/ladder`) |
| `MAX_UPLOAD_BYTES` | `20971520` (20 MB) | Tamaño máximo de una petición (si no, 413) |
| `MAX_VIDEO_UPLOAD_BYTES` | `104857600` (100 MB) | Tamaño máximo de una petición a `/video/*` (si no, 413). S2 ex5: para que quepa Big Buck Bunny completo (62 MB) |
| `MAX_IMAGE_PIXELS` | `4194304` (2048x2048) | Píxeles máximos de una imagen (si no, 413) |
| `MAX_HEAVY_REQUESTS` | `4` | Imágenes que se procesan a la vez (si no, 503) |

El worker lee `FFMPEG_JOBS_DIR` (por defecto `/data/jobs`).

## Estructura del repo

```text
app/                  la API
  main.py             crea la app, GET /health y registra los routers
  limites.py          límites contra abusos: tamaño, píxeles, peticiones a la vez
  schemas.py          modelos de entrada y salida (Pydantic)
  routers/            un archivo por grupo de endpoints
services/             la lógica del S1, sin nada de HTTP
  color.py            RGB <-> YUV
  resize.py           resize con ffmpeg
  chroma.py           submuestreo de croma con ffmpeg
  ffmpeg_runner.py    ejecuta ffmpeg en local o a través del volumen
  dct.py zigzag.py rle.py mini_jpeg.py   el mini-JPEG
  metrics.py          MSE, PSNR y SSIM
  battle.py           JPEG vs JPEG 2000
  dwt.py              DWT del S1 (no la usa ningún endpoint)
tests/                tests de pytest (servicios y endpoints)
ataques/              script que lanza los ataques del ejercicio 10 contra la API
ffmpeg/               Dockerfile y worker.sh del contenedor de FFmpeg
s1/                   el código y los resultados originales del S1
screenshots/p1/       capturas de cada ejercicio
Dockerfile            imagen de la API
docker-compose.yml    los dos contenedores y el volumen
PROMPTS.md            los prompts que usamos con IA en cada ejercicio
EX5_JUSTIFICATION.md  por qué el volumen compartido (ejercicio 5)
AI_REVIEW.md          revisiones con IA: del código (S1) y de la infraestructura (P1)
AI_ATTACKS.md         los ataques a la API, si funcionaron y cómo se arreglaron
```

## Problemas típicos

- **`failed to connect to the docker API`** o **`Cannot connect to the Docker daemon`**: Docker Desktop no está abierto o no ha terminado de arrancar.
- **`port is already allocated`** en el 8000: tienes otra cosa usando el puerto (por ejemplo un `uvicorn` local o un contenedor viejo). Páralo, o mira qué es con `docker ps`.
- **500 "El worker de ffmpeg no responde"**: el contenedor de FFmpeg está parado. `docker compose ps` y `docker compose up -d`.
- **En PowerShell, `curl` da un error raro de parámetros**: usa `curl.exe`.
- **`/image/resize` o `/image/chroma` tardan 30 s y dan 500** y en `docker compose logs ffmpeg` no sale `arrancado, vigilando /data/jobs`: el `worker.sh` tiene finales de línea de Windows (CRLF). El repo ya lo evita con `.gitattributes`, pero si clonaste antes de ese arreglo, vuelve a clonar (o haz `git rm --cached -r . && git reset --hard`) y reconstruye con `docker compose up --build -d`.
- **Cambias el código y no se nota en Docker**: hay que reconstruir con `docker compose up --build -d`.

## Autores

Julio Caballero y Alex Carrascal. Los prompts de IA y lo que tuvimos que arreglar a mano en cada ejercicio están en [PROMPTS.md](PROMPTS.md).
