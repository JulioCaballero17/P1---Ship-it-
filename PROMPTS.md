# PROMPTS – P1 "Ship it! JPEG as a Service"

Registro de los prompts usados con IA durante la práctica P1, ejercicio a
ejercicio: el prompt literal, qué hizo la IA, qué tuve que arreglar y cómo
lo verifiqué.

## Ejercicio 1 – FastAPI + Docker

### Prompt

~~~~markdown
# P1 "Ship it! JPEG as a Service" – Ejercicio 1: FastAPI + Docker

Hola! Te pongo en contexto rápido y luego te explico qué quiero, ¿vale?

## 1. Contexto del proyecto

Estoy haciendo la práctica P1 de la asignatura de codificación de vídeo de la UPF, que se llama **"Ship it! JPEG as a Service"**. La idea de la práctica es coger lo que hicimos en el seminario S1 ("Build your own JPEG") y convertirlo poco a poco en una API de verdad, con FastAPI y Docker.

Este repo es justamente el de S1. Ahora mismo tiene:

- `first_seminar.py`: un único archivo grande con todos los ejercicios del S1 (ex2–ex9): la clase `ColorTranslator` (RGB ↔ YUV), el resize con ffmpeg vía `subprocess`, `zigzag` / `inverse_zigzag`, la clase `DCT` (DCT + cuantización), `rle` / `inverse_rle`, el mini-JPEG con PSNR, la comparación con ffmpeg y la parte de DWT / JPEG vs JPEG2000.
- Carpetas con imágenes de resultados (`ex3 - ...`, `ex4 - resized images`, `ex8 - comparision`), `foto.jpeg`, `test_algorithm.png`, `screenshots/`, `README.md` y `AI_REVIEW.md`.

Ojo con una cosa: `first_seminar.py` ejecuta código de prueba y hace prints a nivel de módulo (o sea, si lo importas, se ejecuta todo). **Para este ejercicio NO lo importes desde la API**, eso ya lo arreglaremos más adelante.

Esto es el **ejercicio 1** de la práctica. Los siguientes (que NO tienes que hacer ahora, solo para que sepas hacia dónde vamos) son: meter FFmpeg en el contenedor, migrar el código del S1 a una estructura `app/`, `services/`, `tests/`, crear endpoints (color, resize, chroma, jpeg-encode), docker-compose, un endpoint `/battle`, tests con coverage, README con mermaid, etc. Entonces lo que hagas ahora tiene que dejar una base que encaje con eso, pero sin adelantar trabajo de otros ejercicios.

## 2. Enunciado del ejercicio 1

> FastAPI + Docker. Start a project called practice1 (continue from your S1 repo). Create an API with FastAPI. Add a GET /health endpoint that returns {"status": "ok"}. Write a Dockerfile and run the API inside a container. Deliver: screenshot of /docs served from the container.

## 3. Qué quiero que hagas

Lo que vamos a hacer es montar la base de la API dentro de este mismo repo. En concreto:

1. **App de FastAPI** dentro de un paquete `app/` (por ejemplo `app/__init__.py` y `app/main.py`).
   - Crea la instancia de FastAPI con un título que tenga sentido (algo tipo "practice1 – JPEG as a Service") y una versión.
   - Endpoint `GET /health` que devuelva exactamente `{"status": "ok"}`.
   - Nada más de endpoints por ahora.
2. **`requirements.txt`** con las dependencias necesarias para la API (fastapi, uvicorn…) con versiones fijadas o acotadas, para que el build sea reproducible. No metas cosas que no se usan todavía.
3. **`Dockerfile`** que:
   - Use una imagen oficial de Python slim (versión razonable y concreta, no `latest`).
   - Instale primero las dependencias de `requirements.txt` y luego copie el código (para aprovechar la caché de capas).
   - Exponga el puerto 8000 y arranque con `uvicorn app.main:app --host 0.0.0.0 --port 8000`.
