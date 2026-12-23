# CLAUDE.md – contexto del repo para agentes de IA

## 1. Qué es el proyecto

- **P1 "Ship it! JPEG as a Service"** (terminada): el seminario S1 (mini-JPEG, color, croma...) convertido en una API con FastAPI y Docker.
- **S2 "MPEG-4 Lab"** (terminado): endpoints de vídeo con FFmpeg. Entrega en `S2/`.
- **P2 "Codec Wars & the Monster API"** (en curso): conversor de códecs, Codec Wars, encoding ladder, HLS/DASH, GUI y pipeline de IA. Entrega en `P2/`.

Autores: Julio Caballero y Alex Carrascal (UPF). Python 3.13. Uso y ejemplos con curl: `README.md`.

## 2. Arquitectura

```text
app/                    la API: solo HTTP
  main.py               crea la app, GET /health, middleware LimiteCuerpo, include_router
  limites.py            límites contra abusos: tamaño (413), píxeles (413), concurrencia (503)
  schemas.py            modelos de Pydantic y enums (p. ej. ChromaMode)
  routers/              un archivo por grupo: color, image, jpeg, battle, video, stream, jobs (.py)
  static/               la web: index.html + web.js, player.html + player.js, estilo.css
services/               la lógica, sin nada de HTTP
  ffmpeg_runner.py      ÚNICO sitio que ejecuta ffmpeg y ffprobe
  resize.py chroma.py   imágenes, con ffmpeg
  video_*.py            vídeo, uno por endpoint (resize, chroma, info, container, tracks, motion, histogram, gop, convert, ladder, hls, loudness)
  jobs.py               cola de trabajos en segundo plano, con progreso
  color, dct, zigzag, rle, mini_jpeg, metrics, battle, dwt (.py)   numpy/Pillow, sin ffmpeg
ffmpeg/                 Dockerfile (Alpine) y worker.sh del contenedor de FFmpeg
tests/                  pytest: conftest.py (fixtures), helpers.py, test_*.py
Dockerfile              imagen de la API (SIN ffmpeg, UID 1000)
docker-compose.yml      proyecto practice1: servicios api + ffmpeg, volumen shared-data en /data
ataques/                script de ataques del ex10 de la P1
s1/  screenshots/       código original del S1 y capturas: solo referencia
media/                  vídeos en local, ignorada por git
agent_logs/             logs del agente (S2: exN_*.md; P2: p2_exN_*.md)
S2/  P2/                entregas: exN/README.md con resultados, capturas y JSON
.claude/                skills (/ejercicio, /verificar, /revisar) y reglas por ruta
```

Petición que usa ffmpeg (ejemplo: `POST /image/resize`):

1. El router (`app/routers/image.py`) valida la subida y abre `ffmpeg_work_dir()`.
2. Llama al service (`services/resize.py`), que monta la lista de argumentos.
3. El service llama a `run_ffmpeg(args, context=...)`, que mira `FFMPEG_MODE`:
   - `local` (por defecto: Mac y tests): `subprocess.run` en la misma máquina.
   - `volume` (docker-compose): deja `/data/jobs/<id>.job`; `ffmpeg/worker.sh` lo ejecuta en el otro contenedor y deja `<id>.done` o `<id>.err`.
4. El router lee la salida, la devuelve y la carpeta se borra.

## 3. Cómo se llama a FFmpeg (lo más importante)

- **Nunca `subprocess` en routers ni services.** Siempre `run_ffmpeg` (o `run_ffprobe`), y solo desde `services/`.
- Los argumentos van en una lista de `str`, **sin `"ffmpeg"` delante**. Un argumento con salto de línea se rechaza (`ValueError`).
- Las rutas de entrada y salida salen **siempre** de `ffmpeg_work_dir()`. Nombres fijos (`entrada`, `salida.png`), nunca el nombre que manda el cliente.
- La salida se lee **dentro** del `with`: al salir se borra la carpeta. Por eso no se usa `FileResponse`.

```python
# services/<servicio>.py
run_ffmpeg(["-y", "-i", str(input_path), "-vf", filtro, str(output_path)],
           context=f"al redimensionar {input_path!s} -> {output_path!s}")

# app/routers/<router>.py
with ffmpeg_work_dir() as carpeta:
    entrada = carpeta / "entrada"
    salida = carpeta / "salida.png"
    entrada.write_bytes(datos)
    servicio(entrada, salida)      # aquí se capturan los errores -> 500
    return salida.read_bytes()
```