4. **`.dockerignore`** para que no se copien al contenedor cosas que no hacen falta: `.git`, `__pycache__`, `.pytest_cache`, las carpetas de imágenes de resultados, `screenshots/`, imágenes sueltas (`*.png`, `*.jpg`, `*.jpeg`, `*.yuv`…), entornos virtuales, etc.
5. **No toques los archivos del S1** (`first_seminar.py`, imágenes, `AI_REVIEW.md`…). Se quedan como están; la migración es el ejercicio 3.
6. Si ves que algo más tiene sentido (por ejemplo un `.gitignore` básico si no hay), puedes añadirlo, pero explícame por qué.

## 4. Cómo quiero el código

- **Todo comentado** para que yo lo entienda, también el Dockerfile y el `.dockerignore`. Tengo que entender cada línea porque el profe nos puede preguntar.
- Sigue **PEP8** (suma puntos).
- Si sacas algo de internet (documentación de FastAPI, de Docker, etc.), pon el **link de la fuente en un comentario**.

## 5. Verificación

Tú no puedes hacer `docker build` en tu entorno (no tienes acceso para bajar imágenes), así que:

- Lo que **sí** quiero que hagas: instalar las dependencias, levantar la API en local con `uvicorn`, y hacer `curl` a `/health` y a `/docs` (y si quieres a `/openapi.json`). Enséñame los outputs.
- Revisa el Dockerfile con mucho cuidado (rutas, orden de las instrucciones, que el `COPY` y el `.dockerignore` cuadren) porque no lo vas a poder probar tú.
- Luego dame los **comandos exactos para mi Mac**, paso a paso:
  1. `docker build` (con un nombre de imagen claro, tipo `practice1`).
  2. `docker run -p 8000:8000 ...`.
  3. Cómo comprobar `/health` con curl.
  4. Abrir `http://localhost:8000/docs` en el navegador y hacer la captura.
  5. Dónde guardar la captura: `screenshots/p1/ex1_docs.png` (crea la carpeta si hace falta, con un `.gitkeep`).
  6. Cómo parar y borrar el contenedor.
  - Y si hay algún error típico (Docker Desktop no abierto, puerto 8000 ocupado…), dime cómo solucionarlo.

## 6. EXPLÍCAMELO TODO (esto es lo más importante)

Cuando acabes, quiero una sección súper bien explicada, como si fueras mi profe, con:

- **Cada archivo que has creado o cambiado**: para qué sirve y cómo encaja en el proyecto.
- **Cada línea que no sea obvia**: por qué cada instrucción del Dockerfile (`FROM`, `WORKDIR`, `COPY`, `RUN`, `EXPOSE`, `CMD`…), por qué el orden importa para la caché, por qué `0.0.0.0` y no `127.0.0.1`, qué es uvicorn y qué relación tiene con FastAPI (ASGI), qué hace el `-p 8000:8000`, qué hace el `.dockerignore`, de dónde sale `/docs` (Swagger / OpenAPI) sin que lo hayamos programado…
- **2-3 preguntas que me podría hacer el profe** sobre este ejercicio, con sus respuestas.

Todo bien estructurado, con títulos, para que lo pueda repasar después.

## 7. Git

- Haz **commits pequeños y lógicos**, nunca uno gigante con todo. Mensajes en inglés, estilo conventional commits. Por ejemplo:
  - `feat(api): add FastAPI app with /health endpoint`
  - `build: add requirements.txt`
  - `build: add Dockerfile and .dockerignore`
  - `docs: add ex1 prompt to PROMPTS.md`
- **No hagas push**, solo commits en local. El push lo hago yo.
- No subas imágenes grandes ni nada pesado.

## 8. PROMPTS.md

En la práctica hay que guardar todos los prompts que usamos con IA. Entonces:

- Si no existe, crea `PROMPTS.md` en la raíz con un título general y una sección por ejercicio con esta estructura:

```markdown
## Ejercicio 1 – FastAPI + Docker

### Prompt
(este prompt entero, tal cual, sin cambiar nada)

### Qué hizo la IA
(resumen corto de lo que has hecho)

### Qué tuve que arreglar a mano
TODO (Julio): rellenar después de probarlo en mi Mac.

### Cómo lo he verificado
(los comandos y outputs de la verificación en local + "captura de /docs desde el contenedor en screenshots/p1/ex1_docs.png")
```

- Pega **este prompt literal** en la parte de "Prompt".

## 9. Si algo no está claro

Si hay algo ambiguo, toma tú una decisión razonable y explícame por qué la has tomado. Pero no te inventes requisitos que no están en el enunciado ni adelantes ejercicios siguientes.

¡Gracias!
~~~~

### Qué hizo la IA

- Creó el paquete `app/` (`app/__init__.py`, `app/main.py`) con la instancia
  de FastAPI (título "practice1 – JPEG as a Service", versión 0.1.0) y un
  único endpoint `GET /health` que devuelve `{"status": "ok"}`.
- Añadió `requirements.txt` con `fastapi==0.165.2` y `uvicorn==0.55.0`
  (versiones fijadas).
- Añadió un `Dockerfile` basado en `python:3.13-slim`: instala primero las
  dependencias, luego copia solo `app/`, expone el 8000 y arranca
  `uvicorn app.main:app --host 0.0.0.0 --port 8000`.
- Añadió un `.dockerignore` (excluye `.git`, cachés, venvs, carpetas de
  resultados del S1, `screenshots/`, imágenes sueltas, `*.md`…).
- Añadió un `.gitignore` básico (no existía) y la carpeta
  `screenshots/p1/` con un `.gitkeep`.
- No tocó ningún archivo del S1 (`first_seminar.py`, imágenes,
  `AI_REVIEW.md`, `README.md`).

### Qué tuve que arreglar a mano

Nada en el código: el Dockerfile y la API funcionaron a la primera en mi Mac (`docker build` + `docker run`). Lo único fue que Docker Desktop se quedó colgado al abrirlo y tuve que forzar su cierre antes de poder construir la imagen.

### Cómo lo he verificado

Verificación en local (sin Docker, en el entorno de la IA, Python 3.13):

```text
$ pip install -r requirements.txt
$ python3 -m flake8 app/ && python3 -m pycodestyle app/
(sin errores -> PEP8 OK)

$ uvicorn app.main:app --host 127.0.0.1 --port 8000
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)

$ curl -i http://127.0.0.1:8000/health
HTTP/1.1 200 OK
server: uvicorn
content-length: 15
content-type: application/json

{"status":"ok"}

$ curl -s -o /dev/null -w "%{http_code} %{content_type}\n" http://127.0.0.1:8000/docs
200 text/html; charset=utf-8

$ curl -s http://127.0.0.1:8000/docs | grep "<title>"
    <title>practice1 – JPEG as a Service - Swagger UI</title>

$ curl -s http://127.0.0.1:8000/openapi.json
{"openapi":"3.1.0","info":{"title":"practice1 – JPEG as a Service", ...
 "version":"0.1.0"},"paths":{"/health":{"get":{...}}}}
```

- También se probó arrancando con `--host 0.0.0.0` (igual que el `CMD` del
  Dockerfile), en un entorno virtual limpio con solo `requirements.txt` y
  `app/`, y `/health` respondía tanto por `127.0.0.1` como por la IP de red.
- Se comprobó el `.dockerignore` con un build de prueba `FROM scratch`: el
  contexto de build solo contiene `app/__init__.py`, `app/main.py`,
  `first_seminar.py` y `requirements.txt` (~17 kB).
- El `docker build` real no se pudo ejecutar en el entorno de la IA (sin
  acceso al registro de imágenes).

Captura de /docs desde el contenedor en `screenshots/p1/ex1_docs.png`.