**Por qué:** en docker-compose la imagen de la API no tiene ffmpeg. Corre en OTRO contenedor que solo ve el volumen `/data`. Un `subprocess` directo o un archivo en `/tmp` funciona en el Mac y falla en Docker.

Errores: `FFmpegError` (ffmpeg falla), `FFmpegTimeoutError` (subclase; el worker no responde: capturarla ANTES) y `FileNotFoundError` (ffmpeg no instalado, modo local).

**ffprobe (resuelto en el ex4 del S2):** `run_ffprobe(args, *, context="") -> str` (en `services/ffmpeg_runner.py`) ejecuta `ffprobe` y **devuelve su stdout**. Mismas reglas que `run_ffmpeg`: lista de `str` sin `"ffprobe"` delante, sin saltos de línea, rutas de `ffmpeg_work_dir()`, mismos errores (el mensaje empieza por `ffprobe falló`). En `volume` el trabajo va como `<id>.probe` (en vez de `<id>.job`); el worker ejecuta `ffprobe` y deja el stdout en `<id>.out` antes del `<id>.done`. La extensión es lo único que elige el programa (lista blanca: `.job` → ffmpeg, `.probe` → ffprobe). El `ffmpeg` de Alpine ya trae `ffprobe`.

```python
salida = run_ffprobe(["-v", "error", "-print_format", "json",
                      "-show_format", "-show_streams", str(entrada)],
                     context=f"al leer la info de {entrada!s}")
datos = json.loads(salida)
```

**Límites (cambiarlos es una decisión: mide, propón y pregunta):**

- 30 s de espera al worker (`FFMPEG_TIMEOUT`), o 300 s (`FFMPEG_TIMEOUT_LARGO`) si se llama con `run_ffmpeg(..., largo=True)`. Un trabajo a la vez, y 2 GB y 2 CPU para el contenedor de FFmpeg (desde el ex4 de la P2; antes, 512 MB y 1 CPU). Si el worker tarda más, la API da 500 pero el worker sigue con el trabajo abandonado.
- **Tamaño de subida (resuelto en el ex5 del S2):** 20 MB para todo (`MAX_UPLOAD_BYTES`) salvo las rutas `/video/`, que tienen 100 MB (`MAX_VIDEO_UPLOAD_BYTES`), ambos en `app/limites.py`. Por qué: el ex5 recorta Big Buck Bunny completo (62 MB); las imágenes no necesitan más y subir el límite general solo abriría la puerta a abusos. El middleware elige el límite por la ruta (`scope["path"]`), que se sabe antes de leer el cuerpo, así que sigue cortando con 413 sin leer de más. Coste: la API guarda el vídeo 2-3 veces en memoria por petición (~1,2 GB con 4 a la vez, dentro de los 2,5 GB del contenedor).

## 4. Convenciones de código

- Comentarios, docstrings y mensajes de error de la API en **español**. Docstring en cada módulo, con sección `Fuentes:` y links; funciones con `Args:` / `Returns:` / `Raises:`.
- PEP 8 (flake8 sin configuración: 79 columnas) y type hints en todas las funciones de `app/` y `services/`.
- Router nuevo: `APIRouter(prefix="/...", tags=["..."])` y registrarlo en `app/main.py`. Si procesa archivos, `dependencies=[Depends(limitar_concurrencia)]`.
- Entradas: `Annotated[UploadFile, File(description=...)]`, `Annotated[int, Form(ge=..., le=..., description=...)]`. Opciones cerradas: enum `(str, Enum)` en `app/schemas.py`.
- Salidas: JSON con `response_model`; binarios con `Response(content=..., media_type=...)` y el tipo documentado en `responses=`.
- Endpoints que procesan archivos: `def` normal, no `async def` (FastAPI los ejecuta en un hilo).

| Código | Cuándo |
|---|---|
| 400 | Culpa del cliente: archivo vacío, corrupto, o valores imposibles para ese archivo. En `/video`, el mensaje va en la tabla `ERRORES_400` |
| 413 / 503 | Límites de `app/limites.py` |
| 422 | Validación automática de FastAPI (falta un campo, fuera de rango) |
| 500 | ffmpeg falla, no está instalado o el worker no responde |

## 5. Vídeos

- Los vídeos y audios (Big Buck Bunny y todo lo que se genere) **nunca se suben a GitHub**. Van en `media/`.
- Los tests no usan Big Buck Bunny: generan vídeos sintéticos pequeños con ffmpeg (`testsrc`, `sine`) en `tmp_path`.

## 6. Cómo se testea

```bash
source .venv/bin/activate && pip install -r requirements-dev.txt
python -m pytest -v                              # todo + cobertura (falla si < 70 %)
python -m pytest tests/test_resize.py --no-cov   # un archivo (sin --no-cov falla por cobertura)
flake8 app services tests
uvicorn app.main:app --reload                    # http://localhost:8000/docs
docker compose up --build                        # los dos contenedores
docker compose run --rm api pytest               # tests en Docker, con el worker real
```

- Cada service nuevo lleva su `tests/test_<servicio>.py`; cada endpoint, tests con la fixture `client`.
- Comprobar el comando sin ejecutarlo: parchear `services.ffmpeg_runner.subprocess.run`.
- Los tests con ffmpeg de verdad hacen **skip** si no está: en services, `skipif(shutil.which("ffmpeg") is None)`; en endpoints, la fixture `ffmpeg_de_verdad`.
- Un cambio que toca ffmpeg hay que probarlo también con docker compose: el modo `local` no detecta los fallos del volumen.

## 7. Git

- Se trabaja en la rama propia (`Carrascal` o `Julio-Caballero`) y se entra a `main` solo por Pull Request.
- Commits pequeños, en inglés, uno por cambio lógico, con prefijo: `feat(api):`, `feat(services):`, `fix:`, `refactor:`, `test:`, `docs:`, `build:`, `chore:`.
- Añade los archivos por su nombre, no con `git add -A`.
- No hagas push ni merge si no se pide.

## 8. Registro de la IA

- **P2**: cada ejercicio deja `P2/exN/README.md` (enunciado, qué se entrega y dónde está, resultados, *Qué hizo la IA*, *Qué falló*, *Cómo se ha verificado*) y su log en `agent_logs/p2_exN_<tema>.md`.
- *Qué falló* es obligatorio aunque sea "nada": de ahí sale el `AI_EVALUATION.md` del ex9. Con el commit o el output, no de memoria.
- *Qué tuve que arreglar a mano* lo rellena la persona, no la IA.
- El **análisis del ex3** y la **reflexión del ex10** los escribe la persona, sin IA. La IA deja el hueco.
- S2 (cerrado): está en `PROMPTS.md`, bajo `# S2 – MPEG-4 Lab`.

## 9. Lo que ya nos ha pasado (no lo repitas)

- **Endpoint que va en local y da 500 en Docker**: a 1920x1080 el worker tardó 59 s (S2 ex2). Mide en Docker antes de fijar un límite.
- **ffmpeg no es el mismo en todas partes**: con la 6.1 el título de las pistas de un MP4 no sale; con la 8.1 sale como `name`. Di siempre con qué versión has medido.
- **Comandos de tutoriales viejos**: `-debug vis_mb_type` ya no existe (S2 ex7). Comprueba la opción en la ayuda de ffmpeg antes de usarla.
- **ffmpeg no avisa de todo**: una opción del decoder puesta detrás de `-i` se ignora sin error. Mira la salida, no solo el código 0.
- **Copiar un bloque del router**: dos de las tres IAs del S2 ex10 lo hicieron. Antes de escribir un endpoint, busca `_procesar_video` y `_analizar_con_ffprobe` en `app/routers/video.py`.
- **Windows**: `subprocess` con `text=True` y sin `encoding` lee en cp1252 y rompe las tildes. Y `.sh` siempre con LF.
- **Decir que algo pasa sin haberlo ejecutado**: si no puedes lanzar los tests o Docker, dilo.

## 10. Qué NO hacer

- No toques `s1/` ni el código de la P1 si no se pide. Si ves algo raro, dilo, no lo arregles.
- No añadas extras que no pide el enunciado ni adelantes ejercicios.
- No subas vídeos ni audios.
- No metas dependencias sin ponerlas con `==` en su archivo: `requirements.txt` (runtime), `requirements-test.txt` (tests) o `requirements-dev.txt` (linter).
