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

## Ejercicio 2 – FFmpeg en su propio contenedor

### Prompt

~~~~markdown
# P1 "Ship it! JPEG as a Service" – Ejercicio 2: FFmpeg en su propio contenedor

Hola! Seguimos con la práctica. Te pongo en contexto rápido y luego te explico qué quiero, ¿vale?

## 1. Contexto del proyecto

Estoy haciendo la práctica P1 de la asignatura de codificación de vídeo de la UPF, que se llama **"Ship it! JPEG as a Service"**. La idea es coger lo que hicimos en el seminario S1 ("Build your own JPEG") y convertirlo poco a poco en una API de verdad, con FastAPI y Docker.

El **ejercicio 1 ya está hecho** y commiteado en esta rama (`Julio-Caballero`). Ahora mismo el repo tiene:

- `app/` (`__init__.py`, `main.py`): la API de FastAPI con un único endpoint `GET /health`.
- `requirements.txt` (fastapi + uvicorn con versiones fijadas).
- `Dockerfile` en la raíz: imagen de la API, basada en `python:3.13-slim`, arranca con uvicorn en el puerto 8000.
- `.dockerignore` y `.gitignore`.
- `PROMPTS.md`: con la sección del ejercicio 1 (míratela, quiero que la del ejercicio 2 siga la misma estructura).
- `screenshots/p1/ex1_docs.png`.
- Las cosas del S1: `first_seminar.py`, `foto.jpeg`, carpetas de resultados (`ex3 - ...`, `ex4 - resized images`, `ex8 - comparision`), `screenshots/ffmpeg -version.png` y `screenshots/ffmpeg -codecs.png`, `README.md`, `AI_REVIEW.md`.

**No toques nada del ejercicio 1 ni del S1** (salvo lo que te digo abajo del `.dockerignore`, y solo si hace falta).

Lo que viene después (que **NO** tienes que hacer ahora, solo para que sepas hacia dónde vamos): en el ex3 migramos el S1 a `app/`, `services/`, `tests/`; en el ex4 hacemos endpoints; y en el **ex5 hacemos un docker-compose donde la API llama al contenedor de FFmpeg**, seguramente compartiendo un volumen en `/data`. Entonces lo que hagas ahora tiene que quedar fácil de usar luego desde compose, pero sin hacer el compose todavía.

## 2. Enunciado del ejercicio 2

> FFmpeg in its own container. Create a container whose only job is running FFmpeg (official image or your own). Deliver: Dockerfile + output of docker run … ffmpeg -version

## 3. Qué quiero que hagas

Lo que vamos a hacer es **solo la parte obligatoria**, ¿vale? Nada de bonus ni puntos extra: ni multi-stage ni compilar FFmpeg.

1. **Carpeta `ffmpeg/`** para todo lo de este contenedor (no lo mezcles con el `Dockerfile` de la API en la raíz).

2. **`ffmpeg/Dockerfile` (tiene que funcionar sí o sí)**:
   - Un contenedor cuyo **único trabajo sea ejecutar FFmpeg**.
   - Sobre la imagen base: ojo, que el enunciado dice "official image", pero que yo sepa **no hay una imagen oficial de FFmpeg en Docker Hub** (Docker Official Images). Las opciones que veo son una imagen de la comunidad (tipo `jrottenberg/ffmpeg` o `linuxserver/ffmpeg`) o una propia partiendo de una base oficial (`debian:bookworm-slim` + `apt-get install ffmpeg`, o `alpine` + `apk add ffmpeg`). Yo me inclino por **la propia y mínima** porque es transparente (se ve exactamente qué hay dentro) y pequeña, pero decide tú y **justifícalo**. Si la mía no es buena idea, dímelo.
   - Versión de la base concreta, nada de `latest`.
   - Que limpie la caché de apt (o equivalente) para que la imagen pese poco.
   - `ENTRYPOINT ["ffmpeg"]` para que el contenedor se use como si fuera el propio comando (`docker run --rm <imagen> -version`), y un `CMD` por defecto que tenga sentido (por ejemplo `-version`).
   - `WORKDIR /data`, pensando en que en el ex5 la API y este contenedor compartan ese volumen.
   - Si tiene sentido, que no corra como root. Si complica las cosas con los permisos del volumen, explícame el trade-off y decide.

3. **`.dockerignore`**: el build context de esta imagen será `ffmpeg/` (o lo que tú veas mejor). Toca el `.dockerignore` **solo si hace falta** y explícame por qué (o por qué no hace falta).

4. **No hagas el docker-compose ni toques la API**. Eso es el ex5.

## 4. Cómo quiero el código

- **Todo comentado** para que yo lo entienda, cada instrucción del Dockerfile. Tengo que entender cada línea porque el profe nos puede preguntar.
- Que sea limpio y ordenado (y si escribes algo de Python, **PEP8**).
- Si sacas algo de internet (docs de Docker, páginas de los paquetes…), pon el **link de la fuente en un comentario**.

## 5. Verificación

Tú no puedes hacer `docker build` en tu entorno (el daemon está pero no puedes bajar imágenes ni acceder a registros), así que:

- Revisa el Dockerfile **con muchísimo cuidado**: nombres de paquetes (que existan en esa versión de Debian/Alpine), rutas, el orden de las instrucciones… Porque no lo vas a poder probar tú.
- Luego dame los **comandos exactos para mi Mac**, paso a paso:
  1. `docker build` de la imagen (con un nombre claro, tipo `practice1-ffmpeg`), desde la raíz del repo.
  2. `docker run --rm <imagen> -version`.
  3. Cómo **guardar ese output en un archivo de texto** (por ejemplo `screenshots/p1/ex2_ffmpeg_version.txt`) y qué captura hacer: `screenshots/p1/ex2_ffmpeg_version.png`.
  4. Un ejemplo de **convertir `foto.jpeg`** montando la carpeta actual como volumen (`-v "$PWD":/data`), para demostrar que el contenedor funciona de verdad con archivos (por ejemplo, redimensionarla o pasarla a otro formato), y cómo comprobar que el archivo de salida aparece en mi carpeta.
  5. `docker images` para ver cuánto pesa la imagen.
  6. Cómo borrar la imagen si quiero rehacerlas.
  - Y los errores típicos (Docker Desktop no abierto, problemas de arquitectura arm64/amd64, archivo de salida que sale con permisos de root…) y cómo solucionarlos.

## 6. EXPLÍCAMELO TODO (esto es lo más importante)

Cuando acabes, quiero una sección súper bien explicada, como si fueras mi profe, con:

- **Cada archivo que has creado o cambiado**: para qué sirve y cómo encaja en el proyecto (y cómo encajará en el ex5).
- **Cada instrucción del Dockerfile**: `FROM`, `RUN`, `WORKDIR`, `ENTRYPOINT`, `CMD`, `USER`…
- Y también:
  - **`ENTRYPOINT` vs `CMD`**: diferencia, cómo se combinan, forma exec (`["ffmpeg"]`) vs forma shell, y por qué aquí usamos `ENTRYPOINT`.
  - Por qué no hay imagen oficial de FFmpeg y por qué has elegido esa base.
  - Qué hace `-v "$PWD":/data` y por qué el `WORKDIR /data`.
  - Lo de arm64 vs amd64 en Mac.
- **2-3 preguntas que me podría hacer el profe** sobre este ejercicio, con sus respuestas.

Todo bien estructurado, con títulos, para que lo pueda repasar después.

## 7. Git

- Haz **commits pequeños y lógicos**, nunca uno gigante con todo. Mensajes en inglés, estilo conventional commits. Por ejemplo:
  - `build(ffmpeg): add minimal FFmpeg Dockerfile`
  - `chore: update .dockerignore for ffmpeg build context` (solo si lo tocas)
  - `docs: add ex2 prompt to PROMPTS.md`
- **No hagas push**, solo commits en local. El push lo hago yo.
- No subas imágenes grandes ni nada pesado.

## 8. PROMPTS.md

Añade al final de `PROMPTS.md` una sección nueva con la misma estructura que la del ejercicio 1:

```markdown
## Ejercicio 2 – FFmpeg en su propio contenedor

### Prompt
(este prompt entero, tal cual, sin cambiar nada)

### Qué hizo la IA
(resumen corto de lo que has hecho, incluidas las decisiones, como la base elegida)

### Qué tuve que arreglar a mano
TODO (Julio): rellenar después de probarlo en mi Mac.

### Cómo lo he verificado
(lo que hayas podido revisar tú + "output de docker run ... -version en screenshots/p1/ex2_ffmpeg_version.txt y captura en screenshots/p1/ex2_ffmpeg_version.png")
```

- Pega **este prompt literal** en la parte de "Prompt" (igual que en el ex1, dentro de un bloque `~~~~markdown`).

## 9. Si algo no está claro

Si hay algo ambiguo, toma tú una decisión razonable y explícame por qué la has tomado. Pero no te inventes requisitos que no están en el enunciado ni adelantes ejercicios siguientes.

¡Gracias!
~~~~

### Qué hizo la IA

- Creó la carpeta `ffmpeg/` con un único archivo, `ffmpeg/Dockerfile`,
  separado del `Dockerfile` de la API de la raíz.
- Base elegida: imagen **propia y mínima** sobre la imagen oficial
  `debian:bookworm-slim` (Debian 12) + `apt-get install
  --no-install-recommends ffmpeg` (FFmpeg 5.1.x de los repos de Debian), en
  un solo `RUN` que borra `/var/lib/apt/lists/*`. Motivo: no existe imagen
  oficial de FFmpeg en Docker Hub; partir de una base oficial es
  transparente (se ve todo lo que hay dentro), con paquetes mantenidos y
  con parches de seguridad de Debian, y multi-arquitectura (arm64 nativo en
  Mac con Apple Silicon). Se descartó Alpine (musl, a veces da problemas
  con librerías) y las imágenes de la comunidad (menos transparentes).
- `ENTRYPOINT ["ffmpeg"]` + `CMD ["-version"]`: el contenedor se usa como
  el propio comando (`docker run --rm practice1-ffmpeg -version`).
- `WORKDIR /data`, pensando en el volumen compartido con la API del ex5.
- Corre como usuario **no root** (`ffmpeg`, UID:GID 1000:1000, dueño de
  `/data`). Trade-off: en Docker Desktop para Mac no afecta a los bind
  mounts; en Linux o en el ex5 puede haber que ajustar permisos (p. ej.
  `--user` / `user:` en compose).
- **No tocó el `.dockerignore`**: el build context de esta imagen es
  `ffmpeg/` (solo contiene el Dockerfile) y Docker solo lee el
  `.dockerignore` de la raíz del context, así que el de la raíz del repo
  ni se usa ni hace falta cambiarlo.
- No hizo docker-compose ni tocó la API, ni nada del ex1 ni del S1.

### Qué tuve que arreglar a mano

Nada en el código: el Dockerfile funcionó a la primera en mi Mac (Apple Silicon, arm64). `docker build` y `docker run --rm practice1-ffmpeg -version` salieron bien (FFmpeg 5.1.9 de Debian 12, compilado para arm64).

### Cómo lo he verificado

Verificación en el entorno de la IA (sin poder hacer `docker build`, no
hay acceso al registro de imágenes):

```text
$ hadolint ffmpeg/Dockerfile
(sin avisos; DL3008 desactivado a propósito y explicado en el Dockerfile)
```

- Revisión manual del Dockerfile: el paquete `ffmpeg` existe en Debian 12
  bookworm (5.1.x); `useradd` (paquete `passwd`) y `/usr/sbin/nologin`
  vienen en `debian:bookworm-slim`; el UID 1000 está libre en esa imagen;
  `/data` se crea y se le da dueño antes de `WORKDIR` y `USER`.
- Se probó en local el comando `useradd` con las mismas opciones y la
  conversión de ejemplo con un ffmpeg local
  (`ffmpeg -i foto.jpeg -vf scale=320:-1 foto_320.png` -> PNG de 320x326).

Output de `docker run ... -version` en
`screenshots/p1/ex2_ffmpeg_version.txt` y captura en
`screenshots/p1/ex2_ffmpeg_version.png`.

## Ejercicio 3 – Migrar el S1

### Prompt

~~~~markdown
# P1 "Ship it! JPEG as a Service" – Ejercicio 3: Migrar el S1

Hola! Seguimos con la práctica. Te pongo en contexto rápido y luego te explico qué quiero, ¿vale?

## 1. Contexto del proyecto

Estoy haciendo la práctica P1 de la asignatura de codificación de vídeo de la UPF, que se llama **"Ship it! JPEG as a Service"**. La idea es coger lo que hicimos en el seminario S1 ("Build your own JPEG") y convertirlo poco a poco en una API de verdad, con FastAPI y Docker.

Los **ejercicios 1 y 2 ya están hechos** y commiteados en esta rama (`Julio-Caballero`). Ahora mismo el repo tiene:

- `app/` (`__init__.py`, `main.py`): la API de FastAPI con un único endpoint `GET /health`.
- `requirements.txt` (fastapi + uvicorn, versiones fijadas).
- `Dockerfile` en la raíz: imagen de la API (`python:3.13-slim`), que copia **solo** `requirements.txt` y `app/`.
- `ffmpeg/Dockerfile`: el contenedor de FFmpeg del ex2.
- `.dockerignore`, `.gitignore`, `PROMPTS.md` (con las secciones del ex1 y ex2: **míratelas**, la del ex3 tiene que seguir la misma estructura), `screenshots/p1/`.
- Las cosas del S1: `first_seminar.py`, `foto.jpeg`, `test_algorithm.png`, las carpetas de resultados (`ex3 - original-chroma-luma`, `ex3 - yuv outputs`, `ex4 - resized images`, `ex8 - comparision`), `README.md` y `AI_REVIEW.md`.

**Léete entero `first_seminar.py` antes de empezar**. Es un único archivo de ~450 líneas con los ejercicios ex2–ex9 del S1, y tiene bastantes cosas feas que justamente son las que hay que arreglar al migrar:

- `ColorTranslator` (ex2): `rgb_to_yuv` / `yuv_to_rgb` están escritas **sin `self` ni `@staticmethod`**, y el código de prueba (con prints) está **dentro del cuerpo de la clase**.
- `resize` (ex4): llama a ffmpeg con `subprocess`, pero está **indentada dentro de `ColorTranslator` sin querer**, escribe el output con un nombre fijo en la carpeta actual y no mira si ffmpeg ha fallado.
- `zigzag` / `inverse_zigzag` (ex5), la clase `DCT` con `dct`, `idct`, `quantize`, `dequantize` y la tabla `tabla` (ex6), `rle` / `inverse_rle` (ex7).
- ex8: el pipeline mini-JPEG + PSNR + comparación con ffmpeg, **todo a nivel de módulo**: lee `foto.jpeg`, guarda PNGs, ejecuta ffmpeg…
- ex9: la clase `DWT` con `pywt` (`encode`, `decode`, `show_subbands`).
- Muchos prints y código de demo a nivel de módulo, y las respuestas escritas del S1 como comentarios (con los resultados que nos salieron).

Y **léete también `AI_REVIEW.md`**: es la revisión con IA que hicimos en el S1 (ex10). Ojo con dos cosas:

1. Dice que la IA generó **135 tests de pytest en `tests/`**, pero **esa carpeta nunca se subió al repo**. O sea, los tests del S1 no existen aquí. Entonces "los tests del S1 tienen que seguir pasando" en la práctica significa que **hay que recrearlos**, usando la lista y descripciones de `AI_REVIEW.md` (T1–T71, las referencias que usan: orden zigzag estándar, tabla K.1 de T.81, fórmulas JFIF, ejemplo 8×8 de Wikipedia, round-trips…) como guía. Y esto lo quiero contado **con honestidad** en `PROMPTS.md`.
2. `AI_REVIEW.md` habla de funciones que **no están** en `first_seminar.py` (por ejemplo `rle_jpeg_encode/decode`, `MiniJPEG`, `ffmpeg_jpeg`, `psnr` como función). Eso es porque describe una versión que no se subió. **Manda el código real** de `first_seminar.py`, no el documento: no te inventes funciones que no existan solo porque salen en el review.

Lo que viene después (que **NO** tienes que hacer ahora, solo para que sepas hacia dónde vamos): en el **ex4 hacemos los endpoints** (color, resize, chroma, jpeg-encode) que llamarán a lo que hagas ahora; en el ex5 el docker-compose con la API y el contenedor de FFmpeg; luego `/battle`, tests con coverage, README con mermaid, etc. Entonces lo que hagas ahora tiene que quedar fácil de llamar desde la API, pero sin adelantar trabajo.

## 2. Enunciado del ejercicio 3

> Migrate S1. Move your S1 code into a clean structure: app/ (API), services/ (your classes), tests/. No copy-paste of one huge file: split it into modules that make sense. The AI can help, but you decide the structure. Your S1 tests must keep passing. Deliver: repo structure + S1 tests passing.

## 3. Qué quiero que hagas

El enunciado dice que la estructura **la decido yo**, así que aquí va mi propuesta. Síguela; si ves algo claramente mal o que no tiene sentido, dímelo y explícame por qué antes de cambiarlo (o cámbialo y justifícalo muy bien), pero no reorganices a tu gusto.

### 3.1. Estructura que quiero

```text
app/                    # la API (se queda como está: NO añadas endpoints, eso es el ex4)
services/
  __init__.py
  color.py              # ColorTranslator (RGB <-> YUV, ex2)
  resize.py             # resize con ffmpeg vía subprocess (ex4 del S1)
  zigzag.py             # zigzag / inverse_zigzag (ex5)
  dct.py                # clase DCT + cuantización (ex6)
  rle.py                # rle / inverse_rle (ex7)
  metrics.py            # PSNR y cualquier cosa compartida
  mini_jpeg.py          # el pipeline del ex8 como funciones reutilizables
  dwt.py                # clase DWT (ex9)
tests/
  conftest.py           # fixtures compartidas, si hace falta
  test_color.py
  test_resize.py
  test_zigzag.py
  test_dct.py
  test_rle.py
  test_metrics.py
  test_mini_jpeg.py
  test_dwt.py
s1/                     # el S1 original, como referencia
```

- `mini_jpeg.py`: el ex8 convertido en funciones que se puedan reutilizar. Por ejemplo, algo que reciba una imagen en gris (array de numpy) y una calidad `q` y devuelva la reconstrucción, el número de pares RLE (o los símbolos) y el PSNR. Que lo pueda llamar tal cual un endpoint en el ex4. La comparación con ffmpeg del ex8 era un experimento: decide si tiene sentido como función en `services/` o si se queda solo en `s1/`, y explícamelo.
- `tests/`: un archivo de test por módulo de `services/`, y `conftest.py` solo si lo necesitas de verdad.

### 3.2. Reglas de la migración

1. **Cero efectos secundarios al importar**: ni prints, ni escribir archivos, ni leer `foto.jpeg`, ni llamar a ffmpeg. `import services.dct` no tiene que hacer nada más que definir cosas.
2. **Métodos bien hechos**: `@staticmethod` donde no se use estado y `self` donde sí; **type hints** y **docstrings** en todo lo público.
3. **Los algoritmos y los números NO cambian**: mismas fórmulas de color, misma tabla de cuantización (`tabla`) y misma fórmula de escala, mismo orden zigzag (con los dos bucles, como lo hice yo, que es lo que el ex5 pedía explicar), mismo RLE. Los resultados tienen que coincidir con los que hay en los comentarios del S1 (por ejemplo los del ex8: q90 → 98970 pares / PSNR 58.95, q50 → 76594 / 46.83, q10 → 47986 / 36.59).
4. **Arregla solo bugs obvios** y **haz una lista explícita** de cada uno (qué era, por qué es un bug, cómo lo arreglas). Usa `AI_REVIEW.md` como guía de lo que ya decidimos:
   - Los que se **aceptaron** y aplican al código real: R2 (`resize` dentro de la clase), R3 (`@staticmethod`), R4/R1 (demo fuera de la clase / del módulo), R6 (validar `q` en 1..100 con `ValueError`), R7 (`dct` con entrada `uint8`), R15 (PSNR: comprobar shapes y devolver `inf` si MSE = 0), R16 (comprobar el return code de ffmpeg), R17 (0/0 en `show_subbands`).
   - Los que se **rechazaron** NO los apliques: R5 (no hacer clip/round dentro de `rgb_to_yuv`, ni renombrar), R9 (se queda `np.round`), R11 (no reescribir el zigzag con lambda), R12, R18, R19b. Tampoco renombres `tabla` ni los identificadores en castellano.
   - R8a (`5000 // q`): **no lo apliques**, quiero el comportamiento numérico idéntico al S1. Solo coméntalo.
   - Si el arreglo de algo que no esté en esta lista te parece necesario, pregúntamelo o justifícalo muy bien.
5. Que todo trabaje con **arrays de numpy y rutas** (no con nombres de archivo fijos), para que los endpoints del ex4 lo puedan llamar.
6. **`resize`**: sigue usando ffmpeg con `subprocess` (mismo filtro `scale=iw/N:ih/N`), pero que reciba la ruta de entrada, la de salida y el factor, y que **compruebe el return code** (y lance un error claro si falla). Sus tests tienen que **mockear `subprocess`** (y, si quieres un test real, que se haga **skip si ffmpeg no está instalado** con `shutil.which`).

### 3.3. Qué hacer con `first_seminar.py` y lo del S1

- **No lo borres**: mueve `first_seminar.py`, `foto.jpeg`, `test_algorithm.png` y las carpetas de resultados del S1 a una carpeta `s1/` con **`git mv`** (así se conserva el historial y se quedan las respuestas escritas del S1 como referencia). Las capturas de `screenshots/` se quedan donde están.
- `README.md` y `AI_REVIEW.md` **no los toques** (el README es el ex8).
- `.dockerignore` / `.gitignore`: actualiza rutas **solo si hace falta** (por ejemplo, que `s1/` no entre en el build context) y explícame por qué.
- **`Dockerfile` de la raíz**: añade la línea que copia `services/` a la imagen, porque en el ex4 la API importará `services`. Nada más.
- **Requirements**:
  - `requirements.txt` (runtime): lo que ya hay + `numpy`, `scipy`, `pillow`, `PyWavelets`, con **versiones fijadas**.
  - `requirements-dev.txt` (desarrollo/tests): `pytest` (y flake8/pycodestyle si los usas para verificar), versiones fijadas. Si tiene sentido que haga `-r requirements.txt`, explícamelo.
- Si hace falta configurar pytest para que encuentre el paquete `services` (por ejemplo un `pytest.ini` o `pyproject.toml` con `pythonpath`/`testpaths`), hazlo y explícame qué hace.

### 3.4. Tests

- Recrea los tests del S1 a partir de `AI_REVIEW.md`, repartidos por módulo, contra el **comportamiento original** del S1 (más los arreglos de la lista de arriba).
- Las referencias de los valores esperados tienen que ser **independientes de mi código** siempre que se pueda (zigzag estándar, fórmulas JFIF a mano, ejemplo de Wikipedia, round-trips, propiedades), no copiar lo que saca mi función.
- Los tests que en el review eran `xfail` por un bug que ahora arreglas → ahora son **tests normales de regresión** (sin `xfail`).
- Usa fixtures y `parametrize` donde tenga sentido.
- Un test de regresión que compruebe que el mini-JPEG con `s1/foto.jpeg` da los mismos números que en el S1 (con una tolerancia razonable para el PSNR) estaría bien; que haga skip si la imagen no está.
- **No modifiques el código para que pasen los tests** a escondidas: si un test falla, dime por qué y decidimos.

## 4. Cómo quiero el código

- **Todo comentado** para que yo lo entienda. Tengo que entender cada línea porque el profe nos puede preguntar.
- Sigue **PEP8** (suma puntos).
- Si sacas algo de internet (docs de pytest, `unittest.mock`, numpy, pywt, la fórmula de YCbCr…), pon el **link de la fuente en un comentario**.
- Nada de bonus ni puntos extra.

## 5. Verificación

Aquí tú sí puedes probar casi todo (tienes Python):

- Instala `requirements.txt` + `requirements-dev.txt` y ejecuta `python -m pytest -v`. Enséñame el output (número de tests, todos pasando, y cuáles hacen skip y por qué).
- `flake8` / `pycodestyle` sobre `app/`, `services/` y `tests/` sin errores.
- `python -c "import services.dct"` (y el resto de módulos) **no imprime nada**.
- `tree` de la nueva estructura (sin las imágenes, por ejemplo con `tree -I '*.png|*.jpg|*.jpeg|*.yuv'`).
- Comprueba que la API sigue arrancando (`uvicorn` + `curl /health`), que el ex4 no está adelantado.
- Revisa el Dockerfile con cuidado (no puedes hacer `docker build`).

Luego dame los **comandos exactos para mi Mac**, paso a paso:

1. Crear y activar el entorno virtual: `python3 -m venv .venv` y `source .venv/bin/activate` (y recuérdame que `.venv/` está en el `.gitignore`).
2. `pip install -r requirements.txt -r requirements-dev.txt`.
3. `python -m pytest -v` → captura en `screenshots/p1/ex3_tests.png`.
4. La estructura del repo: con `tree` (`brew install tree`) o, si no lo tengo, con `find`, o el explorador de VS Code → captura en `screenshots/p1/ex3_structure.png`.
5. (Opcional) rebuild de la imagen de la API para comprobar que sigue funcionando con `services/` dentro.
- Y los errores típicos (no activar el venv, `ModuleNotFoundError: services`, ffmpeg no instalado en el Mac…) y cómo solucionarlos.

## 6. EXPLÍCAMELO TODO (esto es lo más importante)

Cuando acabes, quiero una sección súper bien explicada, como si fueras mi profe, con:

- **Cada archivo/módulo nuevo**: qué contiene y **por qué esa división** (por qué color, zigzag, dct, rle… van separados, qué va en `metrics.py`, por qué `mini_jpeg.py` usa los otros módulos).
- **Qué ha cambiado respecto al S1 y por qué**, función por función, y la **lista de bugs arreglados**.
- Y también:
  - Qué es un **paquete** de Python y para qué sirve `__init__.py`.
  - **Cómo funcionan los imports** (`from services.dct import DCT`, imports absolutos vs relativos, por qué funcionan desde la raíz del repo y desde pytest).
  - Por qué **no debe haber efectos secundarios al importar** (y qué es `if __name__ == "__main__":`).
  - **Cómo descubre pytest los tests** (nombres de archivos y funciones, `conftest.py`).
  - **Fixtures** y **`parametrize`**: qué son, con un ejemplo de mis tests.
  - **Mockear `subprocess`**: qué es un mock, por qué se hace aquí y cómo comprobamos el comando que se habría ejecutado.
  - Por qué separar `requirements.txt` y `requirements-dev.txt`.
  - Por qué `git mv` y no borrar + crear.
- **2-3 preguntas que me podría hacer el profe** sobre este ejercicio, con sus respuestas.

Todo bien estructurado, con títulos, para que lo pueda repasar después.

## 7. Git

- Haz **commits pequeños y lógicos**, nunca uno gigante con todo. Mensajes en inglés, estilo conventional commits. Por ejemplo:
  - `chore: move S1 script and results into s1/`
  - `refactor(services): extract ColorTranslator into services/color.py`
  - `test: add tests for services.color`
  - (lo mismo para cada módulo: resize, zigzag, dct, rle, metrics, mini_jpeg, dwt)
  - `build: add services/ to API image and split requirements`
  - `docs: add ex3 prompt to PROMPTS.md`
- **No hagas push**, solo commits en local. El push lo hago yo.
- No subas imágenes nuevas ni nada pesado (las que mueves con `git mv` ya estaban).

## 8. PROMPTS.md

Añade al final de `PROMPTS.md` una sección nueva con la misma estructura que las del ex1 y ex2:

```markdown
## Ejercicio 3 – Migrar el S1

### Prompt
(este prompt entero, tal cual, sin cambiar nada)

### Qué hizo la IA
(resumen corto: estructura final, qué se movió a s1/, bugs arreglados, cambios en Dockerfile y requirements, y que los tests del S1 se han RECREADO a partir de AI_REVIEW.md porque la carpeta tests/ nunca se subió)

### Qué tuve que arreglar a mano
TODO (Julio): rellenar después de probarlo en mi Mac.

### Cómo lo he verificado
(output de pytest, flake8, el import sin prints, el tree + "captura de la estructura en screenshots/p1/ex3_structure.png y de pytest -v en screenshots/p1/ex3_tests.png")
```

- Pega **este prompt literal** en la parte de "Prompt" (igual que en el ex1 y ex2, dentro de un bloque `~~~~markdown`).

## 9. Si algo no está claro

Si hay algo ambiguo, toma tú una decisión razonable y explícame por qué la has tomado. Pero no te inventes requisitos que no están en el enunciado ni adelantes ejercicios siguientes (nada de endpoints nuevos, compose ni coverage).

¡Gracias!
~~~~

### Qué hizo la IA

- **Estructura final**: `app/` (sin cambios, solo `GET /health`),
  `services/` con un módulo por tema (`color.py`, `resize.py`, `zigzag.py`,
  `dct.py`, `rle.py`, `metrics.py`, `mini_jpeg.py`, `dwt.py`), `tests/` con
  un `test_<módulo>.py` por cada módulo de `services/` más `conftest.py`
  (fixtures compartidas: el bloque 8x8 de Wikipedia y la ruta de
  `s1/foto.jpeg`), y `pytest.ini` (`testpaths = tests`, `pythonpath = .`).
- **Movido a `s1/` con `git mv`** (el historial lo ve como renombrado):
  `first_seminar.py`, `foto.jpeg`, `test_algorithm.png` y las 4 carpetas de
  resultados (`ex3 - …`, `ex4 - resized images`, `ex8 - comparision`).
  `screenshots/`, `README.md` y `AI_REVIEW.md` no se tocaron.
- **Algoritmos y números idénticos al S1**: mismas fórmulas de color, misma
  `tabla` y misma escala (`5000 / q`, R8a solo comentada), mismo zigzag con
  los dos bucles, mismo RLE. El mini-JPEG con `s1/foto.jpeg` da exactamente
  98970 / 76594 / 47986 pares y PSNR 58.95 / 46.83 / 36.59 dB.
- **Bugs arreglados** (todos aceptados en `AI_REVIEW.md`): R2 (`resize`
  estaba dentro de `ColorTranslator` por la indentación → función del
  módulo `services/resize.py`), R3 (`@staticmethod` en `rgb_to_yuv` /
  `yuv_to_rgb`, también en `DCT.dct` / `DCT.idct`), R1/R4 (nada de demo ni
  prints en las clases ni a nivel de módulo: importar no hace nada), R6
  (`q` fuera de 1..100 → `ValueError`), R7 (`DCT.dct` pasa a float antes del
  `-128`, con `uint8` daba DC +1526 en vez de −415), R15 (`psnr` comprueba
  shapes y devuelve `inf` si MSE = 0), R16 (`resize` mira el return code de
  ffmpeg y lanza `FFmpegError`), R17 (0/0 en `show_subbands` con bandas
  todo a cero). El cálculo de la tabla escalada, que estaba duplicado en
  `quantize` y `dequantize`, se juntó en un helper privado (R10, parte
  aceptada) para que la validación de R6 sea la misma en los dos.
- **`mini_jpeg.py`**: el ex8 como funciones (`load_grayscale`,
  `crop_to_multiple_of_8`, `encode_block`, `decode_block` y
  `compress(img, q)` → `MiniJpegResult(reconstruction, rle_pairs, psnr)`).
  La comparación con ffmpeg del ex8 se queda solo en `s1/` (era un
  experimento que escribe archivos y depende del encoder instalado).
- **Dockerfile**: solo se añadió `COPY ./services ./services`.
  **`.dockerignore`**: las 4 carpetas `ex…` de la raíz (que ya no existen)
  se sustituyen por `s1/`. `.gitignore` no hacía falta tocarlo.
- **Requirements**: `requirements.txt` = fastapi + uvicorn + `numpy==2.5.5`,
  `scipy==1.18.1`, `pillow==13.0.0`, `PyWavelets==1.10.0`;
  `requirements-dev.txt` = `-r requirements.txt` + `pytest==9.2.0` +
  `flake8==7.5.0` (no entra en la imagen Docker).
- **Los tests del S1 se han RECREADO**: según `AI_REVIEW.md` la IA del S1
  generó 135 tests en `tests/`, pero esa carpeta **nunca se subió al repo**,
  así que no había tests que "siguieran pasando". Se escribieron de nuevo
  (166 casos contando los `parametrize`) usando como guía las descripciones
  de `AI_REVIEW.md` y sus mismas referencias independientes: orden zigzag
  estándar (T.81 / `jpeg_natural_order` de libjpeg), tabla K.1, fórmulas
  JFIF calculadas a mano, el ejemplo 8x8 de Wikipedia (DC −415 y la
  secuencia zigzag cuantizada del artículo), la escala del IJG a mano,
  Parseval y round-trips. No son los mismos 135 tests ni tienen la misma
  numeración: donde un test corresponde claramente a uno descrito en el
  review se indica (p. ej. "review T12"). Los que en el review eran
  `xfail` por bugs que ahora están arreglados (T7, T8, T26, T34, T60, T70)
  son tests normales de regresión. Los de funciones que no existen en
  `first_seminar.py` (`rle_jpeg_*`, `MiniJPEG`, `ffmpeg_jpeg`: T48, T62) y
  el smoke test del script entero (T71) no se recrearon; en su lugar hay
  un test de regresión con los números del ex8 sobre `s1/foto.jpeg`.

### Qué tuve que arreglar a mano

Nada en el código: los 166 tests pasan en mi Mac. Lo único fue el entorno: el `pip install` fallaba porque el venv usaba el Python 3.9 que trae macOS (pip 21.2.4), y FastAPI 0.165 y las versiones fijadas de numpy/scipy piden Python ≥ 3.11. Instalé Python 3.13 con Homebrew (`brew install python@3.13`, la misma versión que la imagen de Docker), recreé el venv con `python3.13 -m venv .venv` y ya instaló todo.

### Cómo lo he verificado

Verificación en el entorno de la IA (Python 3.13, entorno virtual limpio con
`pip install -r requirements.txt -r requirements-dev.txt`, ffmpeg 6.1.1):

```text
$ python -m pytest -v
...
============================= 166 passed in 5.89s ==============================

# Sin ffmpeg en el PATH (simulado): los tests reales de resize hacen skip
$ python -m pytest -q -rs
SKIPPED [3] tests/test_resize.py:85: ffmpeg no está instalado
SKIPPED [1] tests/test_resize.py:101: ffmpeg no está instalado
162 passed, 4 skipped

# Sin s1/foto.jpeg (simulado): el test de regresión del ex8 hace skip
SKIPPED [3] tests/test_mini_jpeg.py:113: no está s1/foto.jpeg

$ flake8 app services tests
(sin errores -> PEP8 OK)

$ for m in color resize zigzag dct rle metrics mini_jpeg dwt; do
>   python -c "import services.$m"; done
(no imprime nada)

$ uvicorn app.main:app  +  curl http://127.0.0.1:8000/health
{"status":"ok"}            (rutas en /openapi.json: solo /health)

$ tree -I '*.png|*.jpg|*.jpeg|*.yuv|__pycache__' --dirsfirst
.
|-- app
|   |-- __init__.py
|   `-- main.py
|-- ffmpeg
|   `-- Dockerfile
|-- s1
|   |-- ex3\ -\ original-chroma-luma
|   |-- ex3\ -\ yuv\ outputs
|   |-- ex4\ -\ resized\ images
|   |-- ex8\ -\ comparision
|   `-- first_seminar.py
|-- screenshots
|   `-- p1
|       `-- ex2_ffmpeg_version.txt
|-- services
|   |-- __init__.py
|   |-- color.py
|   |-- dct.py
|   |-- dwt.py
|   |-- metrics.py
|   |-- mini_jpeg.py
|   |-- resize.py
|   |-- rle.py
|   `-- zigzag.py
|-- tests
|   |-- conftest.py
|   |-- test_color.py
|   |-- test_dct.py
|   |-- test_dwt.py
|   |-- test_metrics.py
|   |-- test_mini_jpeg.py
|   |-- test_resize.py
|   |-- test_rle.py
|   `-- test_zigzag.py
|-- AI_REVIEW.md
|-- Dockerfile
|-- PROMPTS.md
|-- README.md
|-- pytest.ini
|-- requirements-dev.txt
`-- requirements.txt
```

- Se comprobó que hay wheels de numpy, scipy, pillow y PyWavelets para
  Python 3.13 en Linux amd64/arm64 (la imagen Docker) y macOS arm64. El
  `docker build` real no se pudo ejecutar en el entorno de la IA.

Captura de la estructura en `screenshots/p1/ex3_structure.png` y de
`pytest -v` en `screenshots/p1/ex3_tests.png`.

## Ejercicio 4 – Cuatro endpoints

### Prompt

~~~~markdown
# P1 "Ship it! JPEG as a Service" – Ejercicio 4: Cuatro endpoints

Hola! Seguimos con la práctica. Te pongo en contexto rápido y luego te explico qué quiero, ¿vale?

## 1. Contexto del proyecto

Estoy haciendo la práctica P1 de la asignatura de codificación de vídeo de la UPF, que se llama **"Ship it! JPEG as a Service"**. La idea es coger lo que hicimos en el seminario S1 ("Build your own JPEG") y convertirlo poco a poco en una API de verdad, con FastAPI y Docker.

Los **ejercicios 1, 2 y 3 ya están hechos** y commiteados en esta rama (`Julio-Caballero`). Ahora mismo el repo tiene:

- `app/` (`__init__.py`, `main.py`): la API de FastAPI con un único endpoint `GET /health`.
- `services/`: el S1 migrado, sin efectos secundarios al importar. Lo que vas a usar sobre todo:
  - `color.py`: `ColorTranslator.rgb_to_yuv(r, g, b)` / `yuv_to_rgb(y, u, v)` (estáticos, devuelven floats **sin redondear ni recortar**: el rojo puro da V = 255.5, y eso es a propósito, R5 del review).
  - `resize.py`: `resize(input_path, output_path, factor)` con ffmpeg vía `subprocess` (filtro `scale=iw/N:ih/N`), y la excepción `FFmpegError` si ffmpeg devuelve != 0.
  - `mini_jpeg.py`: `load_grayscale(path)`, `crop_to_multiple_of_8(img)`, `compress(img, q)` → `MiniJpegResult(reconstruction, rle_pairs, psnr)`. Ojo: es **solo en gris** y `q` fuera de 1..100 lanza `ValueError`.
  - `metrics.py` (`mse`, `psnr`, que devuelve `inf` si MSE = 0), `zigzag.py`, `dct.py`, `rle.py`, `dwt.py`.
- `tests/`: 166 tests pasando (uno por módulo de `services/`; `test_resize.py` mockea `subprocess.run` y tiene un test real con `skipif` si no hay ffmpeg). `pytest.ini`.
- `requirements.txt` (fastapi, uvicorn, numpy, scipy, pillow, PyWavelets, versiones fijadas) y `requirements-dev.txt` (`-r requirements.txt` + pytest + flake8).
- `Dockerfile` en la raíz (`python:3.13-slim`, copia `requirements.txt`, `app/` y `services/`) y `ffmpeg/Dockerfile` (el contenedor de FFmpeg del ex2: Debian + ffmpeg, `ENTRYPOINT ["ffmpeg"]`, `WORKDIR /data`).
- `s1/` con el S1 original (`first_seminar.py`, `foto.jpeg`…), `PROMPTS.md` (con las secciones del ex1, ex2 y ex3: **míratelas**, la del ex4 tiene que seguir la misma estructura), `screenshots/p1/`.

**Léete el código de `services/` antes de empezar** y usa los nombres reales de las funciones. Y mira también en `s1/first_seminar.py` el ex3 del S1 ("chroma lie", los comandos de ffmpeg con `-pix_fmt yuv420p` etc.) y el comentario del ex8 sobre los bytes (pares RLE × 2 números).

Lo que viene después (que **NO** tienes que hacer ahora, solo para que sepas hacia dónde vamos): en el **ex5 hacemos el docker-compose donde la API llama al contenedor de FFmpeg**; luego `/battle`, en el **ex7 los tests de los endpoints** (los genera la IA ahí), README con mermaid, y en el **ex10 lo de los ataques** a la API. Entonces lo que hagas ahora tiene que dejar eso fácil, pero sin adelantar trabajo.

## 2. Enunciado del ejercicio 4

> Four endpoints. POST /color/rgb-to-yuv → JSON in, JSON out. POST /image/resize → upload an image, get the resized image back. POST /image/chroma → upload an image, choose 4:4:4 / 4:2:2 / 4:2:0, get it back. POST /jpeg/encode → your mini-JPEG: returns the size and the PSNR. Deliver: screenshot of each endpoint working in /docs

## 3. Qué quiero que hagas

Lo que vamos a hacer es **solo la parte obligatoria**, ¿vale? Nada de bonus ni puntos extra, ni endpoints de más.

### 3.1. Estructura

```text
app/
  main.py          # crea la app, deja /health y hace include_router de los 3 routers
  schemas.py       # modelos de Pydantic (entrada/salida JSON)
  routers/
    __init__.py
    color.py       # POST /color/rgb-to-yuv
    image.py       # POST /image/resize y POST /image/chroma
    jpeg.py        # POST /jpeg/encode
services/
  chroma.py        # NUEVO: el submuestreo de croma con ffmpeg
tests/
  test_chroma.py   # NUEVO: tests solo del servicio nuevo
```

- Cada router con `APIRouter(prefix=..., tags=[...])` para que en `/docs` salgan agrupados, y `app/main.py` los incluye con `app.include_router(...)`.
- **Los routers no tienen lógica de algoritmos**: reciben la petición, validan, llaman a `services/` y devuelven la respuesta. Nada de fórmulas ni comandos de ffmpeg dentro de `app/`.

### 3.2. `POST /color/rgb-to-yuv`

- Entrada JSON con un modelo `RGBIn` en `app/schemas.py`: `r`, `g`, `b` enteros validados con `Field(ge=0, le=255)` (y una descripción y un ejemplo para que `/docs` salga rellenado).
- Salida con un modelo `YUVOut` (`y`, `u`, `v` en float) puesto como `response_model`.
- Llama a `ColorTranslator.rgb_to_yuv`. **No redondees ni recortes** (mantenemos la decisión R5: que se vea el 255.5 del rojo).

### 3.3. `POST /image/resize`

- Subida de imagen con `UploadFile` + `factor` entero validado (por ejemplo 2..16; decide si va como `Query` o `Form` y explícame por qué).
- Usa `services.resize.resize` (ffmpeg) y devuelve el **PNG** redimensionado (`Response` / `FileResponse` / `StreamingResponse` con `media_type="image/png"`: elige y justifícalo).
- Archivos temporales con `tempfile.TemporaryDirectory()`: **nunca escribas dentro del repo** y que se borre todo al acabar (ojo con `FileResponse`, que lee el archivo después de que la función haya retornado: si lo usas, asegúrate de que el archivo sigue existiendo cuando se envía, o lee los bytes antes).

### 3.4. `POST /image/chroma`

- Nuevo **`services/chroma.py`** que haga la idea del ex3 del S1 con ffmpeg vía `subprocess`: convertir la imagen a `yuv444p` / `yuv422p` / `yuv420p` y **volver a un PNG que se pueda ver**, de forma que la imagen devuelta **haya pasado de verdad por ese submuestreo** (no que ffmpeg se lo salte negociando formatos). Explícame cómo lo garantizas.
- Que reutilice `FFmpegError` de `services/resize.py` (o explícame si es mejor moverla a un sitio común, pero sin romper los imports ni los tests que ya hay).
- Piensa qué pasa con anchos/altos impares en 4:2:2 y 4:2:0 y decide qué hacer.
- En el endpoint, `mode` como **`Enum`** con los valores `"4:4:4"`, `"4:2:2"`, `"4:2:0"`, para que `/docs` enseñe un desplegable. Devuelve PNG.
- **Tests en `tests/test_chroma.py` solo del servicio nuevo**, con el mismo estilo que `test_resize.py`: mockeando `subprocess.run` (comprobar el comando exacto para cada modo, el error si ffmpeg falla…) más un test real con ffmpeg que haga skip si no está instalado (`shutil.which`).

### 3.5. `POST /jpeg/encode`

- Subida de imagen + calidad `q` (1..100, por defecto 50).
- Usa `services.mini_jpeg`. Hay que cargar la imagen en gris **desde los bytes subidos** (`BytesIO`), no desde una ruta. Si hace falta un helper nuevo, añádelo **sin cambiar el comportamiento de lo que ya existe** (y si `load_grayscale` ya funciona con un objeto tipo archivo porque `Image.open` lo acepta, dímelo y decide si basta con eso).
- Devuelve JSON (con su modelo en `schemas.py`) con:
  - `quality`
  - `width`, `height` (después de recortar a múltiplo de 8)
  - `rle_pairs`
  - `estimated_size_bytes`: explícame muy claro cómo se estima (por ejemplo pares RLE × 2 bytes, como en el comentario del ex8 del S1) y que **no es un archivo JPEG real** (no hay Huffman, ni cabeceras, ni bytes reales). Que también salga en la descripción del campo en `/docs`.
  - `psnr_db`: ojo, si la reconstrucción es perfecta `psnr` da `inf` y **JSON no puede codificar `inf`**. Decide si devuelves `null` o un número grande, y explícame por qué.

### 3.6. Errores

Básico, sin paranoias (los ataques son el ex10):

- Imagen inválida o corrupta → **400** con un `detail` claro (para resize/chroma valida la imagen antes de llamar a ffmpeg, para que no salga un 500 por culpa del cliente).
- ffmpeg falla (o no está instalado) → **500** con un `detail` claro.
- Validación de parámetros → el **422** automático de FastAPI.

### 3.7. Dependencias y dónde corre ffmpeg

- Las subidas de archivos en FastAPI necesitan **`python-multipart`**: añádelo a `requirements.txt` con versión fijada (y comentado como el resto).
- Ahora mismo los endpoints ejecutan ffmpeg con `subprocess` en la misma máquina que la API. Para las capturas de `/docs` **voy a correr la API en local en mi Mac** con uvicorn desde el venv (tengo Python 3.13 y ffmpeg instalado con brew).
- **NO añadas ffmpeg al `Dockerfile` de la API ni hagas docker-compose**: en el ex5 la API llamará al contenedor de FFmpeg. Explícame este trade-off (o sea, que la imagen de la API ahora mismo arranca pero resize/chroma darían 500 dentro del contenedor, y por qué está bien así hasta el ex5).

## 4. Cómo quiero el código

- **Todo comentado** para que yo lo entienda. Tengo que entender cada línea porque el profe nos puede preguntar.
- Sigue **PEP8** (suma puntos), type hints y docstrings en todo lo público.
- Pon el **link de la fuente en un comentario** de lo que saques de internet, sobre todo docs de FastAPI: Request Files / `UploadFile`, Request Forms, Custom Response (`Response`, `FileResponse`, `StreamingResponse`), Enum en parámetros (Path/Query), Bigger Applications (`APIRouter`), Pydantic `Field`, y los formatos de píxel de ffmpeg.
- Nada de bonus ni puntos extra.

## 5. Verificación

Aquí puedes probar casi todo (tienes Python y ffmpeg):

- `python -m pytest -v`: los **166 tests de antes siguen pasando** + los nuevos de `test_chroma.py`. Enséñame el output.
- `flake8 app services tests` sin errores.
- **No escribas tests de los endpoints** (eso es el ex7), pero **sí quiero que pruebes cada endpoint a mano**: levanta la API con uvicorn y prueba con `curl` (o con `TestClient` en un script rápido que **no se commitea**). Enséñame los outputs de:
  - `/color/rgb-to-yuv` con `r=255, g=0, b=0` y con un valor fuera de rango (422).
  - `/image/resize` con `s1/foto.jpeg` y `factor=4` (y comprueba las dimensiones del PNG que vuelve).
  - `/image/chroma` con los tres modos (y alguna comprobación de que 4:2:0 de verdad cambia algo respecto a 4:4:4).
  - `/jpeg/encode` con `q=50` (los `rle_pairs` tienen que cuadrar con los del S1 para `foto.jpeg`: 76594, PSNR 46.83).
  - Un archivo que no es una imagen (400).
- Que `/docs` y `/openapi.json` salen bien (el desplegable del Enum, los botones de subir archivo).

Luego dame los **comandos exactos para mi Mac**, paso a paso:

1. Activar el venv: `source .venv/bin/activate`.
2. `pip install -r requirements.txt -r requirements-dev.txt` (por la dependencia nueva).
3. `uvicorn app.main:app --reload` y abrir `http://localhost:8000/docs`.
4. Para cada endpoint: "Try it out", rellenar (`r=255, g=0, b=0`; subir `s1/foto.jpeg` con `factor=4`; chroma `4:2:0`; jpeg `q=50`), "Execute", y captura donde se vea la petición y la respuesta (en los de imagen Swagger enseña la preview):
   - `screenshots/p1/ex4_color.png`
   - `screenshots/p1/ex4_resize.png`
   - `screenshots/p1/ex4_chroma.png`
   - `screenshots/p1/ex4_jpeg.png`
5. Los mismos ejemplos con `curl` (guardando las imágenes con `-o`).
- Y los errores típicos (venv sin activar, ffmpeg no instalado → `brew install ffmpeg`, puerto 8000 ocupado, qué significa un 422…) y cómo solucionarlos.

## 6. EXPLÍCAMELO TODO (esto es lo más importante)

Cuando acabes, quiero una sección súper bien explicada, como si fueras mi profe, con:

- **Cada archivo que has creado o cambiado**: para qué sirve y cómo encaja en el proyecto.
- Y también:
  - Qué son los **routers** (`APIRouter`, `prefix`, `tags`, `include_router`) y por qué **los routers no llevan lógica** (separación API / services).
  - **Validación con Pydantic**: `BaseModel`, `Field(ge=, le=)`, `response_model`, y cómo sale el 422 solo.
  - **`UploadFile` y multipart/form-data**: qué es, por qué un archivo no va en JSON, y por qué hace falta `python-multipart`.
  - Los **tipos de respuesta** (`Response`, `FileResponse`, `StreamingResponse`, JSON) y cuál has usado en cada endpoint.
  - **Enum → desplegable**: cómo hace `/docs` para sacar desplegables y botones de subir archivo (OpenAPI generado a partir de los type hints).
  - Los **códigos de estado** 200 / 400 / 422 / 500 y cuándo sale cada uno.
  - Por qué **`tempfile`** y no escribir en el repo.
  - Cómo funciona el submuestreo 4:4:4 / 4:2:2 / 4:2:0 y cómo lo hace `services/chroma.py`.
  - La estimación del tamaño en `/jpeg/encode` y lo del `inf` en JSON.
  - El trade-off de ffmpeg en local vs dentro del contenedor (y cómo cambiará en el ex5).
- **2-3 preguntas que me podría hacer el profe** sobre este ejercicio, con sus respuestas.

Todo bien estructurado, con títulos, para que lo pueda repasar después.

## 7. Git

- Haz **commits pequeños y lógicos**, nunca uno gigante con todo. Mensajes en inglés, estilo conventional commits. Por ejemplo:
  - `build: add python-multipart`
  - `feat(api): add schemas for color endpoint`
  - `feat(api): add POST /color/rgb-to-yuv`
  - `feat(services): add chroma subsampling with ffmpeg`
  - `test: add tests for services.chroma`
  - `feat(api): add POST /image/resize and /image/chroma`
  - `feat(api): add POST /jpeg/encode`
  - `docs: add ex4 prompt to PROMPTS.md`
- **No hagas push**, solo commits en local. El push lo hago yo.
- No subas imágenes ni nada pesado (ni el script de prueba de los endpoints).

## 8. PROMPTS.md

Añade al final de `PROMPTS.md` una sección nueva con la misma estructura que las del ex1, ex2 y ex3:

```markdown
## Ejercicio 4 – Cuatro endpoints

### Prompt
(este prompt entero, tal cual, sin cambiar nada)

### Qué hizo la IA
(resumen corto: routers y schemas, services/chroma.py, decisiones de cada endpoint: Query/Form, tipo de respuesta, estimación del tamaño, qué se devuelve con PSNR infinito, python-multipart, y que ffmpeg sigue fuera del Dockerfile de la API hasta el ex5)

### Qué tuve que arreglar a mano
TODO (Julio): rellenar después de probarlo en mi Mac.

### Cómo lo he verificado
(output de pytest y flake8, los curl/TestClient de cada endpoint + "capturas de /docs en screenshots/p1/ex4_color.png, ex4_resize.png, ex4_chroma.png y ex4_jpeg.png")
```

- Pega **este prompt literal** en la parte de "Prompt" (igual que en los anteriores, dentro de un bloque `~~~~markdown`).

## 9. Si algo no está claro

Si hay algo ambiguo, toma tú una decisión razonable y explícame por qué la has tomado. Pero no te inventes requisitos que no están en el enunciado ni adelantes ejercicios siguientes (nada de compose, ni ffmpeg en la imagen de la API, ni tests de endpoints, ni protecciones del ex10).

¡Gracias!
~~~~

### Qué hizo la IA

- **Routers y schemas**: `app/main.py` solo crea la app, deja `GET /health`
  y hace `include_router` de `app/routers/color.py` (`/color`),
  `app/routers/image.py` (`/image`) y `app/routers/jpeg.py` (`/jpeg`), cada
  uno con `APIRouter(prefix=..., tags=[...])`. `app/schemas.py` tiene
  `RGBIn` (`r`, `g`, `b` con `Field(ge=0, le=255)`, descripción y ejemplo),
  `YUVOut`, el `Enum` `ChromaMode` (`"4:4:4"`, `"4:2:2"`, `"4:2:0"`) y
  `JpegEncodeOut`. Los routers no tienen fórmulas ni comandos de ffmpeg:
  validan, llaman a `services/` y responden.
- **`POST /color/rgb-to-yuv`**: JSON in/out con `response_model=YUVOut`,
  llama a `ColorTranslator.rgb_to_yuv` sin redondear (rojo -> `v = 255.5`).
- **`services/chroma.py`** (nuevo): `subsample_chroma(entrada, salida,
  modo)` ejecuta `ffmpeg -y -i <in> -vf format=yuv4XXp,format=rgb24
  <out.png>`. Los dos filtros `format` obligan a ffmpeg a insertar un
  conversor a `yuv4XXp` y otro de vuelta a `rgb24`, así que la imagen pasa
  de verdad por el submuestreo (con solo `-pix_fmt` y salida PNG, ffmpeg se
  lo saltaría). Reutiliza `FFmpegError` de `services/resize.py` (no se
  movió para no romper imports ni tests). Anchos/altos impares: ffmpeg los
  acepta (plano de croma de `ceil(w/2)`), así que no se recorta ni rellena
  y la imagen sale del mismo tamaño. `tests/test_chroma.py` (21 tests):
  comando exacto por modo con `subprocess.run` mockeado, modo inválido,
  fallo de ffmpeg, ffmpeg no instalado, y tests reales (skip sin ffmpeg)
  con imágenes de rayas rojo/azul de 1 px que demuestran que 4:2:2 pierde
  el detalle horizontal de color y 4:2:0 también el vertical.
- **`POST /image/resize` y `POST /image/chroma`**: `UploadFile` + `factor`
  (2..16) / `mode` (`Enum` -> desplegable) como **`Form`**, porque ya van en
  el mismo cuerpo `multipart/form-data` que la imagen. Se valida la imagen
  con Pillow (`Image.open` + `load()`) antes de ffmpeg (400 si no lo es, o
  si es más pequeña que el factor). Se trabaja en un
  `tempfile.TemporaryDirectory()` con nombres fijos y se devuelve
  `Response(content=bytes, media_type="image/png")`: los bytes se leen
  dentro del `with`, antes de que se borre la carpeta (con `FileResponse`
  el archivo ya no existiría al enviarse).
- **`POST /jpeg/encode`**: `UploadFile` + `q` (`Form`, 1..100, por defecto
  50). `load_grayscale` ya aceptaba un `BytesIO` (porque `Image.open` lo
  acepta), así que solo se amplió su type hint. Devuelve `quality`,
  `width`/`height` (recortados a múltiplo de 8), `rle_pairs`,
  `estimated_size_bytes` = pares RLE × 2 bytes (nuevo helper
  `estimate_size_bytes` en `services/mini_jpeg.py`; NO es un JPEG real: sin
  Huffman, cabeceras ni bytes) y `psnr_db`, que es **`null`** si el PSNR es
  infinito (JSON no tiene `Infinity`, y un número grande sería mentira).
- **Errores**: imagen inválida/corrupta -> 400; ffmpeg falla o no está
  instalado -> 500; parámetros fuera de rango -> 422 automático.
- **`python-multipart==0.0.34`** añadido a `requirements.txt` (lo necesita
  FastAPI para `UploadFile`/`Form`).
- **ffmpeg sigue fuera del `Dockerfile` de la API** hasta el ex5: la imagen
  arranca, pero dentro del contenedor resize/chroma darían 500 ("ffmpeg no
  está instalado"); en el ex5 la API llamará al contenedor de FFmpeg con
  docker-compose.

### Qué tuve que arreglar a mano

Nada en el código: los 4 endpoints funcionaron a la primera en local (uvicorn + ffmpeg de Homebrew) con los mismos números que el S1 (q=50 → 76594 pares RLE, PSNR 46.83 dB). Lo único fue que al abrir `/docs` solo salía `/health`: el contenedor `practice1` del ejercicio 1 seguía encendido ocupando el puerto 8000 con la imagen vieja. Lo paré con `docker rm -f practice1` y arranqué `uvicorn app.main:app --reload` desde el venv.

### Cómo lo he verificado

Verificación en el entorno de la IA (Python 3.13, ffmpeg 6.1.1):

```text
$ python -m pytest -v
...
============================= 191 passed in 6.48s ==============================
(166 de antes + 21 de test_chroma.py + 4 nuevos en test_mini_jpeg.py)

# Sin ffmpeg en el PATH (simulado): los tests reales de chroma hacen skip
$ python -m pytest -q -rs tests/test_chroma.py
11 passed, 10 skipped

$ flake8 app services tests
(sin errores -> PEP8 OK)

$ uvicorn app.main:app
$ curl -X POST localhost:8000/color/rgb-to-yuv \
    -H 'Content-Type: application/json' -d '{"r":255,"g":0,"b":0}'
{"y":76.24499999999999,"u":84.97232,"v":255.5}
$ curl ... -d '{"r":300,"g":0,"b":0}'
{"detail":[{"type":"less_than_equal","loc":["body","r"],"msg":"Input should be less than or equal to 255",...}]}  [HTTP 422]

$ curl -F file=@s1/foto.jpeg -F factor=4 localhost:8000/image/resize -o /tmp/r.png
HTTP 200, content-type: image/png, 145838 bytes -> PNG 284x290 (foto.jpeg es 1138x1161)

$ curl -F file=@s1/foto.jpeg -F mode=<modo> localhost:8000/image/chroma -o ...
4:4:4 -> HTTP 200 image/png 1171698 bytes (1138x1161)
4:2:2 -> HTTP 200 image/png 1074216 bytes (1138x1161)
4:2:0 -> HTTP 200 image/png  976992 bytes (1138x1161)
4:4:4 vs 4:2:0: 100% de los píxeles cambian, error medio 1.5 (máx. 16)
(foto.jpeg ya viene en yuvj420p, por eso la diferencia es pequeña; con
rayas rojo/azul de 1 px el error pasa de ~0.2 en 4:4:4 a ~88 en 4:2:0)

$ curl -F file=@s1/foto.jpeg -F q=50 localhost:8000/jpeg/encode
{"quality":50,"width":1136,"height":1160,"rle_pairs":76594,"estimated_size_bytes":153188,"psnr_db":46.83051857264217}
(igual que el S1: 76594 pares, PSNR 46.83)

$ curl -F file=@no_imagen.txt ...   (resize, chroma y encode)
{"detail":"El archivo no es una imagen válida o está corrupto."}  [HTTP 400]
$ curl ... -F mode=4:1:1 /image/chroma   -> 422 (enum)
$ curl ... -F factor=1 /image/resize     -> 422 (ge=2)
# API arrancada sin ffmpeg en el PATH:
{"detail":"ffmpeg no está instalado en la máquina donde corre la API."}  [HTTP 500]
```

- `/openapi.json`: `mode` con `"enum": ["4:4:4", "4:2:2", "4:2:0"]`,
  `file` como `string` `binary` en `multipart/form-data`, y respuesta 200
  `image/png` en resize/chroma. En `/docs` (Swagger UI) se comprobó el
  desplegable del modo, el botón de subir archivo y la preview del PNG.

Capturas de /docs en `screenshots/p1/ex4_color.png`, `ex4_resize.png`,
`ex4_chroma.png` y `ex4_jpeg.png`.

## Ejercicio 5 – docker-compose

### Prompt

~~~~markdown
# P1 "Ship it! JPEG as a Service" – Ejercicio 5: docker-compose

Hola! Seguimos con la práctica. Te pongo en contexto rápido y luego te explico qué quiero, ¿vale?

## 1. Contexto del proyecto

Estoy haciendo la práctica P1 de la asignatura de codificación de vídeo de la UPF, que se llama **"Ship it! JPEG as a Service"**. La idea es coger lo que hicimos en el seminario S1 ("Build your own JPEG") y convertirlo poco a poco en una API de verdad, con FastAPI y Docker.

Los **ejercicios 1, 2, 3 y 4 ya están hechos** y commiteados en esta rama (`Julio-Caballero`). Ahora mismo el repo tiene:

- `app/`: la API de FastAPI. `main.py` (crea la app, `GET /health` e `include_router`), `schemas.py` y `routers/` (`color.py`, `image.py`, `jpeg.py`). Ojo con **`app/routers/image.py`**: el helper `_procesar_con_ffmpeg` crea una carpeta con `tempfile.TemporaryDirectory()`, escribe ahí la entrada, llama al servicio y lee el PNG de salida; si salta `FFmpegError` → 500, y si salta `FileNotFoundError` → 500 "ffmpeg no está instalado en la máquina donde corre la API".
- `services/`: el S1 migrado. Los que importan para este ejercicio:
  - `resize.py`: `resize(input_path, output_path, factor)`, monta el comando y llama a **`subprocess.run` directamente**. Aquí vive la excepción **`FFmpegError`**.
  - `chroma.py`: `subsample_chroma(input_path, output_path, mode)`, igual, con `subprocess.run` directo, y hace `from services.resize import FFmpegError`.
- `tests/`: 191 tests pasando. `test_resize.py` y `test_chroma.py` **mockean `services.resize.subprocess.run` / `services.chroma.subprocess.run`** (comprueban el comando exacto, el error si ffmpeg falla, el `FileNotFoundError`…) y tienen tests reales con `skipif` si no hay ffmpeg.
- `Dockerfile` en la raíz (la API): `python:3.13-slim`, copia `requirements.txt`, `app/` y `services/`, **corre como root**, `uvicorn app.main:app --host 0.0.0.0 --port 8000`. No tiene ffmpeg (a propósito, lo dejamos para este ejercicio).
- `ffmpeg/Dockerfile` (ex2): `debian:bookworm-slim` + `apt-get install ffmpeg`, usuario **1000:1000**, `WORKDIR /data` (dueño 1000), `ENTRYPOINT ["ffmpeg"]`, `CMD ["-version"]`. El build context es `ffmpeg/`.
- `.dockerignore` (excluye `.git`, cachés, `s1/`, `screenshots/`, imágenes, `Dockerfile`, `*.md`…), `.gitignore`, `requirements.txt`, `requirements-dev.txt`, `pytest.ini`.
- `PROMPTS.md` con las secciones del ex1–ex4 (**míratelas**, la del ex5 tiene que seguir la misma estructura), `screenshots/p1/`, `s1/`.

**Léete antes de empezar** los dos Dockerfiles, `services/resize.py`, `services/chroma.py`, `app/routers/image.py` y los tests de resize y chroma, y usa los nombres reales.

Lo que viene después (que **NO** tienes que hacer ahora): el endpoint `/battle`, en el **ex7 los tests de los endpoints** y el coverage, README con mermaid, CI, y en el ex10 los ataques a la API. Entonces lo que hagas ahora tiene que dejar eso fácil, pero sin adelantar trabajo.

## 2. Enunciado del ejercicio 5

> docker-compose. Use docker-compose to launch both containers and make them interact: the API calls the FFmpeg container. How they talk is your decision. Recommended: a shared volume. Also valid: a tiny HTTP server in the FFmpeg container, a queue… Justify your choice in one paragraph, written by you, without AI. Deliver: docker compose up working + the paragraph

## 3. Qué quiero que hagas

Lo que vamos a hacer es **solo la parte obligatoria**, ¿vale? Nada de bonus ni extras.

La decisión de cómo se hablan ya la he tomado yo: **volumen compartido + una cola de trabajos basada en archivos**. O sea, la API deja un "trabajo" (los argumentos de ffmpeg) como archivo en el volumen, un script pequeño dentro del contenedor de FFmpeg lo recoge, ejecuta ffmpeg sobre archivos que también están en el volumen y deja un archivo de resultado. Si ves algo claramente mal en este diseño, dímelo y explícame por qué antes de cambiarlo, pero no lo cambies por otro (HTTP, socket de Docker…) por tu cuenta.

### 3.1. `docker-compose.yml` (en la raíz)

- Formato actual de la **Compose Specification**: **sin** la clave `version:` (está obsoleta).
- Dos servicios:
  - **`api`**: `build: .`, publicado en `8000:8000`.
  - **`ffmpeg`**: `build: ./ffmpeg`.
- Un **volumen con nombre** `shared-data` montado en **`/data` en los dos** servicios. Que sea la **misma ruta** en los dos es clave: así una ruta que escribe la API (`/data/work/<id>/entrada`) vale tal cual dentro del contenedor de FFmpeg.
- `environment` de la API con la configuración, por ejemplo `FFMPEG_MODE=volume`, `FFMPEG_SHARED_DIR=/data` y `FFMPEG_TIMEOUT` (segundos).
- `depends_on` para el orden de arranque (y explícame sus límites: que arranque antes no significa que esté listo).
- Los nombres de las imágenes que genera compose: decide si los dejas por defecto o los fijas (con `name:` del proyecto o `image:`), y explícame qué pasa con la imagen `practice1-ffmpeg` del ex2.
- Nada de exponer el contenedor de FFmpeg al exterior: no necesita puertos.

### 3.2. El worker: `ffmpeg/worker.sh`

- La imagen de FFmpeg **sigue teniendo `ENTRYPOINT ["ffmpeg"]`** para usarla sola: el entregable del ex2 (`docker run --rm practice1-ffmpeg -version`) tiene que seguir funcionando igual.
- En el compose, el servicio `ffmpeg` **sobrescribe el `entrypoint`** para lanzar el worker. Comprueba qué pasa con el `CMD ["-version"]` de la imagen cuando se sobrescribe el `entrypoint` en compose y explícamelo.
- El script es **POSIX `sh`** (nada de bash), se copia a la imagen (por ejemplo a `/usr/local/bin/worker.sh`) con permisos de ejecución (y que el bit de ejecución también quede en git). Es la "excepción" a usar solo Python: la imagen de FFmpeg no tiene Python y meterlo solo para esto la engordaría. Explícamelo.
- Qué tiene que hacer, en bucle:
  1. Mirar cada ~0.5 s la carpeta de trabajos (por defecto `/data/jobs`, pero **configurable con una variable de entorno** para poder probarlo en local contra una carpeta temporal) buscando archivos `<id>.job`.
  2. **Reclamar el trabajo de forma atómica** con `mv` a `<id>.running` (así nunca se procesa dos veces ni se lee a medio escribir).
  3. El archivo de trabajo tiene **los argumentos de ffmpeg, uno por línea**. Se leen con `while IFS= read -r` y se van metiendo como parámetros posicionales (`set -- "$@" "$linea"`). **NUNCA `eval` ni `sh -c` con el contenido del trabajo** (sería inyección de comandos).
  4. Ejecutar `ffmpeg -nostdin ... "$@"`.
  5. Si sale bien, escribir `<id>.done` (con el código 0); si falla, `<id>.err` con el código de salida y el final del stderr. Que el archivo de resultado también se escriba de forma atómica (temporal + `mv`).
  6. Escribir una línea de log por trabajo en stdout (id, empieza/termina, código), para que se vea con `docker compose logs ffmpeg`.
  7. Manejar **SIGTERM** con `trap` para que `docker compose down` pare rápido (y no esperar los 10 s y que lo mate con SIGKILL). Explícame por qué un `sh` como PID 1 no se para solo con SIGTERM y decide si además hace falta `init: true` en compose.
- Que cree las carpetas que necesite si no existen (`mkdir -p`).

### 3.3. La API: `services/ffmpeg_runner.py` (nuevo)

- Una función `run_ffmpeg(args: list[str]) -> None` que ejecuta ffmpeg con esos argumentos (decide si la lista lleva o no el `"ffmpeg"` delante y sé coherente) y lanza **`FFmpegError`** si falla.
- **`FFmpegError` pasa a vivir aquí**, pero **`from services.resize import FFmpegError` tiene que seguir funcionando** (re-export), para no romper ni el router ni los tests.
- Dos modos, según `FFMPEG_MODE`:
  - **`local`** (por defecto): `subprocess.run` como ahora. Así `uvicorn` en local en mi Mac sigue funcionando igual que en el ex4, y el `FileNotFoundError` si no hay ffmpeg se sigue propagando (el router lo convierte en 500).
  - **`volume`**: escribe el archivo de trabajo **de forma atómica** (primero a un temporal en la misma carpeta y luego `os.replace` a `<id>.job`), espera a que aparezca `<id>.done` o `<id>.err` con un **timeout** (`FFMPEG_TIMEOUT`), lanza `FFmpegError` si hay error o timeout (con un mensaje claro que diga si es "el worker no responde"), y **limpia** sus archivos de la cola (también el `.job` si nadie lo llegó a reclamar).
  - Un argumento con un salto de línea (`\n`) rompería el formato de "uno por línea": recházalo con un error claro antes de escribir nada.
- Lee la configuración de las variables de entorno de forma que los tests puedan cambiarla fácilmente (por ejemplo leyéndolas al llamar, no al importar, o con un helper). Decide y explícamelo.
- `services/resize.py` y `services/chroma.py` pasan a llamar a `run_ffmpeg` en vez de a `subprocess.run`. **El filtro y los argumentos NO cambian** (mismo `scale=iw/N:ih/N`, mismos `format=...,format=rgb24`), y que los mensajes de error sigan siendo igual de útiles.

### 3.4. Carpetas de trabajo en el volumen (router)

- En modo `volume`, la entrada y la salida de ffmpeg **tienen que estar dentro de `FFMPEG_SHARED_DIR`** (si no, el contenedor de FFmpeg no las ve). Adapta `_procesar_con_ffmpeg` de `app/routers/image.py` para que en ese modo cree su carpeta por petición ahí (por ejemplo `/data/work/<algo único>/` con `tempfile.mkdtemp(dir=...)`) y la borre siempre al acabar, aunque haya excepción. En modo `local` que siga como ahora (`TemporaryDirectory()` del sistema).
- Que la lógica de "dónde va la carpeta temporal" no quede metida a mano en el router si cabe mejor en `services/` (por ejemplo un helper en `ffmpeg_runner.py`). Decide y explícamelo.
- El comportamiento de los endpoints (códigos 200/400/422/500, PNG de respuesta) **no cambia**.

### 3.5. Permisos (UID 1000)

- FFmpeg corre como **UID 1000**. Para que los dos puedan leer y escribir en `/data`, haz que **la API también corra como 1000:1000**. Elige entre `user: "1000:1000"` en el compose o `USER` en el `Dockerfile` de la API, y explícame la elección (ojo, que la imagen de la API se sigue pudiendo usar sola como en el ex1).
- Ojo con una cosa: un **volumen con nombre nuevo copia el contenido y los permisos de la carpeta de la primera imagen que lo monta**. Si la API llegara primero y en su imagen `/data` no existe o es de root, el volumen quedaría de root y el worker no podría escribir. Hazlo robusto (por ejemplo, creando también `/data` con dueño 1000 en la imagen de la API) y explícamelo bien, porque es justo el tipo de error que me puede salir en el Mac.

### 3.6. Dockerfiles y `.dockerignore`

- `ffmpeg/Dockerfile`: añade el `COPY` del `worker.sh` (con permisos de ejecución), sin cambiar `ENTRYPOINT`, `CMD`, `USER` ni `WORKDIR`.
- `Dockerfile` de la API: solo lo necesario (lo de `/data` y el usuario, si lo pones ahí). **No le metas ffmpeg**: el ffmpeg lo pone el otro contenedor.
- `.dockerignore`: revisa que `docker-compose.yml` y lo nuevo no entren donde no toca, y que el build context de `ffmpeg/` incluya `worker.sh`. Tócalo solo si hace falta y explícame por qué.

### 3.7. El párrafo de justificación (IMPORTANTE)

El enunciado dice que el párrafo que justifica la elección lo tengo que escribir **yo, sin IA**. Entonces:

- Crea `EX5_JUSTIFICATION.md` solo con un título y un placeholder claro tipo: `TODO (Julio): párrafo escrito por mí, sin IA.`
- **NO escribas el párrafo**, ni un borrador, ni puntos clave, ni pistas, ni frases sugeridas, **en ningún sitio**: ni en ese archivo, ni en tu respuesta, ni en `PROMPTS.md`, ni en comentarios.
- En el EXPLÍCAMELO TODO sí me puedes explicar los hechos técnicos del diseño (como en los otros ejercicios), pero nada redactado como una justificación para copiar.

### 3.8. Tests

- Los **191 tests de antes tienen que seguir pasando**. Si los mocks de `test_resize.py` / `test_chroma.py` ya no sirven porque `subprocess.run` se llama desde otro sitio, actualízalos para que parcheen donde toca (por ejemplo `services.ffmpeg_runner.subprocess.run`), sin quitar lo que comprueban (el comando exacto, el error, el `FileNotFoundError`…).
- Nuevo `tests/test_ffmpeg_runner.py`:
  - Modo `local` con `subprocess` mockeado (comando, error → `FFmpegError`, `FileNotFoundError`).
  - Modo `volume` en un `tmp_path`: simula el worker con un hilo que lee el `.job`, comprueba que hay un argumento por línea y escribe `.done` o `.err`; el caso de **timeout** (nadie responde, con un timeout corto); que se limpian los archivos; y el rechazo de argumentos con `\n`.
  - Que `from services.resize import FFmpegError` sigue funcionando y es la misma clase.
- **No escribas tests de los endpoints** (eso es el ex7).

## 4. Cómo quiero el código

- **Todo comentado** para que yo lo entienda: el compose, el `worker.sh` línea a línea, los Dockerfiles y el Python. Tengo que entender cada línea porque el profe nos puede preguntar.
- Sigue **PEP8** (suma puntos), type hints y docstrings en todo lo público.
- Pon el **link de la fuente en un comentario** de lo que saques de internet, sobre todo: la referencia del Compose file (services, volumes, `depends_on`, `entrypoint`, `user`, `environment`), la doc de volúmenes de Docker (lo de que un volumen nuevo copia el contenido/permisos de la imagen), `os.replace` (atomicidad), el `read` de POSIX sh, `trap`, y `tempfile.mkdtemp`.
- Nada de bonus ni puntos extra.

## 5. Verificación

Tú no puedes hacer `docker build` (no tienes acceso al registro de imágenes), pero sí casi todo lo demás:

- `python -m pytest -v`: los **191 de antes siguen pasando** + los nuevos. Enséñame el output.
- `flake8 app services tests` sin errores.
- `sh -n ffmpeg/worker.sh` y `shellcheck` si lo tienes (si no, dímelo).
- **Simula el flujo del volumen de punta a punta en local**: una carpeta temporal que haga de `/data`, `worker.sh` corriendo contra ella con el ffmpeg local, y la API con uvicorn en modo `volume` (`FFMPEG_MODE=volume`, `FFMPEG_SHARED_DIR=<esa carpeta>`). Luego `curl` a `/image/resize` (con `s1/foto.jpeg`, `factor=4`) y a `/image/chroma` (`4:2:0`) → 200 y PNG correcto. Enséñame el log del worker, que la carpeta de cola y las de trabajo quedan limpias, y qué pasa si paras el worker (timeout → 500 con un mensaje claro).
- Que el worker se para rápido con SIGTERM (`kill -TERM`).
- `docker compose config` para validar el YAML (funciona sin internet).
- Revisa los Dockerfiles y el compose **con muchísimo cuidado** (rutas, permisos, el bit de ejecución, el `entrypoint`), porque no los vas a poder construir tú.

Luego dame los **comandos exactos para mi Mac**, paso a paso:

1. Docker Desktop abierto. Parar lo viejo que ocupe el puerto 8000: el contenedor del ex1 (`docker rm -f practice1`) y el `uvicorn` local del ex4.
2. `docker compose up --build` (la primera vez construye las dos imágenes).
3. En otra terminal: `docker compose ps` (los dos servicios arriba) y `curl` a `/health`.
4. Abrir `http://localhost:8000/docs` y ejecutar `/image/resize` (`s1/foto.jpeg`, `factor=4`) y `/image/chroma` (`4:2:0`): ahora la API corre en el contenedor y ffmpeg lo hace el contenedor de FFmpeg.
5. `docker compose logs ffmpeg` para ver los trabajos procesados.
6. Comprobar que el ex2 sigue funcionando: `docker run --rm practice1-ffmpeg -version` (o el nombre de imagen que toque, explícamelo).
7. Capturas:
   - `screenshots/p1/ex5_compose_up.png` (terminal con los dos servicios arriba / logs)
   - `screenshots/p1/ex5_docs_resize.png` (la respuesta en `/docs`)
   - `screenshots/p1/ex5_ffmpeg_logs.png` (el worker procesando los trabajos)
8. `docker compose down` (y `docker compose down -v` si quiero borrar el volumen).
- Y los errores típicos y cómo solucionarlos: puerto 8000 ocupado (contenedor viejo o uvicorn), permission denied en `/data` (volumen creado antes como root → `docker compose down -v`), timeout (el worker no está corriendo), que el primer build tarde, que `worker.sh` no tenga permisos de ejecución…

## 6. EXPLÍCAMELO TODO (esto es lo más importante)

Cuando acabes, quiero una sección súper bien explicada, como si fueras mi profe, con:

- **Cada archivo que has creado o cambiado**: para qué sirve y cómo encaja en el proyecto.
- Y también:
  - Qué es **docker compose**: servicios, la red que crea por defecto (y que aquí no la usamos para hablar), volúmenes, `build`, `ports`, `environment`, `depends_on` y sus límites.
  - **Volumen con nombre vs bind mount** (`-v "$PWD":/data` del ex2), y por qué aquí uno con nombre.
  - **Cómo funciona la cola paso a paso**: desde que llega la petición a la API hasta que vuelve el PNG (qué archivo escribe quién y cuándo).
  - Por qué la **escritura atómica** (`os.replace`) y el **reclamo atómico** (`mv`), y qué pasaría sin ellos.
  - Por qué **un argumento por línea y nada de `eval`** (inyección de comandos), con un ejemplo de lo que podría pasar.
  - **Modo `local` vs modo `volume`**: por qué los dos y cuándo se usa cada uno.
  - Los **permisos con UID 1000** y lo de que el volumen copia los permisos de la primera imagen.
  - Lo de **SIGTERM, PID 1 y `trap`**.
  - **Cómo ver los logs** de cada servicio.
  - **Alternativas que había**, con sus pros y contras como hechos neutros: mini servidor HTTP en el contenedor de FFmpeg, montar el **socket de Docker** en la API (y por qué el socket es un riesgo de seguridad), una cola de verdad (Redis, RabbitMQ…).
- **2-3 preguntas que me podría hacer el profe** sobre este ejercicio, con sus respuestas.

Todo bien estructurado, con títulos, para que lo pueda repasar después. Y recuerda: **nada del párrafo de justificación** (ver 3.7).

## 7. Git

- Haz **commits pequeños y lógicos**, nunca uno gigante con todo. Mensajes en inglés, estilo conventional commits. Por ejemplo:
  - `feat(services): add ffmpeg runner with local and volume modes`
  - `refactor(services): use ffmpeg runner in resize and chroma`
  - `test: add tests for services.ffmpeg_runner`
  - `feat(ffmpeg): add job worker script for shared-volume queue`
  - `feat(api): create work dirs in shared volume`
  - `build: add docker-compose with shared volume`
  - `docs: add placeholder for ex5 justification`
  - `docs: add ex5 prompt to PROMPTS.md`
- **No hagas push**, solo commits en local. El push lo hago yo.
- No subas imágenes ni nada pesado (ni los scripts o carpetas de la simulación local).

## 8. PROMPTS.md

Añade al final de `PROMPTS.md` una sección nueva con la misma estructura que las del ex1–ex4:

```markdown
## Ejercicio 5 – docker-compose

### Prompt
(este prompt entero, tal cual, sin cambiar nada)

### Qué hizo la IA
(resumen corto: docker-compose.yml con el volumen compartido, worker.sh y la cola de archivos, services/ffmpeg_runner.py con los modos local/volume, cambios en resize/chroma y en el router, permisos UID 1000, tests nuevos; y que el párrafo de justificación lo escribo yo, la IA solo dejó el placeholder)

### Qué tuve que arreglar a mano
TODO (Julio): rellenar después de probarlo en mi Mac.

### Cómo lo he verificado
(output de pytest, flake8, sh -n/shellcheck, la simulación local de punta a punta y docker compose config + "capturas en screenshots/p1/ex5_compose_up.png, ex5_docs_resize.png y ex5_ffmpeg_logs.png")
```

- Pega **este prompt literal** en la parte de "Prompt" (igual que en los anteriores, dentro de un bloque `~~~~markdown`).

## 9. Si algo no está claro

Si hay algo ambiguo, toma tú una decisión razonable y explícame por qué la has tomado. Pero no te inventes requisitos que no están en el enunciado ni adelantes ejercicios siguientes (nada de `/battle`, ni tests de endpoints, ni coverage, ni README, ni CI, ni protecciones del ex10).

¡Gracias!
~~~~

### Qué hizo la IA

- **`docker-compose.yml`** (nuevo, sin `version:`): `name: practice1`
  (imágenes `practice1-api` y `practice1-ffmpeg`, la misma que la del ex2),
  servicio `api` (`build: .`, `8000:8000`, `FFMPEG_MODE=volume`,
  `FFMPEG_SHARED_DIR=/data`, `FFMPEG_TIMEOUT=30`, `depends_on: ffmpeg`) y
  servicio `ffmpeg` (`build: ./ffmpeg`, `entrypoint` sobrescrito a
  `/usr/local/bin/worker.sh`, sin puertos). Volumen con nombre
  `shared-data` montado en `/data` en los dos. Sin `init: true` (el worker
  maneja SIGTERM con `trap`).
- **`ffmpeg/worker.sh`** (nuevo, POSIX `sh`, bit de ejecución en git): cada
  0.5 s busca `<id>.job` en `$FFMPEG_JOBS_DIR` (por defecto `/data/jobs`),
  lo reclama con `mv` a `<id>.running`, lee un argumento por línea con
  `while IFS= read -r` + `set -- "$@" "$linea"` (sin `eval` ni `sh -c`),
  ejecuta `ffmpeg -nostdin "$@"` y deja `<id>.done` o `<id>.err` (código +
  últimas 5 líneas del stderr) con temporal + `mv`. Una línea de log por
  trabajo; `trap` de TERM/INT con `sleep & wait` para parar al momento; si
  la API ya se ha rendido (borró el `.running`), descarta el resultado.
  `ffmpeg/Dockerfile`: solo un `COPY --chmod=0755 worker.sh
  /usr/local/bin/worker.sh`; `ENTRYPOINT`, `CMD`, `USER` y `WORKDIR` igual.
- **`services/ffmpeg_runner.py`** (nuevo): `run_ffmpeg(args, *, context="")`
  (los `args` van SIN `"ffmpeg"` delante) con modo `local` (por defecto,
  `subprocess.run` como antes, el `FileNotFoundError` se propaga) y modo
  `volume` (escribe `<id>.job.tmp` + `os.replace` a `<id>.job`, espera
  `.done`/`.err` con `FFMPEG_TIMEOUT`, limpia siempre la cola). Rechaza
  argumentos con `\n` (o nulos) antes de hacer nada, en los dos modos.
  `FFmpegError` vive aquí (re-exportada en `services/resize.py` con
  `__all__`) y hay una subclase `FFmpegTimeoutError` para "el worker no
  responde". La configuración se lee de las variables al llamar (helpers
  `get_mode`, `get_shared_dir`, `get_timeout`). Helper
  `ffmpeg_work_dir()`: carpeta por petición en el temporal del sistema
  (local) o en `$FFMPEG_SHARED_DIR/work/` con `tempfile.mkdtemp` (volume),
  borrada siempre.
- **`services/resize.py` y `services/chroma.py`** llaman a `run_ffmpeg`; los
  argumentos, el filtro y los mensajes de error son los mismos que en el ex4.
- **`app/routers/image.py`**: `_procesar_con_ffmpeg` usa `ffmpeg_work_dir()`
  y da un 500 con "El worker de ffmpeg no responde (timeout)..." si salta
  `FFmpegTimeoutError`. Los códigos y el PNG no cambian.
- **Permisos**: el `Dockerfile` de la API crea el usuario 1000:1000 y `/data`
  (dueño 1000) y pone `USER 1000:1000`, así los dos contenedores tienen el
  mismo UID y un volumen nuevo queda de 1000 lo monte quien lo monte primero.
- **Tests**: los mocks de `test_resize.py`/`test_chroma.py` parchean ahora
  `services.ffmpeg_runner.subprocess.run` (mismas comprobaciones);
  `conftest.py` tiene una fixture `autouse` que borra las `FFMPEG_*` para
  que todos los tests empiecen en modo local; nuevo
  `tests/test_ffmpeg_runner.py` (28 tests: modo local mockeado, modo volume
  con un hilo que hace de worker, timeouts, limpieza, rechazo de `\n`,
  re-export de `FFmpegError`, `ffmpeg_work_dir`).
- **Párrafo de justificación**: lo escribo yo, sin IA. La IA solo creó
  `EX5_JUSTIFICATION.md` con el título y el placeholder.

### Qué tuve que arreglar a mano

Nada en el código: `docker compose up --build` funcionó a la primera en mi Mac (Apple Silicon). Se construyeron las dos imágenes, el worker arrancó vigilando `/data/jobs`, y `POST /image/resize` desde `/docs` devolvió 200 con el PNG; en `docker compose logs ffmpeg` se ve el trabajo (`empieza (6 argumentos)` → `termina código=0`). Antes tuve que liberar el puerto 8000 (parar el uvicorn local del ex4 y el contenedor viejo del ex1).

### Cómo lo he verificado

Verificación en el entorno de la IA (Python 3.13, ffmpeg 6.1.1, Docker 29
sin acceso al registro de imágenes):

```text
$ python -m pytest -v
...
============================= 219 passed in 6.18s ==============================
(los 191 de antes + 28 de tests/test_ffmpeg_runner.py)

$ flake8 app services tests
(sin errores -> PEP8 OK)

$ sh -n ffmpeg/worker.sh && shellcheck -s sh ffmpeg/worker.sh
(sin errores; ShellCheck 0.11.0)

$ docker compose config
(YAML válido: proyecto practice1, volumen practice1_shared-data,
 depends_on ffmpeg -> condition: service_started, entrypoint del worker)
$ docker compose config --images
practice1-api
practice1-ffmpeg

# Simulación del flujo del volumen en local (sin Docker):
# /tmp/sim_data hace de /data, worker.sh con el ffmpeg local y
# uvicorn con FFMPEG_MODE=volume FFMPEG_SHARED_DIR=/tmp/sim_data
$ curl -F file=@s1/foto.jpeg -F factor=4 .../image/resize
HTTP 200 image/png 145838 bytes -> PNG 284x290
$ curl -F file=@s1/foto.jpeg -F mode=4:2:0 .../image/chroma
HTTP 200 image/png 976992 bytes -> PNG 1138x1161
(mismos bytes que en el ex4 con ffmpeg en local)
log del worker:
  [worker] arrancado, vigilando /tmp/sim_data/jobs
  [worker] b311be96... empieza (6 argumentos)
  [worker] b311be96... termina código=0
  [worker] 9508a4e4... empieza (6 argumentos)
  [worker] 9508a4e4... termina código=0
carpeta compartida al acabar: solo jobs/ y work/ vacías
6 peticiones en paralelo -> 6 x 200, cola vacía
kill -TERM al worker -> parado en 5 ms ("señal recibida, saliendo")
petición con el worker parado (FFMPEG_TIMEOUT=5):
  {"detail":"El worker de ffmpeg no responde (timeout). ¿Está arrancado
  el contenedor de ffmpeg?"}  [HTTP 500] en 5.04 s, cola vacía
sh sin trap como PID 1 de un PID namespace -> ignora SIGTERM;
worker.sh como PID 1 -> se para en 3 ms

# docker compose de verdad, pero con imágenes base SUSTITUTAS (sin acceso
# al registro: una imagen local hecha con el sistema de la IA, etiquetada
# como debian:bookworm-slim y python:3.13-slim). Prueba los Dockerfiles,
# el compose, el volumen y los permisos, no las imágenes oficiales.
$ docker compose up -d && docker compose ps     -> api y ffmpeg "Up"
$ docker run --rm practice1-ffmpeg -version     -> ffmpeg version ...
  (Entrypoint ["ffmpeg"], Cmd ["-version"], User 1000:1000)
resize factor=4 -> 200 (145838 bytes); chroma 4:2:0 -> 200 (976992 bytes)
volumen: /data de 1000:1000 (también si la API lo monta primero)
docker compose stop ffmpeg -> 0.19 s; resize -> 500 "no responde" a los 30 s
docker compose down -> 0.73 s
```

Capturas en `screenshots/p1/ex5_compose_up.png`, `ex5_docs_resize.png` y
`ex5_ffmpeg_logs.png`.

## Ejercicio 6 – POST /battle

Herramienta: Claude (Opus 5.5) en la app de Claude, con acceso a la carpeta
del repo. Trabajo en mi rama `Carrascal` (sale de `main` con el ex1–ex5 de
Julio). Esta vez fuimos **paso a paso**: antes de tocar nada la IA me dijo
qué iba a cambiar, yo confirmaba, y cada paso acababa en un commit que
revisaba e hice yo en VS Code.

### Prompt

~~~~markdown
# P1 "Ship it! JPEG as a Service" – Ejercicio 6: POST /battle

Hola! Te pongo en contexto y luego te explico qué quiero, ¿vale?

## 1. Contexto del proyecto

Estoy haciendo la práctica P1 de la asignatura de codificación de vídeo de la UPF ("Ship it! JPEG as a Service"): convertir el seminario S1 ("Build your own JPEG") en una API con FastAPI y Docker. La hago en pareja; mi compañero ha hecho los ejercicios 1–5 y yo sigo desde el 6 en mi rama `Carrascal` (sale de `main`).

Lo que hay ahora en el repo:

- `app/`: `main.py` (app, `GET /health`, `include_router`), `schemas.py` (modelos Pydantic, p. ej. `JpegEncodeOut`) y `routers/` (`color.py`, `image.py`, `jpeg.py`). Mira sobre todo **`app/routers/jpeg.py`**: lee la subida, valida con `load_grayscale(BytesIO(datos))`, devuelve 400 si no es imagen o mide menos de 8x8, y convierte el PSNR infinito a `null` (JSON no tiene Infinity).
- `services/`: el S1 migrado. Para este ejercicio importan `metrics.py` (`psnr`, `mse`), `mini_jpeg.py` (`load_grayscale`, `compress`, `estimate_size_bytes`) y `dwt.py` (clase `DWT`, ex9 del S1).
- `services/ffmpeg_runner.py` + `docker-compose.yml` (ex5): la API habla con el contenedor de FFmpeg por un volumen compartido y una cola de archivos (`/data/jobs`).
- `tests/` con pytest, `requirements.txt` (fastapi, uvicorn, numpy, scipy, pillow, PyWavelets, python-multipart), `requirements-dev.txt`, `Dockerfile` (API, UID 1000) y `ffmpeg/Dockerfile`.
- `PROMPTS.md` con las secciones del ex1–ex5 (**míralas**: la del ex6 sigue la misma estructura) y `AI_REVIEW.md` (revisión con IA del S1).

**Léete antes de empezar** `app/routers/jpeg.py`, `app/schemas.py`, `services/metrics.py`, `services/mini_jpeg.py`, `services/dwt.py` y el ex9 de `s1/first_seminar.py`, y usa los nombres reales.

Lo que viene después (que **NO** tienes que hacer ahora): en el **ex7 los tests de los endpoints** con TestClient y coverage ≥ 70 %, en el ex8 el README con Mermaid, en el ex9 la revisión de la infraestructura y en el ex10 los ataques a la API. Lo que hagas tiene que dejar eso fácil, sin adelantar trabajo.

## 2. Enunciado del ejercicio 6

> POST /battle. Your JPEG vs JPEG2000 battle from S1 (exercise 9), now as a service. Input: an image + a target file size. Output: JSON with PSNR and SSIM of each codec. You can use AI. Save every prompt in PROMPTS.md, plus what you had to fix by hand. Deliver: endpoint working + PROMPTS.md

## 3. Qué quiero que hagas

Solo la parte obligatoria, nada de bonus.

### 3.1. Decisiones que ya he tomado (si ves algo claramente mal, dímelo antes de cambiarlo)

- **Los dos contendientes son codecs reales con Pillow**, dentro de la API: **JPEG** (baseline) y **JPEG 2000** (OpenJPEG, que viene en las wheels de Pillow). Comprueba con `PIL.features.check("jpg_2000")` que está disponible.
- **El mini-JPEG del S1 NO entra en la batalla**: su tamaño es una estimación (pares RLE × 2 bytes), no un archivo de verdad, y comparar un tamaño inventado con uno real haría trampa. Explícamelo en el EXPLÍCAMELO TODO.
- **No usamos el contenedor de FFmpeg**: buscar el tamaño objetivo exige comprimir varias veces y cada viaje por la cola del volumen cuesta ~0.5 s. Pillow ya está en la API. Explícamelo también.
- **Se trabaja en escala de grises** (como el S1), con `load_grayscale`, y PSNR/SSIM se calculan sobre la imagen en gris original contra la decodificada.
- **Nada de dependencias nuevas** (ni scikit-image ni OpenCV): engordan la imagen y en el ex9 medimos su tamaño.

### 3.2. Servicio: `services/battle.py` (nuevo)

- Una función principal tipo `battle(img: np.ndarray, target_bytes: int) -> BattleResult` (dataclass, como `MiniJpegResult`) que, para cada codec, encuentre la compresión que **más se acerca al objetivo sin pasarse** y devuelva por codec: el parámetro usado, el tamaño real en bytes, si cumple el objetivo, PSNR y SSIM.
- **JPEG**: búsqueda binaria de `quality` (1..95, explícame por qué no 100) buscando la **mayor calidad cuyo archivo quepa** en `target_bytes`. Si ni con `quality=1` cabe, devuelve `quality=1` y `within_target=False`.
- **JPEG 2000**: `quality_mode="rates"` con `quality_layers=[ratio]`, donde `ratio = bytes en crudo / target_bytes`. Como el resultado se pasa un poco, ajusta (por ejemplo subiendo el ratio en pocas iteraciones) hasta que quepa. Si el objetivo es mayor que la imagen en crudo, decide qué hacer (p. ej. compresión sin pérdidas) y explícamelo.
- Codificar y decodificar **en memoria** (`BytesIO`), nada de archivos temporales.
- Dime quién gana en cada métrica (`winner_psnr`, `winner_ssim`) y qué hacer si empatan.

### 3.3. SSIM: en `services/metrics.py`

- Añade `ssim(a, b) -> float` siguiendo el paper original (Wang et al. 2004): ventana gaussiana 11x11 con σ=1.5, K1=0.01, K2=0.03, L=255, media del mapa SSIM. Hazlo con numpy + `scipy.ndimage` (scipy ya está en requirements). Pon el link al paper.
- Que no rompa `psnr`/`mse` ni sus tests.

### 3.4. Endpoint: `app/routers/battle.py` (nuevo)

- `POST /battle`, `multipart/form-data`: `file` (la imagen) y `target_bytes` (`Form`, entero, con `ge`/`le` razonables que tú decidas y me expliques). Fuera de rango → 422.
- Respuesta con `response_model` (nuevo modelo en `app/schemas.py`, con `description` en cada campo para que salga bien en `/docs`). PSNR infinito → `null`, como en `/jpeg/encode`.
- Validación igual que en `jpeg.py`: vacío, no es imagen o corrupta → 400. Si te parece que hace falta un tamaño mínimo de imagen, decide y explícamelo.
- Registra el router en `app/main.py` con su tag. El router no lleva lógica de codecs: todo en `services/`.
- Básico, sin paranoias (los límites de tamaño y los ataques son el ex10).

### 3.5. Tests (solo de servicios)

- `tests/test_metrics.py`: SSIM de una imagen consigo misma = 1; simétrico; baja al meter ruido; valor en [-1, 1]; y, si tienes scikit-image en tu entorno, compáralo con `skimage.metrics.structural_similarity(..., gaussian_weights=True, sigma=1.5, use_sample_covariance=False, data_range=255)` en un test con `pytest.importorskip` (sin añadirlo a requirements).
- `tests/test_battle.py`: los tamaños reales nunca superan el objetivo cuando `within_target=True`; con un objetivo mayor la calidad no baja; el caso imposible (objetivo diminuto) → `within_target=False`; el formato del resultado.
- Todos los tests de antes tienen que seguir pasando.
- **No escribas tests de los endpoints** (eso es el ex7).

## 4. Cómo quiero el código

- **Todo comentado** en español para que lo entienda: el profe puede preguntar cualquier línea.
- **PEP8**, type hints y docstrings en todo lo público.
- **Link a la fuente** en un comentario de lo que saques de internet: Pillow (formatos JPEG y JPEG 2000, `quality_mode`, `quality_layers`), el paper de SSIM, `scipy.ndimage.gaussian_filter` y la doc de FastAPI que uses.

## 5. Verificación

- `python -m pytest -v`: los de antes + los nuevos. Enséñame el output.
- `flake8 app services tests` sin errores.
- Levanta la API con uvicorn y haz `curl` a `/battle` con `s1/foto.jpeg` y tres objetivos (por ejemplo 10000, 30000 y 100000 bytes) y con uno imposible. Enséñame los JSON y comenta los resultados: ¿quién gana y por qué?, ¿cuadra con lo que se espera de DCT por bloques frente a wavelets a bajo bitrate?
- Prueba también el 400 (un `.txt`) y el 422 (`target_bytes` fuera de rango).
- Luego dame los **comandos exactos para mi PC con Windows** (PowerShell, Docker Desktop) para:
  1. `docker compose up --build`.
  2. Probar `/battle` con curl (`curl.exe`, ojo con el alias de PowerShell).
  3. Abrir `http://localhost:8000/docs`, probar `/battle` y hacer la captura → `screenshots/p1/ex6_battle.png`.
  4. Parar todo (`docker compose down`).

## 6. EXPLÍCAMELO TODO (esto es lo más importante)

Una sección muy bien explicada, como si fueras mi profe:

- **Cada archivo creado o cambiado**: para qué sirve y cómo encaja.
- **Cada decisión no obvia**: la búsqueda binaria, qué significa el `ratio` de JPEG 2000, por qué el resultado no clava el objetivo, por qué gris, por qué el mini-JPEG y FFmpeg no entran.
- **Qué mide SSIM y en qué se diferencia del PSNR**, con la intuición antes que la fórmula.
- **Por qué JPEG 2000 suele ganar a bitrate bajo** (bloques 8x8 y artefactos de bloque frente a wavelet sobre la imagen entera) y si nuestros números lo confirman.
- **2-3 preguntas que me podría hacer el profe**, con sus respuestas.

## 7. Git

- Trabaja en la rama **`Carrascal`** (créala desde `main` si no existe).
- **Commits pequeños y lógicos**, en inglés, conventional commits. Por ejemplo:
  - `feat(services): add SSIM to metrics`
  - `test: add tests for SSIM`
  - `feat(services): add JPEG vs JPEG2000 battle`
  - `test: add tests for services.battle`
  - `feat(api): add POST /battle`
  - `docs: add ex6 prompt to PROMPTS.md`
- **No hagas push**. No subas imágenes grandes.

## 8. PROMPTS.md

Añade al final la sección del ex6 con la misma estructura que las otras:

```markdown
## Ejercicio 6 – POST /battle

### Prompt
(este prompt entero, tal cual)

### Qué hizo la IA
(resumen corto)

### Qué tuve que arreglar a mano
TODO (Carrascal): rellenar después de probarlo con Docker.

### Cómo lo he verificado
(comandos y outputs + "captura de /battle en /docs en screenshots/p1/ex6_battle.png")
```

## 9. Si algo no está claro

Toma una decisión razonable y explícame por qué. No te inventes requisitos que no están en el enunciado ni adelantes ejercicios siguientes (nada de tests de endpoints, coverage, README ni protecciones del ex10).

¡Gracias!
~~~~

### Prompts de seguimiento

Después del prompt principal trabajamos paso a paso. Mis mensajes:

1. *"Antes de hacerlo, me vas a decir qué cosas vas a cambiar (sin
   cambiarlas) y iremos paso a paso."* → la IA me listó los 6 pasos y los
   archivos que tocaría en cada uno, y me planteó 4 decisiones abiertas.
2. *"Te confirmo"* → acepté las 4 decisiones que me propuso:
   `target_bytes` entre 500 B y 20 MB; imagen mínima de 16x16 (SSIM
   necesita su ventana de 11x11 y quita 5 píxeles de borde); si el
   objetivo es ≥ que la imagen en crudo, JPEG 2000 sin pérdidas y JPEG a
   calidad 95; empate → `"tie"`.
3. A partir de ahí, en cada paso: la IA escribía y probaba el cambio,
   paraba antes del commit, yo lo revisaba en VS Code y hacía el commit.

### Qué hizo la IA

- **`services/metrics.py`**: `ssim(a, b)` según Wang et al. (2004) con
  `scipy.ndimage.gaussian_filter` (σ=1.5, ventana 11x11, K1=0.01,
  K2=0.03, L=255, covarianza de población, sin contar los 5 píxeles de
  borde). Da **exactamente** el mismo valor que
  `skimage.metrics.structural_similarity` con los parámetros del paper.
- **`services/battle.py`** (nuevo): `battle(img, target_bytes)` con JPEG y
  JPEG 2000 de Pillow, todo en memoria.
  - JPEG: búsqueda binaria de la mayor `quality` (1..95) que cabe.
  - JPEG 2000: `quality_mode="rates"`, `ratio = crudo / objetivo`, y si
    se pasa sube el ratio en proporción (+2 %) hasta 10 intentos. Usa la
    wavelet 9/7 (`irreversible=True`), la del JPEG 2000 con pérdidas: a
    igual tamaño da 1.5-2.5 dB más que la 5/3 en nuestra foto. Sin
    pérdidas usa la 5/3.
  - Ganador: si solo un codec cabe en el objetivo gana ese (el otro ha
    gastado más bytes); si no, la métrica más alta; `"tie"` si empatan.
    Esta regla la propuso la IA al escribir el servicio y la acepté.
  - Quitó el `mode="L"` de `Image.fromarray` porque está obsoleto desde
    Pillow 11.3 (con un array uint8 2D ya sale en gris).
- **`app/schemas.py`**: `CodecResultOut` y `BattleOut`, con descripción en
  cada campo y el ganador como `Literal["jpeg", "jpeg2000", "tie"]`.
- **`app/routers/battle.py`** (nuevo) y `include_router` en `app/main.py`:
  `POST /battle` con `file` + `target_bytes`; 400 si no es imagen o mide
  menos de 16x16, 422 si `target_bytes` está fuera de 500..20 000 000,
  PSNR infinito → `null`.
- **Tests**: 10 nuevos de SSIM en `tests/test_metrics.py` (uno calculado a
  mano con dos imágenes planas: 0.995476) y 23 en `tests/test_battle.py`
  (honestidad del tamaño, búsqueda binaria, monotonía, casos límite,
  reglas del ganador). Sin tests de endpoints (ex7).
- Sin dependencias nuevas, sin tocar Dockerfiles ni compose.

### Qué tuve que arreglar a mano

Nada en el código. Lo probé con docker compose en mi PC con Windows y
funcionó a la primera: se montaron las dos imágenes, comprobé que el Pillow
del contenedor tenía soporte para JPEG 2000 y, al llamar a /battle con la
foto del S1 y 30000 bytes, me salieron exactamente los mismos números que
le salían a la IA (JPEG con calidad 27 y 42,95 dB; JPEG 2000 con 49,58 dB),
tanto con curl como desde /docs. Lo único que me pasó fue que la primera
vez el compose dio error porque no tenía Docker Desktop abierto. Lo abrí,
esperé a que arrancara y ya fue.

Antes de ponerme con esto me informé bastante por mi cuenta sobre cómo se
trabaja con FastAPI, Docker y git, y repasé la teoría de clase (la DCT por
bloques de 8x8, las wavelets, el PSNR y el SSIM). Por eso le pedí a la IA
que fuéramos paso a paso: antes de tocar nada me decía qué iba a cambiar,
yo revisaba cada cambio en VS Code y la mayoría de los commits los hice yo
después de mirarlo.

### Cómo lo he verificado

En el entorno de la IA (Python 3.13, mismas versiones de `requirements`):

```text
$ python -m pytest -q
252 passed
(219 de antes + 10 de SSIM + 23 de tests/test_battle.py)

$ flake8 app services tests
(sin errores -> PEP8 OK)

# SSIM contra scikit-image (mismos parámetros del paper), s1/foto.jpeg:
ruido σ=20     0.17795071602747...  ==  0.17795071602747...
blur 5x5       0.99095526045624...  ==  0.99095526045624...
idéntica       1.0                  ==  1.0
```

Con la API levantada (`uvicorn app.main:app`) y `s1/foto.jpeg`
(1138x1161, 1 321 218 bytes en crudo):

| target_bytes | JPEG | JPEG 2000 | Gana |
|---|---|---|---|
| 500 | q=1 → 17 289 B (no cabe) | 481 B · 24.33 dB · SSIM 0.882 | jpeg2000 |
| 10 000 | q=1 → 17 289 B (no cabe) | 9 998 B · 44.58 dB · 0.986 | jpeg2000 |
| 30 000 | q=27 · 29 693 B · 42.95 dB · 0.979 | 29 392 B · 49.58 dB · 0.993 | jpeg2000 |
| 100 000 | q=95 · 98 616 B · 62.73 dB · 0.9996 | 97 945 B · 55.08 dB · 0.997 | jpeg |
| 2 000 000 | q=95 · 98 616 B · 62.73 dB | lossless · 218 781 B · `null` · 1.0 | jpeg2000 |

```text
$ curl -F file=@s1/foto.jpeg -F target_bytes=30000 localhost:8000/battle
{"target_bytes":30000,"width":1138,"height":1161,"raw_size_bytes":1321218,
 "jpeg":{"parameter":"quality=27","size_bytes":29693,"within_target":true,
         "psnr_db":42.95,"ssim":0.9788},
 "jpeg2000":{"parameter":"ratio=44.94","size_bytes":29392,
             "within_target":true,"psnr_db":49.58,"ssim":0.9929},
 "winner_psnr":"jpeg2000","winner_ssim":"jpeg2000"}
(PSNR y SSIM recortados a 2 y 4 decimales aquí)

$ curl -F file=@hola.txt -F target_bytes=30000 .../battle
{"detail":"El archivo no es una imagen válida o está corrupto."}  [400]
$ curl -F file=@s1/foto.jpeg -F target_bytes=100 .../battle
{"detail":[{"type":"greater_than_equal", ... "ge":500}]}           [422]
$ curl -F file=@8x8.png -F target_bytes=1000 .../battle
{"detail":"La imagen tiene que medir al menos 16x16 píxeles."}     [400]
```

Lectura de los resultados:

- **A bitrate bajo gana JPEG 2000 de lejos.** JPEG ni siquiera puede bajar
  de ~17 KB: aunque cuantice casi todo a 0, cada bloque 8x8 sigue gastando
  bits en su DC y en el fin de bloque. La wavelet trabaja sobre la imagen
  entera y reparte los bytes entre subbandas, sin ese suelo y sin
  artefactos de bloque.
- **A 100 KB "gana" JPEG, pero es engañoso**: `s1/foto.jpeg` ya era un
  JPEG. Recomprimirla en JPEG reutiliza la misma rejilla 8x8 y la misma
  DCT que la compresión original, así que casi no pierde nada más;
  JPEG 2000 no tiene esa ventaja. Para una batalla justa habría que usar
  una imagen original sin comprimir (PNG).

Capturas en `screenshots/p1/ex6_battle.png` (`/battle` en `/docs`, 200 y
JSON) y `ex6_battle_curl.png` (`docker compose ps`, `jpg_2000` → `True`
y `curl.exe` a `/battle` desde Windows).

## Ejercicio 7 – Tests

Herramienta: Claude (Opus 5.5) en la app de Claude, con acceso a la carpeta
del repo, en mi rama `Carrascal`. Igual que en el ex6: la IA escribe y
prueba, yo reviso y lo pruebo en Docker en mi PC.

### Prompt

Mi mensaje fue *"seguimos con el 7, ves haciendo"*. Como en el ex6 ya
habíamos fijado la forma de trabajar (contexto, enunciado, decisiones,
tests, verificación, git, PROMPTS.md), la IA dejó por escrito el encargo
que iba a seguir, con la misma estructura. No es un mensaje mío, pero es
lo que guió el ejercicio:

~~~~markdown
# P1 "Ship it! JPEG as a Service" – Ejercicio 7: Tests

## 1. Contexto

El ex6 (POST /battle) ya está mergeado en `main` (PR #7). La API tiene 6
endpoints: `GET /health`, `POST /color/rgb-to-yuv`, `POST /image/resize`,
`POST /image/chroma`, `POST /jpeg/encode` y `POST /battle`. Hay 252 tests,
pero todos son de `services/`: ningún endpoint está probado.

Ojo con tres cosas del repo:
- `tests/conftest.py` tiene una fixture `autouse` que borra las variables
  `FFMPEG_*` en cada test (todos los tests empiezan en modo `local`).
- La imagen de la API NO tiene ffmpeg ni los tests, ni pytest; corre como
  UID 1000 y `/code` es de root.
- En el compose, la API tiene `FFMPEG_MODE=volume` y habla con el
  contenedor de FFmpeg por el volumen `/data` (ex5).

## 2. Enunciado del ejercicio 7

> Tests. Let the AI generate tests for every endpoint (FastAPI TestClient). Make them run inside Docker: docker compose run api pytest. Coverage ≥ 70% with pytest-cov. Deliver: coverage screenshot + one AI test that was wrong and how you fixed it

## 3. Qué quiero que hagas

- Tests de los 6 endpoints con `TestClient`: casos buenos, 422 de
  validación, 400 de archivos que no son imagen y 500 cuando ffmpeg falla,
  no responde o no está.
- Los de resize y chroma, con ffmpeg de verdad cuando se pueda: en local
  con el ffmpeg instalado y dentro de `docker compose run` a través del
  worker de FFmpeg (sin romper la fixture autouse); si no hay ninguno,
  skip.
- Cobertura con pytest-cov, mínimo 70 %, y que salga sola al hacer
  `pytest`.
- Que `docker compose run api pytest` funcione: tests y dependencias de
  test en la imagen, sin que pytest/coverage intenten escribir en `/code`.
- El linter no va en la imagen.
- **Ejecuta los tests tal como salgan, sin retocarlos antes**: si alguno
  está mal, lo arreglamos en un commit aparte para poder enlazarlo (es el
  entregable).
- PEP8, todo comentado y con la fuente de lo que saques de internet.

## 4. Verificación

pytest + flake8, simular la imagen (usuario sin privilegios, código en
solo lectura, worker real con FFMPEG_MODE=volume) y comandos para que yo
lo pruebe con Docker en Windows.

## 5. Git

Commits pequeños en inglés (conventional commits), sin push.
~~~~

### Prompts de seguimiento

1. Le pasé las capturas de `docker compose run --rm api pytest` y le pedí
   que siguiera.

### Qué hizo la IA

- **Dependencias**: nuevo `requirements-test.txt` (requirements.txt +
  pytest, pytest-cov y httpx2). `requirements-dev.txt` ahora incluye ese
  archivo + flake8. httpx2 y no httpx porque Starlette avisa de que usar
  httpx con su TestClient está obsoleto.
- **Fixtures** (`tests/conftest.py`): `client` (TestClient), imágenes de
  prueba y `ffmpeg_de_verdad`, que guarda las variables `FFMPEG_*` del
  arranque ANTES de que la fixture autouse las borre: dentro del compose
  las vuelve a poner y el trabajo va al contenedor de FFmpeg; fuera, usa
  el ffmpeg local o hace skip. `tests/helpers.py` con `imagen_a_bytes`.
- **51 tests nuevos** en `tests/test_api_health_color.py`,
  `tests/test_api_image.py` y `tests/test_api_jpeg_battle.py`.
- **pytest.ini**: `--cov=app --cov=services --cov-report=term-missing
  --cov-fail-under=70` siempre activado.
- **Dockerfile**: instala `requirements-test.txt`, copia `tests/` y
  `pytest.ini`, y pone `COVERAGE_FILE=/tmp/.coverage` y
  `PYTEST_ADDOPTS="-p no:cacheprovider"` porque `/code` es de root y la
  API corre como 1000. La imagen pesa unos MB más (lo miramos en el ex9).

### El test que la IA hizo mal (entregable)

En la primera versión
([commit 790a33c](https://github.com/JulioCaballero17/P1---Ship-it-/commit/790a33cfe888f389b706fdf7d8f42646a5c55356))
la IA escribió este test:

```python
def test_chroma_444_no_pierde_color(client, png_color, ffmpeg_de_verdad):
    """Con 4:4:4 no se submuestrea nada: la imagen sale igual que entra."""
    ...
    assert list(_abrir_png(r.content).getdata()) == list(original.getdata())
```

Falló:

```text
FAILED tests/test_api_image.py::test_chroma_444_no_pierde_color
At index 1 diff: (5, 250, 129) != (4, 250, 128)
```

**Por qué estaba mal**: es verdad que con 4:4:4 no se submuestrea, pero
el endpoint pasa la imagen por YUV y vuelve a RGB, en 8 bits, y eso
redondea. Además ffmpeg usa el rango limitado de BT.601 (Y entre 16 y
235). Es lo mismo que vimos en el ex2 del S1 con el rojo puro (V = 255.5,
que no cabe en un byte). Lo medimos: con 4:4:4 el error máximo es 2 por
canal; con ruido y 4:2:2 o 4:2:0, más de 150.

**Cómo lo arreglé**
([commit 121f88b](https://github.com/JulioCaballero17/P1---Ship-it-/commit/121f88b383b3ce6f56d663779f2db087291814ae)):

- `test_chroma_444_solo_cambia_por_redondeo`: con una imagen de ruido,
  4:4:4 cambia como mucho 2 niveles por canal.
- `test_chroma_420_pierde_color_de_verdad`: con la misma imagen, el error
  medio de 4:2:0 es más de 10 veces el de 4:4:4. Así el test sigue
  demostrando que el submuestreo ocurre, que es lo que de verdad quería
  comprobar el original.

### Qué tuve que arreglar a mano

Nada en el código. Construí la imagen nueva y lancé los tests dentro de
Docker en mi PC con Windows y salió todo a la primera: 284 tests pasan, 19
se saltan y la cobertura es del 99,66 %. A la IA le salía un test saltado
menos porque en su ordenador tiene scikit-image instalado, y en la imagen
no está, así que ese test (el que compara nuestro SSIM con el suyo) se
salta solo, como tiene que ser. Los otros 18 son los tests unitarios de
resize y chroma que necesitan ffmpeg dentro del contenedor de la API, que
no lo tiene; los endpoints sí se prueban con ffmpeg de verdad, pasando por
el contenedor de FFmpeg.

### Cómo lo he verificado

En el entorno de la IA (Python 3.13):

```text
$ python -m pytest -q
TOTAL                         581      2    99%
Required test coverage of 70% reached. Total coverage: 99.66%
303 passed
(252 de antes + 51 de los endpoints)

$ flake8 app services tests
(sin errores)

# Sin ffmpeg en el PATH (peor caso):
282 passed, 21 skipped, cobertura 99 %

# Simulando la imagen: usuario sin privilegios, código en solo lectura,
# worker.sh real y FFMPEG_MODE=volume
285 passed, 18 skipped, cobertura 99.66 %
worker: 8 trabajos "termina código=0" (los de los tests de resize/chroma)
carpeta del volumen vacía al acabar, nada escrito en el código
```

En mi PC con Windows:

```text
> docker compose build
> docker compose run --rm api pytest -q
services/ffmpeg_runner.py     111      2    98%   329-331
TOTAL                         581      2    99%
Required test coverage of 70% reached. Total coverage: 99.66%
284 passed, 19 skipped in 8.42s

> docker compose logs ffmpeg
[worker] arrancado, vigilando /data/jobs
[worker] 9888790eaae046fd94c92f8965a78952 empieza (6 argumentos)
[worker] 9888790eaae046fd94c92f8965a78952 termina código=0
...
16 trabajos con "termina código=0": 8 por cada vez que lancé pytest
(2 de resize + 3 de chroma + 1 de 4:4:4 + 2 de 4:2:0 vs 4:4:4), o sea,
los tests de los endpoints de imagen pasan de verdad por el contenedor
de FFmpeg a través del volumen.
```

Capturas en `screenshots/p1/ex7_coverage.png` (la tabla de cobertura
dentro de Docker) y `ex7_ffmpeg_logs.png` (los trabajos de los tests en
los logs del contenedor de FFmpeg).

## Ejercicio 8 – README + arquitectura

Herramienta: Claude (Opus 5.5) en la app de Claude, con acceso a la carpeta
del repo, en mi rama `Carrascal`.

### Prompt

Mi mensaje fue *"vamos ya con el 8"*. Igual que en el ex7, la IA dejó por
escrito el encargo que iba a seguir (no es un mensaje mío, pero es lo que
guió el ejercicio):

~~~~markdown
# P1 "Ship it! JPEG as a Service" – Ejercicio 8: README + arquitectura

## Enunciado

> README + architecture. Ask the AI to generate a Mermaid architecture diagram from your code. Check it: does it match what you really built? Fix it if not. README: what it does, how to run it, curl examples for each endpoint. Deliver: README that a mate could follow from scratch

## Qué hacer

1. Generar el diagrama Mermaid leyendo el código (app/, services/,
   Dockerfiles, docker-compose.yml, worker.sh), sin repasarlo: es la
   versión "de la IA" que luego hay que comprobar.
2. Comprobarlo contra el código de verdad, no a ojo: sacar los imports
   reales de app/ y services/ con un script (ast) y comparar flecha a
   flecha; y para la parte de Docker, revisar qué viaja de verdad por el
   volumen (ffmpeg_runner.py y worker.sh). Apuntar cada fallo.
3. Corregirlo, en un commit aparte del diagrama original, para que se vea
   el antes y el después.
4. README nuevo (el actual solo tiene un título): qué hace, tabla de
   endpoints, el diagrama, cómo arrancarlo desde cero con Docker, un curl
   de cada endpoint con su respuesta real, tests, uso sin Docker,
   variables de entorno, estructura del repo y problemas típicos.
5. Ejecutar todos los comandos del README tal cual están escritos y poner
   las respuestas que salen de verdad.
6. La prueba final la hago yo: clonar en una carpeta vacía en Windows y
   seguir solo el README.

Commits pequeños en inglés, sin push. Español, tono cercano.
~~~~

### Prompts de seguimiento

1. Hice la prueba de seguir el README desde cero y le pasé las salidas de
   la terminal ("rarillo, ¿no?" cuando fallaron los tests).
2. Le pasé las salidas después del arreglo.

### Qué hizo la IA

- Generó el diagrama Mermaid (v1, abajo) y lo comprobó contra los imports
  reales sacados con `ast`. Tenía 5 fallos; los corrigió en un commit
  aparte.
- Escribió el README nuevo y ejecutó cada ejemplo tal cual contra la API.
- Cuando la prueba desde cero falló, encontró la causa (CRLF en
  `worker.sh`) y la arregló con `.gitattributes`; añadió la versión de
  PowerShell en una línea de cada ejemplo.

### El diagrama que generó la IA y lo que estaba mal

Versión de la IA
([commit 5df9023](https://github.com/JulioCaballero17/P1---Ship-it-/commit/5df9023bc1c231149948b1ed1c17170e71c7b434)):

```mermaid
flowchart LR
    cliente["Cliente<br/>curl · navegador · /docs"] -->|"HTTP :8000"| main

    subgraph api["Contenedor api (FastAPI, UID 1000)"]
        main["app/main.py<br/>GET /health"] --> rcolor["routers/color.py<br/>POST /color/rgb-to-yuv"]
        main --> rimage["routers/image.py<br/>POST /image/resize · /image/chroma"]
        main --> rjpeg["routers/jpeg.py<br/>POST /jpeg/encode"]
        main --> rbattle["routers/battle.py<br/>POST /battle"]

        rcolor --> scolor["services/color.py"]
        rimage --> sresize["services/resize.py"]
        rimage --> schroma["services/chroma.py"]
        rjpeg --> smini["services/mini_jpeg.py"]
        smini --> sdct["services/dct.py"]
        smini --> szig["services/zigzag.py"]
        smini --> srle["services/rle.py"]
        smini --> smetrics["services/metrics.py"]
        rbattle --> sbattle["services/battle.py<br/>Pillow: JPEG + JPEG 2000"]
        sbattle --> smetrics
        sresize --> runner["services/ffmpeg_runner.py"]
        schroma --> runner
    end

    runner -->|"escribe id.job"| vol[("volumen shared-data<br/>/data/jobs")]
    vol -->|"lee id.job"| worker

    subgraph ff["Contenedor ffmpeg (UID 1000)"]
        worker["worker.sh"] --> ffmpeg["ffmpeg"]
    end

    worker -->|"escribe id.done / id.err"| vol
```

Comparado con el código (imports reales con `ast` + lectura de
`ffmpeg_runner.py` y `worker.sh`):

| # | Fallo del diagrama de la IA | Qué hay en el código |
|---|---|---|
| 1 | Falta `routers/image.py → ffmpeg_runner.py` | El router importa `ffmpeg_work_dir()`, que crea la carpeta de cada petición en el volumen |
| 2 | Falta `routers/battle.py → mini_jpeg.py` | `/battle` usa `load_grayscale` del mini-JPEG para leer la imagen en gris |
| 3 | Por el volumen solo viajan los `.job` (`/data/jobs`) | La imagen va por `/data/work/req-…/`: la API la guarda ahí y ffmpeg lee la entrada y escribe `salida.png` en esa carpeta. El `.job` solo lleva los argumentos |
| 4 | No hay vuelta hacia la API | La API espera el `.done` / `.err` y después lee `salida.png` |
| 5 | No sale el modo `local` | Sin compose, `ffmpeg_runner` llama a ffmpeg con `subprocess` |

Lo que estaba bien: los 6 endpoints, la cadena del mini-JPEG
(dct → zigzag → rle → metrics), que la batalla usa Pillow y no ffmpeg, y
que el contenedor de FFmpeg no tiene puertos. Corregido en el
[commit 0079de2](https://github.com/JulioCaballero17/P1---Ship-it-/commit/0079de2a77eabe121d9e190f2b6b1735b7f7b07a)
(el diagrama bueno es el del README).

### Qué tuve que arreglar a mano

En el código de la API, nada. Pero la prueba de seguir el README desde
cero sirvió de mucho. Cloné el repo en una carpeta vacía en Windows,
levanté los contenedores siguiendo los pasos y fui probando los ejemplos.
/health, color, jpeg/encode y battle salieron perfectos, pero resize y
chroma tardaban 30 segundos y en vez de la imagen devolvían un error. Al
lanzar los tests fallaron justo los 7 que pasan por el contenedor de
FFmpeg, y tardaron tres minutos y medio.

La causa: al clonar, el git de Windows convierte los saltos de línea al
formato de Windows (CRLF), y el worker.sh se rompe porque la primera línea
pasa a ser "#!/bin/sh" con un retorno de carro pegado. Linux busca un
programa que se llama así, no lo encuentra y el worker ni arranca. En
nuestra carpeta de siempre no pasaba porque se clonó sin esa conversión,
así que nunca lo habríamos visto. Lo arreglamos con un .gitattributes que
obliga a que los .sh vayan siempre con saltos de línea de Linux
([commit b4efb6c](https://github.com/JulioCaballero17/P1---Ship-it-/commit/b4efb6ca5a5c2ea8b3d448161d3a2f0675a6fec9)).
Volví a clonar desde cero y ya pasaba todo: 284 tests en 7 segundos.

Lo otro fue que los ejemplos del README estaban partidos en varias líneas
con una barra al final, y eso en PowerShell no funciona: los tuve que
pegar en una sola línea. Ahora cada ejemplo tiene también su versión de
PowerShell.

### Cómo lo he verificado

```text
# Imports reales de app/ y services/ (ast), comparados flecha a flecha
# con el diagrama -> los 5 fallos de la tabla.

# El diagrama corregido se renderiza bien (mermaid-cli).

# Cada ejemplo del README ejecutado tal cual contra la API:
GET  /health                 -> {"status":"ok"}
POST /color/rgb-to-yuv       -> {"y":76.24499999999999,"u":84.97232,"v":255.5}
POST /image/resize factor=4  -> PNG 284x290
POST /image/chroma 4:2:0     -> PNG 1138x1161
POST /jpeg/encode q=50       -> 76594 pares RLE, 153188 B, 46.83 dB
POST /battle 30000           -> jpeg q=27 42.95 dB / jpeg2000 49.58 dB
POST /image/resize factor=1  -> 422

# Clon simulando Windows (core.autocrlf=true) con el .gitattributes:
ffmpeg/worker.sh: POSIX shell script ... (LF)
```

En mi PC con Windows, siguiendo el README en un clon nuevo:

```text
1ª vez (sin .gitattributes):
  resize / chroma -> 30 s y 98 bytes (el JSON del error 500)
  docker compose run --rm api pytest -> 7 failed, 277 passed, 19 skipped (3 min 33 s)
  worker.sh del clon: "#!/bin/sh\r\n" (CRLF)

2ª vez (con .gitattributes):
  worker.sh: "#!/bin/sh\n" (LF)
  docker compose run --rm api pytest -> 284 passed, 19 skipped in 7.21s
  Total coverage: 99.66%
```

Captura de los tests en el clon desde cero en
`screenshots/p1/ex8_clon_desde_cero_tests.png`.

## Ejercicio 9 – AI review de la infraestructura

Herramienta: Claude (Opus 5.5) en la app de Claude, con acceso a la carpeta
del repo, en mi rama `Carrascal`.

El entregable de este ejercicio es **[AI_REVIEW.md](AI_REVIEW.md)** (la
sección "P1, ejercicio 9", debajo de la revisión del S1). Ahí están el
prompt completo, la tabla de sugerencias (aceptada / rechazada / por qué),
los tamaños antes y después y la verificación. Aquí solo el resumen, para
que PROMPTS.md tenga todos los ejercicios.

### Prompt

Mis mensajes: *"seguimos"*, *"vale, me parece guay"* (aceptar la tabla de
decisiones que me propuso) y *"a"* (elegir la opción A en la duda de R3).
El encargo que siguió la IA está copiado entero en AI_REVIEW.md,
sección 1.

### Qué hizo la IA

- Pidió medir antes de tocar nada (`docker image ls` + `docker history`) y
  miró qué había dentro de la capa de `pip install` de la API.
- Revisó los Dockerfiles y el compose y propuso 13 sugerencias con una
  decisión y un motivo para cada una; no cambió nada hasta que las acepté.
- Aplicó las aceptadas, una por commit: quitar scipy (DCT y filtro
  gaussiano con numpy), FFmpeg sobre Alpine, `python:3.13-slim-trixie`, y
  en el compose `read_only`, `tmpfs`, `cap_drop`, `no-new-privileges` y
  el healthcheck de la API.
- Al quitar scipy encontró que los números del test de regresión del S1
  dependían del ruido del float en los empates x.5, y me dio tres
  opciones (elegí la A: redondeo determinista).

### Qué tuve que arreglar a mano

Nada en el código. Medí las imágenes antes y después en mi PC y lancé los
tests dentro de Docker con la imagen nueva de FFmpeg (Alpine trae ffmpeg
8.1 en vez del 5.1 de Debian, y podía cambiar los resultados de chroma),
y pasaron todos a la primera. Lo que sí tuve que decidir yo fue qué hacer
con los números del S1 cuando cambiaron al quitar scipy: preferí que el
resultado no dependiera de la librería antes que conservar unos números
que, en parte, eran ruido.

### Cómo lo he verificado

```text
antes:   practice1-api 548 MB, practice1-ffmpeg 759 MB
después: practice1-api 359 MB, practice1-ffmpeg 201 MB   (−57 % en total)
docker compose ps                     -> api (healthy)
docker compose run --rm api pytest -q -> 288 passed, 19 skipped, 99.67 %
docker run --rm practice1-ffmpeg -version -> ffmpeg 8.1.4 (Alpine)
```

Capturas en `screenshots/p1/ex9_antes.png`, `ex9_despues.png` y
`ex9_tests_alpine.png`.

## Ejercicio 10 – AI as attacker

Herramienta: Claude (Opus 5.5) en la app de Claude, con acceso a la carpeta
del repo, en mi rama `Carrascal`.

El entregable de este ejercicio es **[AI_ATTACKS.md](AI_ATTACKS.md)**: ahí
están el prompt completo, cada ataque (¿funcionó?), el arreglo con el
enlace a su commit, el antes y el después medidos y la verificación. Aquí
solo el resumen, para que PROMPTS.md tenga todos los ejercicios.

### Prompt

Mis mensajes: *"ya"* (empezar) y *"ok"* (aceptar el plan de arreglos). El
encargo que siguió la IA está copiado entero en AI_ATTACKS.md, sección 1.

### Qué hizo la IA

- Sacó 12 ataques y los lanzó todos contra la API de verdad (modo volumen
  con el worker real), midiendo tiempo y memoria. Funcionaron 4: archivo
  de 300 MB, bomba de 400 MP (500), bomba de 77 KB y 9000x9000 (89 s y
  2,1 GB de RAM) y 300 peticiones a la vez (/health muerto 30 s).
- Me enseñó la tabla y el plan, y después de que dijera que sí: límite de
  20 MB por petición, límite de 4 MP mirando solo la cabecera, /health
  asíncrono, máximo 4 peticiones pesadas a la vez (503 para el resto) y
  límites de memoria y CPU en el compose. Los límites, elegidos con
  medidas.
- 16 tests nuevos (tests/test_limites.py) y un script que repite todos
  los ataques (ataques/ataques.py), solo con la biblioteca estándar para
  poder lanzarlo en un contenedor desechable.

### Qué tuve que arreglar a mano

Nada en el código. Probé todo en Docker en mi PC: los tests (304 pasan) y
el script de ataques contra mi propio compose (26 pruebas, ningún ataque
funciona). Con docker stats comprobé que, después de recibir 680 MB de
ataques, la API seguía usando menos de 100 MB. Por el camino salieron dos
cosas que están contadas en AI_ATTACKS.md, sección 4: el primer arreglo
de los envíos chunked daba 400 en vez de 413, y un falso positivo de curl
que hacía parecer que la inyección en "mode" funcionaba.

### Cómo lo he verificado

```text
docker compose run --rm api pytest -q   -> 304 passed, 19 skipped, 99.27 %
docker run ... ataques/ataques.py       -> 26 pruebas, 0 ataques que funcionan
docker stats                            -> api 98 MiB / 2.5 GiB tras 680 MB de ataques
```

Capturas en `screenshots/p1/ex10_tests.png`, `ex10_ataques.png` y
`ex10_docker_stats.png`.

# S2 – MPEG-4 Lab

> **Cómo se hicieron los ejercicios 3 a 9** (nota del orquestador). Los
> ejercicios 1 y 2 los hizo Julio con la IA, de forma interactiva. Los ejercicios 3 a 9 los hizo un **agente trabajador**
> (Claude Code en modo no interactivo, `claude -p`), lanzado y revisado por
> un **agente orquestador** (otra sesión de Claude Code) que seguía estas
> instrucciones: [`agent_logs/s2_orquestador_instrucciones.md`](agent_logs/s2_orquestador_instrucciones.md).
> En cada ejercicio, el orquestador le mandó al trabajador el prompt (que
> se copia literal en *Prompt*) y comprobó el resultado por su cuenta:
> tests, flake8, Docker con BBB y los fotogramas. Lo que revisó está en
> *Revisión del orquestador*. El log de cada trabajador está en
> `agent_logs/exN_*.md` y el del orquestador en
> [`agent_logs/s2_orquestador.md`](agent_logs/s2_orquestador.md).
> Después, Julio revisó todo y escribió *Qué tuve que arreglar a mano*.

> **Dónde está ahora cada cosa.** La entrega se ordenó después en
> [`S2/`](S2/README.md), una carpeta por ejercicio. Las rutas que salen
> abajo son las de cuando se hizo cada ejercicio: `S2_RESULTS.md`
> (sección N) es ahora `S2/exN/README.md`, y `screenshots/s2/exN_*`,
> `results/s2/exN/` y `EX1_COMPARISON.md` están en su `S2/exN/`.

## Ejercicio 1 – Dar contexto a la IA

### Prompt

~~~~markdown
Hola! Te pongo en contexto rápido y luego te explico qué quiero, ¿vale?

## 1. Contexto del proyecto

Estoy haciendo el seminario **S2 "MPEG-4 Lab"** de la asignatura de codificación de vídeo de la UPF (Containers · GOP · Motion vectors · AI agents). El S2 se hace **en el mismo repo que la práctica P1 "Ship it! JPEG as a Service"**: cada cosa nueva del S2 = un endpoint nuevo en la API que ya tenemos.

Lo que ya hay en el repo (léelo tú mismo para confirmarlo, no te fíes solo de este resumen):

- `app/main.py`: la app de FastAPI (`GET /health`) y el registro de routers.
- `app/routers/`: `color.py`, `image.py`, `jpeg.py` (un router por grupo, con `prefix` y `tags`). Los routers NO tienen comandos de ffmpeg: validan la entrada, llaman a `services/` y traducen errores a 400/422/500.
- `app/schemas.py`: modelos de Pydantic y enums (p. ej. `ChromaMode`).
- `services/`: la lógica (código del S1 migrado: dct, dwt, rle, zigzag, mini_jpeg, metrics, color, resize, chroma).
- `services/ffmpeg_runner.py`: **la única forma de ejecutar ffmpeg** (`run_ffmpeg(args, context=...)`, sin `"ffmpeg"` delante) y `ffmpeg_work_dir()` para las carpetas temporales. Modo `FFMPEG_MODE=local` (subprocess, Mac y tests) o `volume` (docker-compose: la API deja un `.job` en el volumen y `ffmpeg/worker.sh` lo ejecuta en el contenedor de FFmpeg).
- `Dockerfile` (API, sin ffmpeg, UID 1000), `ffmpeg/Dockerfile` + `ffmpeg/worker.sh`, `docker-compose.yml` (proyecto `practice1`, volumen `shared-data` en `/data`).
- `tests/` con pytest (`pytest.ini` con `pythonpath = .`, fixtures en `conftest.py`, los tests que necesitan ffmpeg hacen skip si no está).
- `requirements.txt` (runtime, versiones fijadas con `==`) y `requirements-dev.txt` (pytest, flake8).
- `PROMPTS.md` (registro de prompts del P1, ejercicio a ejercicio), `AI_REVIEW.md`, `EX5_JUSTIFICATION.md`, `screenshots/p1/`, `s1/`.

Este es el **ejercicio 1** del S2. Los siguientes (NO los hagas ahora, solo para que sepas hacia dónde vamos) son endpoints que trabajan con **vídeo** (Big Buck Bunny): cambiar resolución, chroma subsampling de un vídeo, info del vídeo con ffprobe, montar un MP4 con 1 vídeo + 3 pistas de audio (AAC mono, MP3 estéreo, AC3), contar pistas, vídeo con macroblocks y motion vectors, vídeo con histograma YUV, explorador de GOP (tipos de frame I/P/B y tamaños) y una "prompt battle" entre dos IAs.

## 2. Enunciado del ejercicio 1

> **Give the AI some context.** Write an AI_CONTEXT.md (or CLAUDE.md / AGENTS.md) for your repo: architecture, conventions, how you call FFmpeg, how you test. Set up an AI coding agent of your choice on your repo and feed it this file. Give the agent the same task with and without the context file. What changes?
> Deliver: AI_CONTEXT.md + the before/after comparison

## 3. Qué quiero que hagas

En esta sesión SOLO haces la parte 1 (el archivo de contexto) y preparas la parte 2 (la comparación la lanzo yo en sesiones nuevas, ver 3.3).

### 3.1. `CLAUDE.md` en la raíz del repo

Escríbelo **después de leer el repo de verdad** (main, routers, services, ffmpeg_runner, worker, tests, Dockerfiles, compose, PROMPTS.md y el `git log`). Lo llamamos `CLAUDE.md` porque así el agente lo carga solo al arrancar en el repo. Tiene que ser **corto y útil para un agente** (máximo ~150 líneas): reglas concretas y comprobables, no una redacción. Secciones:

1. **Qué es el proyecto**: P1 + S2, una frase cada uno.
2. **Arquitectura**: árbol de carpetas comentado y el flujo de una petición (router → service → `run_ffmpeg` → local / worker por volumen).
3. **Cómo se llama a FFmpeg** (la parte más importante):
   - Nunca `subprocess` directo en routers ni services: siempre `run_ffmpeg([...], context="...")`.
   - Carpetas temporales siempre con `with ffmpeg_work_dir() as carpeta:`, nombres fijos (no el nombre que manda el cliente), leer la salida dentro del `with`.
   - Por qué: en docker-compose ffmpeg corre en OTRO contenedor y solo ve el volumen.
   - **Punto abierto (no lo resuelvas ahora):** el worker solo ejecuta `ffmpeg`, así que en el S2 habrá que decidir cómo se ejecuta `ffprobe`. Déjalo apuntado como pendiente.
4. **Convenciones de código**: lo que veas que se usa de verdad (comentarios y docstrings en español, sección "Fuentes:" con links en los docstrings, PEP8/flake8, type hints, `Annotated[..., File()/Form()]`, enums en `app/schemas.py`, respuestas binarias con `Response(content=..., media_type=...)`, errores 400 = culpa del cliente, 422 = validación de FastAPI, 500 = fallo de ffmpeg/worker, etc.).
5. **Vídeos**: los vídeos (Big Buck Bunny y todo lo que se genere) **nunca** se suben a GitHub; van en `media/` (ignorada). Los tests usan vídeos sintéticos pequeños generados con ffmpeg (`testsrc`, `sine`), no BBB.
6. **Cómo se testea**: comandos exactos (`python -m pytest -v`, `flake8 app services tests`, `uvicorn app.main:app --reload`, `docker compose up --build`), y la regla de que cada service nuevo lleva su `tests/test_*.py` y los tests de ffmpeg hacen skip si no está instalado.
7. **Git**: commits pequeños en inglés con prefijo (`feat(api):`, `feat(services):`, `test:`, `docs:`, `build:`, `chore:`), uno por cambio lógico.
8. **Registro de la IA**: cada ejercicio del S2 se documenta en `PROMPTS.md` con *Prompt / Qué hizo la IA / Qué tuve que arreglar a mano / Cómo lo he verificado*, y el log completo del agente va en `agent_logs/`.
9. **Qué NO hacer**: no tocar `s1/` ni lo del P1 salvo que se pida, no añadir extras que no pide el enunciado, no subir vídeos, no meter dependencias nuevas sin ponerlas en `requirements*.txt` con versión fijada.

### 3.2. Preparación del S2

- `.gitignore`: añade `media/` y las extensiones de vídeo/audio (`*.mp4`, `*.mkv`, `*.mov`, `*.avi`, `*.webm`, `*.aac`, `*.mp3`, `*.ac3`, `*.yuv` nuevos…) **sin** dejar de seguir los archivos que ya están en el repo (comprueba con `git status` / `git ls-files` que no desaparece nada del S1/P1; si una regla los afectara, explícamelo).
- Crea `media/.gitkeep` (y que `.gitkeep` sí se siga) y `agent_logs/.gitkeep`.
- Añade `media/` al `.dockerignore`.

### 3.3. La comparación con/sin contexto (la lanzo yo, tú prepárala)

Crea `EX1_COMPARISON.md` con la **plantilla** de la comparación (sin rellenar resultados, que todavía no existen):

- La **tarea idéntica** que se le dará al agente las dos veces, literal, en un bloque de código:
  > Añade a la API un endpoint que cambie la resolución de un vídeo con FFmpeg. Recibe el vídeo y la anchura y altura de salida, y devuelve el vídeo redimensionado. Añade tests.
- El **procedimiento** (para que se pueda repetir):
  1. Rama `ex1-sin-contexto` desde `main`, borrando `CLAUDE.md` en esa rama (commit `chore: remove CLAUDE.md for ex1 baseline`). Sesión NUEVA del agente, pegar la tarea, dejarle trabajar sin ayudar, exportar el log a `agent_logs/ex1_sin_contexto.md`.
  2. Rama `ex1-con-contexto` desde `main` (con `CLAUDE.md`). Sesión NUEVA, misma tarea, mismo agente y modelo, exportar el log a `agent_logs/ex1_con_contexto.md`.
  3. Ninguna de las dos ramas se mergea a `main` (el ex2 se hace aparte); se suben para que se vean en el historial.
- Una **tabla** con criterios que se puedan comprobar mirando el diff, con columnas *Sin contexto / Con contexto*:
  - ¿Usa `run_ffmpeg` o `subprocess` directo? ¿Usa `ffmpeg_work_dir`?
  - ¿Dónde pone el código (router nuevo/existente, service nuevo)?
  - ¿Funcionaría en docker-compose (modo `volume`)?
  - ¿Valida la entrada (400/422) y traduce errores de ffmpeg a 500?
  - ¿Tests? ¿Pasan? ¿Usan vídeo sintético o se inventan/suben un vídeo?
  - ¿Comentarios/docstrings en español con fuentes?
  - ¿Commits con el formato del repo? ¿Ha intentado subir algún vídeo?
  - Nº de archivos y líneas cambiadas (`git diff --stat main`), tiempo y nº de intervenciones mías.
- Una sección vacía **"Conclusión: qué cambia"** para rellenar después.

## 4. Cómo quiero el código / los archivos

- Todo en español salvo los mensajes de commit.
- `CLAUDE.md` tiene que describir **lo que hay**, no lo que te gustaría que hubiera. Si ves algo incoherente en el repo, dímelo en la explicación, no lo arregles.
- No toques código de `app/`, `services/` ni `tests/` en este ejercicio.

## 5. Verificación

- `python -m pytest -v` y `flake8 app services tests` siguen pasando igual que antes (enséñame el output).
- `git status` y `git ls-files | wc -l` antes y después del cambio del `.gitignore`: no se deja de seguir ningún archivo que ya estaba.
- Prueba que el `.gitignore` funciona: crea un `media/prueba.mp4` vacío, enséñame que `git status` no lo ve y bórralo.
- Relee `CLAUDE.md` comprobando cada ruta, nombre de función y comando contra el repo real.

## 6. EXPLÍCAMELO TODO (esto es lo más importante)

Cuando acabes, como si fueras mi profe:

- Qué es un archivo de contexto para un agente, por qué existe (el agente empieza cada sesión sin memoria del proyecto) y qué diferencia hay entre `CLAUDE.md`, `AGENTS.md` y `AI_CONTEXT.md`.
- Cada sección de `CLAUDE.md`: por qué está y qué error del agente intenta evitar.
- Qué esperas que cambie en la comparación con/sin contexto y por qué (para luego ver si acierto).
- Cualquier incoherencia que hayas visto en el repo.
- 2-3 preguntas que me podría hacer el profe sobre este ejercicio, con sus respuestas.

## 7. Git

Commits separados, por ejemplo:
1. `docs: add CLAUDE.md with project context for AI agents`
2. `chore: ignore media/ and video/audio files for S2`
3. `docs: add ex1 comparison template`
4. `docs: add S2 ex1 prompt to PROMPTS.md`

NO hagas push y NO crees todavía las ramas de la comparación (las hago yo).

## 8. PROMPTS.md

Al final de `PROMPTS.md` añade un título `# S2 – MPEG-4 Lab` y debajo:

## Ejercicio 1 – Dar contexto a la IA

### Prompt
(este prompt entero, literal, dentro de un bloque `~~~~markdown`)

### Log del agente
(enlace a `agent_logs/ex1_context_file.md`, que lo exporto yo, y a los dos logs de la comparación)

### Qué hizo la IA
(resumen corto tuyo)

### Qué tuve que arreglar a mano
(déjalo vacío, lo relleno yo)

### Cómo lo he verificado
(los comandos de la sección 5 con su output)

## 9. Si algo no está claro

Si algo del enunciado o del repo no te cuadra, pregúntame antes de inventártelo.
~~~~

### Log del agente

- Esta sesión: [agent_logs/ex1_context_file.md](agent_logs/ex1_context_file.md)
- Comparación sin contexto: [agent_logs/ex1_sin_contexto.md](agent_logs/ex1_sin_contexto.md)
- Comparación con contexto: [agent_logs/ex1_con_contexto.md](agent_logs/ex1_con_contexto.md)

### Qué hizo la IA

- Vio que mi rama `Julio-Caballero` iba 53 commits por detrás de
  `origin/main` (le faltaban los ejercicios 6–10 de la P1) y me preguntó
  sobre qué base trabajar. Elegí actualizarla (`git merge --ff-only`).
- **`CLAUDE.md`** (125 líneas, 9 secciones), escrito después de leer el
  repo. Deja como puntos abiertos `ffprobe` y los límites pensados para
  imágenes (20 MB por petición, 30 s de espera al worker).
- **`.gitignore`**: `media/*` con la excepción `!media/.gitkeep`, las
  extensiones de vídeo y audio, y la excepción `!s1/**/*.yuv` para los
  cuatro `.yuv` del S1. **`.dockerignore`**: `media/`.
- **`EX1_COMPARISON.md`**: la plantilla de la comparación, sin resultados.
  Añadió una lista de cosas que pueden falsearla (por ejemplo, que este
  `PROMPTS.md` también está en la rama sin contexto).
- No tocó nada de `app/`, `services/` ni `tests/`.

### Qué tuve que arreglar a mano

- La rama `Julio-Caballero` iba 53 commits por detrás de `main` (el prompt
  daba por hecho que estaba al día). El agente lo detectó y paró a
  preguntar; la actualicé con `git merge --ff-only origin/main` antes de
  escribir `CLAUDE.md`.
- La plantilla decía sacar las ramas de la comparación desde `main`; al
  final las saqué desde `Julio-Caballero` (mismo contenido, sin tener que
  hacer PR a `main` todavía).
- El agente avisó de una "fuga": `PROMPTS.md` y `EX1_COMPARISON.md` cuentan
  las reglas de `CLAUDE.md`. Los borré en las DOS ramas, para que la única
  diferencia fuera `CLAUDE.md`.
- Big Buck Bunny venía en un `.zip`: lo descomprimí en `media/bbb.mp4` y
  comprobé con `ffprobe` y `git status` que no se sube.
- Rellené yo los resultados y la conclusión de `EX1_COMPARISON.md`
  después de las dos sesiones.

### Cómo lo he verificado

```text
# Antes hubo que instalar en el .venv lo que faltaba (pytest-cov, httpx2):
$ pip install -r requirements-dev.txt

$ python -m pytest -v
antes:   322 passed, 1 skipped, cobertura 99.27 %
después: 322 passed, 1 skipped, cobertura 99.27 %  (mismos resultados test a test)
(el skip es test_ssim_igual_que_scikit_image: scikit-image no está instalado)

$ flake8 app services tests
(sin errores, antes y después)

$ git ls-files | wc -l        # antes y después de cambiar el .gitignore
103
103                           (y la lista de archivos es idéntica)
$ git ls-files -ci --exclude-standard
(vacío: ningún archivo seguido queda afectado por una regla)

$ touch media/prueba.mp4 && git status --short -uall
 M .dockerignore
 M .gitignore
?? CLAUDE.md
?? EX1_COMPARISON.md
?? agent_logs/.gitkeep
?? media/.gitkeep
$ rm media/prueba.mp4         (no aparece: ignorado)

# CLAUDE.md contra el repo, con un script: 35 rutas, nombres de funciones,
# clases y variables, límites, type hints, docstrings y "import subprocess"
# solo en ffmpeg_runner.py
fallos: 0

$ uvicorn app.main:app --reload --port 8017   -> GET /health {"status":"ok"}
$ docker compose config --quiet               -> YAML válido
(Docker Desktop estaba cerrado: "docker compose up --build" y
 "docker compose run --rm api pytest" NO se han ejecutado)
```

## Ejercicio 2 – Resolución

### Prompt

~~~~markdown
# S2 "MPEG-4 Lab" – Ejercicio 2: cambiar la resolución de un vídeo

Hola! Seguimos con el S2 en este repo. Lee primero `CLAUDE.md` (arquitectura, cómo se llama a FFmpeg, convenciones, tests, git y registro) y síguelo en todo. Ignora las ramas `ex1-sin-contexto` y `ex1-con-contexto`: eran una prueba del ejercicio 1 y no se van a usar.

## 1. Enunciado del ejercicio 2

> **Resolution.** Create an endpoint to change the resolution of Big Buck Bunny (FFmpeg in the backend). Free interpretation: output as you want.
> Deliver: endpoint + prompt in PROMPTS.md

## 2. Qué quiero que hagas

`POST /video/resize`, en un router nuevo `app/routers/video.py` (prefix `/video`, tag `video`; ahí irán también los endpoints de vídeo de los siguientes ejercicios) y un service nuevo `services/video_resize.py`.

- **Entrada** (`multipart/form-data`): el vídeo, `width` y `height` (enteros, pares, con un mínimo y un máximo razonables; fuera de rango o impar → 422 con la validación de FastAPI).
- **Salida**: un MP4 con exactamente ese tamaño, vídeo H.264 (`libx264`, `yuv420p`) y, si el vídeo de entrada tiene audio, el audio en AAC. Si la proporción pedida no es la del original, el vídeo se deforma: es lo que se pide y está bien, pero déjalo explicado en el docstring.
- **Errores**: archivo vacío o que no es un vídeo → 400; fallo de ffmpeg o del worker → 500 (como en `image.py`).
- **Límites** (punto abierto de `CLAUDE.md`, ya decidido): **no se cambian**. Se mantienen los 20 MB por petición y los 30 s de espera al worker. Para probar con Big Buck Bunny usaré un recorte de 20 s (`media/bbb_20s.mp4`, ~2 MB), que es también el vídeo con el que trabaja el resto del S2. Explícalo en el docstring del router.
- **ffprobe** (el otro punto abierto): en este ejercicio **no hace falta**; no lo resuelvas todavía. Si necesitas comprobar algo del vídeo en los tests, hazlo con ffmpeg.
- **Tests**: `tests/test_video_resize.py` (service) y `tests/test_api_video.py` (endpoint), con vídeos sintéticos cortos (`testsrc` + `sine`), nunca con Big Buck Bunny.
- Añade el endpoint a la tabla de endpoints del `README.md`.
- Nada más: no adelantes otros ejercicios ni toques la P1.

## 3. Verificación

1. `python -m pytest -v` y `flake8 app services tests`: enséñame el resumen.
2. **En local**, con la API arrancada (`uvicorn app.main:app --reload`):
   ```bash
   curl -s -o media/bbb_20s_640x360.mp4 -F "file=@media/bbb_20s.mp4" -F width=640 -F height=360 http://localhost:8000/video/resize
   ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,pix_fmt -of default=nw=1 media/bbb_20s_640x360.mp4
   ```
   Hazlo también con una reducción (por ejemplo 160x90) y con un caso de error (un `width` impar → 422 y un `.txt` → 400).
3. **En Docker** (Docker Desktop está abierto): `docker compose up --build -d`, los mismos `curl` contra el contenedor, `docker compose logs ffmpeg` para ver que el trabajo lo ha hecho el worker, y `docker compose down`. Si Alpine no tuviera `libx264`, para y dímelo antes de cambiar nada.
4. Dime qué captura tengo que hacer de `/docs` y dónde guardarla (`screenshots/s2/ex2_...png`).

## 4. EXPLÍCAMELO TODO (esto es lo más importante)

Como si fueras mi profe:

- Qué es la resolución de un vídeo y qué hace el filtro `scale` (y `setsar`, si lo usas). Qué pasa con la relación de aspecto.
- Cada argumento del comando de ffmpeg que montas, y por qué hay que **recodificar** (no se puede cambiar la resolución con `-c copy`).
- Por qué ancho y alto tienen que ser pares con H.264 y `yuv420p` (enlázalo con el submuestreo de croma 4:2:0).
- Qué hace `libx264` y qué hace el audio (por qué AAC y no copiarlo tal cual).
- Cómo viaja la petición por el router, el service, `run_ffmpeg` y el worker de Docker.
- 2-3 preguntas que me podría hacer el profe, con sus respuestas.

## 5. Git

Commits pequeños con el formato de `CLAUDE.md` (por ejemplo `feat(services): add video resize with ffmpeg`, `feat(api): add POST /video/resize`, `test: ...`, `docs: ...`). No hagas push.

## 6. PROMPTS.md

Debajo de lo del ejercicio 1, añade `## Ejercicio 2 – Resolución` con las mismas secciones que el 1:

- **Prompt**: este prompt entero, literal, en un bloque `~~~~markdown`.
- **Log del agente**: enlace a `agent_logs/ex2_resolution.md` (lo exporto yo).
- **Qué hizo la IA**: resumen corto tuyo.
- **Qué tuve que arreglar a mano**: vacío, lo relleno yo.
- **Cómo lo he verificado**: los comandos de la sección 3 con su output real.

## 7. Si algo no está claro

Pregúntame antes de inventártelo.
~~~~

### Log del agente

[agent_logs/ex2_resolution.md](agent_logs/ex2_resolution.md)

### Qué hizo la IA

- **`services/video_resize.py`**: `check_video` (ffmpeg decodifica 1
  fotograma y lo tira, `-f null -`, para saber si es un vídeo) y
  `resize_video` (`-map 0:v:0 -map 0:a:0? -vf scale=W:H,setsar=1 -c:v
  libx264 -pix_fmt yuv420p -c:a aac`). Las dos pasan por `run_ffmpeg`.
- **`app/routers/video.py`**: `POST /video/resize` (prefix `/video`, tag
  `video`, `limitar_concurrencia`). `width` y `height` con
  `Form(ge=16, le=..., multiple_of=2)`. Vacío → 400; si `check_video` falla
  → 400; si falla el resize, ffmpeg no está o el worker no responde → 500.
  Registrado en `app/main.py`.
- **Tests**: `tests/test_video_resize.py` (13) y `tests/test_api_video.py`
  (22), con vídeos `testsrc` + `sine`. Las funciones de `tests/helpers.py`
  (generar el vídeo, medir el tamaño sacando un fotograma a PNG, mirar si
  tiene audio) usan `run_ffmpeg`, así que los tests del endpoint también
  pasan por el worker en `docker compose run api pytest`.
- **README**: fila nueva en la tabla de endpoints.
- `media/bbb_20s.mp4` no existía: preguntó y, con mi OK, lo hizo con
  `ffmpeg -i media/bbb.mp4 -t 20 -c copy media/bbb_20s.mp4` (2,05 MB).
- Primero puso el máximo en 1920x1080, porque en el Mac tardaba 16 s con
  un solo hilo. En Docker dio **500 por timeout** (el worker tardó 59 s).
  Midió 960x540 (16,6 s) y 1280x720 (26,7 s) y me preguntó; elegí
  **960x540**, y lo cambió en un commit aparte (`fix:`).

### Qué tuve que arreglar a mano

- El recorte `media/bbb_20s.mp4` no estaba hecho (me salté ese paso). El
  agente lo detectó, me preguntó y lo creó con
  `ffmpeg -i media/bbb.mp4 -t 20 -c copy media/bbb_20s.mp4` (2,05 MB).
- Tamaño máximo: el agente midió en Docker (worker con 1 CPU y 30 s de
  espera) que el recorte tardaba 17 s a 960x540, 26,7 s a 1280x720 y 59 s a
  1920x1080 (500 por timeout). Elegí limitar a 960x540: el original es
  320x180, así que escalar más no añade detalle, y 720p dejaba muy poco
  margen. Está en un commit aparte (`fix:`).
- Limitación conocida que no he cambiado (no lo pide el enunciado): una
  imagen PNG/JPG pasaría la comprobación de "es un vídeo" y saldría un MP4
  de un solo fotograma.
- Captura de `/docs` con el endpoint funcionando en Docker:
  `screenshots/s2/ex2_docs_video_resize.png`.

### Cómo lo he verificado

```text
$ python -m pytest -v
357 passed, 1 skipped, cobertura 99.32 %
(app/routers/video.py y services/video_resize.py al 100 %;
 el skip es test_ssim_igual_que_scikit_image, como antes)

$ flake8 app services tests
(sin errores)

$ ffmpeg -i media/bbb.mp4 -t 20 -c copy media/bbb_20s.mp4
-> 2054511 bytes, 320x180, h264 + aac, 20.01 s

# --- En local (uvicorn, ffmpeg del Mac) ---
$ curl -s -o media/bbb_20s_640x360.mp4 -F "file=@media/bbb_20s.mp4" -F width=640 -F height=360 http://localhost:8000/video/resize
HTTP 200, 1459836 bytes, 0.55 s
$ ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,width,height,pix_fmt -of default=nw=1 media/bbb_20s_640x360.mp4
codec_name=h264
width=640
height=360
pix_fmt=yuv420p

$ curl ... -F width=160 -F height=90 ...      -> HTTP 200, 451670 bytes, 0.22 s
$ ffprobe ... media/bbb_20s_160x90.mp4
codec_name=h264
width=160
height=90
pix_fmt=yuv420p
$ ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of default=nw=1 media/bbb_20s_160x90.mp4
codec_name=aac

$ curl ... -F width=641 -F height=360 ...
{"detail":[{"type":"multiple_of","loc":["body","width"],"msg":"Input should be a multiple of 2","input":"641","ctx":{"multiple_of":2}}]}
HTTP 422
$ curl ... -F "file=@no_video.txt" -F width=640 -F height=360 ...
{"detail":"El archivo no es un vídeo válido o está corrupto."}
HTTP 400
$ curl ... -F "file=@media/bbb.mp4" (BBB entero, 62 MB) ...
{"detail": "El archivo es demasiado grande (máximo 20 MB)."}
HTTP 413

# --- En Docker (docker compose up --build -d) ---
$ docker run --rm practice1-ffmpeg -hide_banner -encoders | grep -E " libx264 | aac "
 V....D libx264   libx264 H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10 (codec h264)
 A....D aac       AAC (Advanced Audio Coding)

# Primer intento, con máximo 1920x1080:
$ curl ... -F width=1920 -F height=1080 ...   -> HTTP 500, 30.55 s (timeout)
worker: ... empieza 15:21:59 ... termina 15:22:58 código=0 (la API ya no espera: descartado)
$ curl ... -F width=960 -F height=540 ...     -> HTTP 200, 16.6 s
$ curl ... -F width=1280 -F height=720 ...    -> HTTP 200, 26.7 s
(=> máximo cambiado a 960x540, imágenes reconstruidas)

$ curl ... -F width=640 -F height=360 ...     -> HTTP 200, 1459801 bytes, 7.67 s
$ ffprobe ... media/bbb_20s_640x360.mp4       -> h264, 640, 360, yuv420p
$ curl ... -F width=160 -F height=90 ...      -> HTTP 200, 451846 bytes, 1.72 s
$ ffprobe ... media/bbb_20s_160x90.mp4        -> h264, 160, 90, yuv420p (audio: aac)
$ curl ... -F width=960 -F height=540 ...     -> HTTP 200, 2242078 bytes, 16.96 s
$ ffprobe ... media/bbb_20s_960x540.mp4       -> h264, 960, 540, yuv420p
$ curl ... -F width=641 -F height=360 ...     -> HTTP 422 (multiple_of)
$ curl ... -F width=1280 -F height=720 ...    -> HTTP 422 ("less than or equal to 960" / "540")
$ curl ... -F "file=@no_video.txt" ...        -> HTTP 400 "El archivo no es un vídeo válido o está corrupto."

$ docker compose logs ffmpeg
ffmpeg-1  | 2026-12-21T15:25:21Z [worker] arrancado, vigilando /data/jobs
ffmpeg-1  | 2026-12-21T15:25:23Z [worker] 73f9259e58b14e11a228539a9e25b958 empieza (11 argumentos)
ffmpeg-1  | 2026-12-21T15:25:23Z [worker] 73f9259e58b14e11a228539a9e25b958 termina código=0
ffmpeg-1  | 2026-12-21T15:25:23Z [worker] 9306c428bfbf4cd493d39c7fd1855bb8 empieza (16 argumentos)
ffmpeg-1  | 2026-12-21T15:25:30Z [worker] 9306c428bfbf4cd493d39c7fd1855bb8 termina código=0
ffmpeg-1  | 2026-12-21T15:25:31Z [worker] c3a5ec5142c441c0b1cc1e977897f4ff empieza (11 argumentos)
ffmpeg-1  | 2026-12-21T15:25:31Z [worker] c3a5ec5142c441c0b1cc1e977897f4ff termina código=0
ffmpeg-1  | 2026-12-21T15:25:31Z [worker] 82e65c3a465f4abc8f4cdb558fbd9542 empieza (16 argumentos)
ffmpeg-1  | 2026-12-21T15:25:32Z [worker] 82e65c3a465f4abc8f4cdb558fbd9542 termina código=0
ffmpeg-1  | 2026-12-21T15:25:32Z [worker] db33a1d7cec346d0afedff33efe998f3 empieza (11 argumentos)
ffmpeg-1  | 2026-12-21T15:25:32Z [worker] db33a1d7cec346d0afedff33efe998f3 termina código=0
ffmpeg-1  | 2026-12-21T15:25:33Z [worker] 41ea884f99ab4da98a8789ae010caf03 empieza (16 argumentos)
ffmpeg-1  | 2026-12-21T15:25:49Z [worker] 41ea884f99ab4da98a8789ae010caf03 termina código=0
ffmpeg-1  | 2026-12-21T15:25:49Z [worker] 6a4d22b5b7d449dab3d6f39d3aebdcd5 empieza (11 argumentos)
ffmpeg-1  | 2026-12-21T15:25:49Z [worker] 6a4d22b5b7d449dab3d6f39d3aebdcd5 termina código=183
(11 argumentos = check_video, 16 = resize_video; el código 183 es el .txt.
 Los 422 no llegan al worker.)

$ docker compose run --rm api pytest
330 passed, 28 skipped, cobertura 99 %
(los 28 skips son los tests que necesitan ffmpeg en el contenedor de la
 API, que no lo tiene; los del endpoint se ejecutan a través del worker)

$ docker compose down
```

## Ejercicio 3 – Chroma subsampling

### Prompt

~~~~markdown
# S2 "MPEG-4 Lab" – instrucciones comunes (léelas antes del ejercicio)

Estás trabajando en el repo de Julio (P1 + S2). Lee primero `CLAUDE.md` y síguelo en todo (arquitectura, `run_ffmpeg` + `ffmpeg_work_dir`, convenciones, tests, git, registro). Fíjate también en cómo están hechos los ejercicios 1 y 2 del S2 (`app/routers/video.py`, `services/video_resize.py`, sus tests y sus secciones de `PROMPTS.md`) y sigue el mismo estilo.

**Modo no interactivo.** Te ha lanzado otro agente (el orquestador) con `claude -p`: **no puedes hacer preguntas** y nadie va a contestar. Si algo no está claro, elige la opción más simple que cumpla el enunciado, sigue adelante y apunta la decisión en la sección *Decisiones* de `PROMPTS.md` (ver abajo). Si algo es imposible (por ejemplo, a FFmpeg le falta un códec), no lo escondas: hazlo lo mejor posible y explícalo.

**Reglas fijas:**

- Rama `Julio-Caballero`. **No hagas push, no cambies de rama, no toques `main`** ni las ramas `ex1-*`.
- Vídeos: `media/bbb.mp4` (Big Buck Bunny completo, 320x180, 24 fps, H.264 Constrained Baseline + AAC estéreo, 62 MB, ~10 min) y `media/bbb_20s.mp4` (sus 20 primeros segundos, 2 MB). **Nunca se suben**; todo lo que generes para probar va en `media/` (está ignorada). Los tests usan vídeos sintéticos (`testsrc`, `sine`), nunca BBB.
- Límites actuales: 20 MB por petición (`MAX_UPLOAD_BYTES`), 30 s de espera al worker (`FFMPEG_TIMEOUT`), worker con 1 CPU. No los cambies salvo que el ejercicio lo diga.
- No adelantes otros ejercicios ni toques la P1 salvo lo que pida el ejercicio.
- Commits pequeños con el formato de `CLAUDE.md`, añadiendo los archivos por su nombre (nunca `git add -A`, nunca `.coverage`).

**Verificación obligatoria** (pon los comandos y su output real en *Cómo lo he verificado*):

1. `python -m pytest -v` (resumen) y `flake8 app services tests`.
2. En local: `uvicorn app.main:app --port 8000` en segundo plano, `curl` reales con `media/bbb_20s.mp4` (o lo que pida el ejercicio) y al menos un caso de error. **Para uvicorn al acabar** (Docker usa el mismo puerto).
3. En Docker (Docker Desktop está abierto): `docker compose up --build -d`, los mismos `curl`, `docker compose logs ffmpeg | tail` para ver que lo ha hecho el worker, y `docker compose down`.
4. Si el resultado es un vídeo o una imagen, **míralo tú**: extrae uno o varios fotogramas a PNG con ffmpeg (en `media/`) y ábrelos con la herramienta Read para comprobar que se ve lo que tiene que verse.

**Documentación:**

- `S2_RESULTS.md` (en la raíz; créalo si no existe, con un título `# S2 – MPEG-4 Lab: resultados`): añade una sección `## Ejercicio N – <nombre>` con lo que pide el *Deliver* del enunciado (tablas, JSON de ejemplo, salidas de ffprobe, rutas de capturas…).
- Capturas o fotogramas que sirvan de prueba: `screenshots/s2/exN_<nombre>.png` (PNG pequeños, sí se suben).
- `PROMPTS.md`: al final, `## Ejercicio N – <nombre>` con estas subsecciones, en este orden:
  - `### Prompt` → escribe **solo** la línea `<!-- PROMPT_EXN -->` (con el número del ejercicio). El orquestador la sustituye por el prompt literal.
  - `### Log del agente` → enlace a `agent_logs/exN_<nombre>.md` (lo genera el orquestador; usa el nombre que te indica el ejercicio).
  - `### Qué hizo la IA` → resumen corto tuyo.
  - `### Decisiones` → las que has tomado tú sin poder preguntar, con el porqué.
  - `### Qué tuve que arreglar a mano` → **vacío** (lo escribe Julio).
  - `### Cómo lo he verificado` → comandos con su output real.

**Al terminar**, tu último mensaje tiene que tener: (1) resumen de lo hecho y de los commits, (2) problemas o dudas que quedan, y (3) **EXPLÍCAMELO TODO**: explicación como profe de los conceptos del ejercicio (qué es, cada argumento de FFmpeg, por qué), enlazada con la teoría de codificación de vídeo, y 2-3 preguntas que le podría hacer el profe a Julio, con respuesta. Julio la estudiará desde el log.

---
# Ejercicio 3 – Chroma subsampling de un vídeo

> **Chroma subsampling.** Create an endpoint to change the chroma subsampling of a video. Compare file sizes: 4:4:4 vs 4:2:2 vs 4:2:0.
> Deliver: endpoint + prompt + size comparison

## Qué quiero

- `POST /video/chroma` en `app/routers/video.py`, service nuevo `services/video_chroma.py`. Entrada: el vídeo y `mode`, reutilizando el enum `ChromaMode` de `app/schemas.py` (`4:4:4`, `4:2:2`, `4:2:0`). Salida: MP4 con vídeo H.264 (`libx264`) en `yuv444p` / `yuv422p` / `yuv420p` y el audio en AAC si hay. **Mismo encoder y mismos ajustes en los tres modos** (solo cambia `-pix_fmt`), para que la comparación sea justa. Errores como en `/video/resize` (400 / 422 / 500).
- Nota: `yuv444p` y `yuv422p` usan los perfiles High 4:4:4 Predictive y High 4:2:2 de H.264; muchos navegadores no los reproducen. Es normal; explícalo.
- **Comparación de tamaños** (en `S2_RESULTS.md`, sección Ejercicio 3), con `media/bbb_20s.mp4`:
  1. Tamaño del MP4 que devuelve el endpoint en cada modo (y su bitrate).
  2. Tamaño de 1 segundo de vídeo **sin comprimir** en cada formato (`-f rawvideo -pix_fmt ...`), y bytes por píxel teóricos (3 / 2 / 1,5).
  3. Una tabla con las dos cosas y un comentario breve: por qué los crudos van 3 : 2 : 1,5 y por qué en H.264 la diferencia es mucho menor (y por qué el 4:4:4 de BBB no recupera color: el original ya era 4:2:0).
  4. Comprueba con `ffprobe` el `pix_fmt` y el `profile` de cada salida.
- Prueba visual: guarda en `screenshots/s2/ex3_chroma_<modo>.png` un fotograma de cada salida (el mismo instante), y míralos.
- Tests del service y del endpoint, como en el ex2.

Log: `agent_logs/ex3_chroma.md`.
~~~~

### Log del agente

[agent_logs/ex3_chroma.md](agent_logs/ex3_chroma.md)

### Qué hizo la IA

- **`services/video_chroma.py`**: `change_video_chroma(entrada, salida,
  mode)` con `-map 0:v:0 -map 0:a:0? -c:v libx264 -preset medium -crf 23
  -pix_fmt <yuv444p|yuv422p|yuv420p> -c:a aac`. Reutiliza la tabla
  `PIX_FMTS` de `services/chroma.py` (P1, `/image/chroma`); un modo raro da
  `ValueError` sin llamar a ffmpeg. Pasa por `run_ffmpeg`.
- **`app/routers/video.py`**: `POST /video/chroma` con `mode` del enum
  `ChromaMode` (otro valor → 422). Sacó el flujo común del ex2 (leer →
  vacío 400 → `check_video` 400 → procesar → 500) a `_procesar_video`, y
  `_error_500` recibe ahora qué estaba haciendo ffmpeg para el mensaje.
  `/video/resize` se comporta igual (sus tests pasan sin cambios).
- **Tests**: `tests/test_video_chroma.py` (15) y
  `tests/test_api_video_chroma.py` (19). Helper nuevo en
  `tests/helpers.py`: `bytes_por_pixel` (saca 1 fotograma en crudo con
  `-f rawvideo` y divide por ancho x alto: 3 / 2 / 1,5), que sirve para
  saber el croma sin ffprobe y funciona también con el worker.
- **README**: fila nueva en la tabla de endpoints.
- **`S2_RESULTS.md`** (nuevo): tamaños y bitrates de las tres salidas,
  ffprobe (pix_fmt y profile), tamaño de 1 s en crudo, tabla resumen,
  experimento con `chroma_qp_offset`, PSNR por plano y comentario.
- **Capturas**: `screenshots/s2/ex3_chroma_{444,422,420}.png` (t = 10 s).

### Decisiones

- **"Mismos ajustes" = mismo comando.** Se ponen a mano `-preset medium
  -crf 23` (los valores por defecto de libx264) para que se vea que son
  iguales en los tres modos. Calidad constante (CRF) y no bitrate fijo:
  con un bitrate fijo los tres MP4 pesarían lo mismo y no habría nada que
  comparar.
- **No se corrige el `chroma_qp_offset`.** Al medir, el 4:4:4 salía MÁS
  pequeño que el 4:2:0. La causa: libx264 suma +6 al QP del croma en
  4:4:4 (offset +4 frente a −2 en 4:2:0/4:2:2, leído de las opciones que
  x264 guarda en el stream). El enunciado pide que solo cambie
  `-pix_fmt`, así que el endpoint lo deja así, y en `S2_RESULTS.md` hay un
  experimento aparte (fuera de la API) igualando el offset (−6 en 4:4:4):
  entonces sale 1,21 : 1,11 : 1.
- **Reutilizar `PIX_FMTS`** de `services/chroma.py` en vez de repetir la
  tabla: es la misma correspondencia modo → pix_fmt que en la P1.
- **Refactor del router del ex2** (`_procesar_video`): los dos endpoints
  tenían el mismo flujo de 30 líneas. Va en el mismo commit que el
  endpoint (`feat(api)`), explicado en el mensaje.
- **Tamaños impares**: en 4:2:0 (alto o ancho impar) y 4:2:2 (ancho impar)
  libx264 no puede codificar y la API da **500** ("ffmpeg falló al cambiar
  el submuestreo de croma"). No se recorta ni se escala para no cambiar
  nada más que el croma, y saber el tamaño antes exigiría ffprobe (punto
  abierto). Hay un test que lo documenta (`test_real_tamano_impar`).
- **Límites**: no se tocan. Con `bbb_20s.mp4` (320x180) el worker tarda
  ~3–4 s por modo, muy lejos de los 30 s.
- **Test de tamaños**: solo se comprueba que 4:2:0 es el más pequeño; el
  orden 4:4:4 vs 4:2:2 no es fijo (ver la decisión del offset).

### Revisión del orquestador

He revisado el trabajo del agente trabajador sin fiarme de su resumen:

- **Commits** (`git log 0af06f9..HEAD`): 6 commits pequeños en `Julio-Caballero` con el formato de `CLAUDE.md` (`feat(services)`, `feat(api)`, `test`, `docs` ×3). Correcto.
- **Git**: `git status` limpio salvo `.coverage`; `git ls-files | grep -iE '\.(mp4|...|yuv)$'` solo da los cuatro `.yuv` de `s1/`. No se ha subido ningún vídeo.
- **Tests y estilo**: `python -m pytest -q` → `391 passed, 1 skipped`, cobertura 99,34 %; `flake8 app services tests` sin errores.
- **Docker con BBB**: `docker compose up --build -d` y `curl -F file=@media/bbb_20s.mp4 -F mode=...  localhost:8000/video/chroma`:
  - `4:4:4` → `200`, 761 439 B, `ffprobe`: `h264, High 4:4:4 Predictive, 320x180, yuv444p`.
  - `4:2:0` → `200`, 773 134 B, `ffprobe`: `h264, High, 320x180, yuv420p`.
  - `docker compose logs ffmpeg` muestra los trabajos del worker con `código=0`. Después, `docker compose down`.
- **Prueba visual**: he extraído el fotograma de t = 12 s de la salida 4:4:4 y lo he mirado: se ve BBB normal, con colores correctos.
- **Documentación**: `S2_RESULTS.md` tiene la sección del Ejercicio 3 (tamaños, ffprobe, crudos, tabla, comentario, capturas). `PROMPTS.md` tiene las subsecciones en el orden pedido, con *Qué tuve que arreglar a mano* vacío.

**Qué le he devuelto:** nada; no ha hecho falta ninguna ronda de corrección.

**Pendiente o dudoso (para Julio):**

- El 4:4:4 sale **más pequeño** que el 4:2:0 en H.264. El trabajador lo explica por el offset de QP de croma que libx264 aplica en 4:4:4 (`chroma_qp_offset`); conviene que lo entiendas bien porque contradice la intuición y el profe puede preguntarlo.
- El trabajador ha refactorizado `/video/resize` (ex2) para compartir el flujo en una función `_procesar_video`. Los tests del ex2 siguen pasando, pero es un cambio en código de un ejercicio anterior que no pedía el enunciado.
- `docker compose run --rm api pytest` da 34 tests saltados (los que llaman a ffmpeg directamente desde el contenedor de la API, que no lo tiene). Es lo esperado.

### Qué tuve que arreglar a mano

- No tuve que tocar código: los tests y la prueba en Docker con `media/bbb_20s.mp4` salieron bien a la primera.
- Hay un resultado que no esperaba: el 4:4:4 ocupa menos que el 4:2:0 (761 439 B frente a 773 134 B). Lo he revisado y no es un fallo del endpoint. Según la explicación del agente, libx264 cuantiza el croma de otra forma en 4:4:4 (offset de QP de croma), así que lo comprime más.
- El agente refactorizó `/video/resize` (ex2) en una función común, `_procesar_video`, para no repetir código. El enunciado no lo pedía, pero lo dejo: los tests del ex2 siguen pasando.
- `docker compose run --rm api pytest` salta 34 tests, los que llaman a ffmpeg directamente desde el contenedor de la API, que no lo tiene. Es lo esperado.

### Cómo lo he verificado

```text
$ python -m pytest -v
391 passed, 1 skipped, cobertura 99.34 %
(services/video_chroma.py al 100 %; el skip es test_ssim_igual_que_scikit_image)

$ flake8 app services tests
(sin errores)

# --- En local (uvicorn, ffmpeg del Mac) ---
$ curl -s -o media/bbb_20s_chroma_444.mp4 -F "file=@media/bbb_20s.mp4" -F "mode=4:4:4" http://localhost:8000/video/chroma
4:4:4 -> HTTP 200, 757895 bytes, 0.329754 s
4:2:2 -> HTTP 200, 821427 bytes, 0.285806 s
4:2:0 -> HTTP 200, 772912 bytes, 0.262409 s

$ ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,profile,pix_fmt,width,height,bit_rate -show_entries format=duration,bit_rate -of default=nw=1 media/bbb_20s_chroma_444.mp4
codec_name=h264
profile=High 4:4:4 Predictive
width=320
height=180
pix_fmt=yuv444p
bit_rate=169208
duration=20.010667
bit_rate=302996
(422: profile=High 4:2:2, pix_fmt=yuv422p, vídeo 194620 b/s, total 328395 b/s)
(420: profile=High, pix_fmt=yuv420p, vídeo 175214 b/s, total 308999 b/s)
(audio en los tres: codec_name=aac, bit_rate=128098)

$ strings media/bbb_20s_chroma_444.mp4 | grep -o "chroma_qp_offset=[-0-9]*"
chroma_qp_offset=4        (422 y 420: chroma_qp_offset=-2)

$ ffmpeg -v error -y -i media/bbb_20s.mp4 -t 1 -f rawvideo -pix_fmt yuv444p media/raw_1s_yuv444p.yuv
yuv444p 1s crudo: 4147200 bytes
yuv422p 1s crudo: 2764800 bytes
yuv420p 1s crudo: 2073600 bytes

$ curl ... -F "mode=4:1:1" ...
{"detail":[{"type":"enum","loc":["body","mode"],"msg":"Input should be '4:4:4', '4:2:2' or '4:2:0'","input":"4:1:1","ctx":{"expected":"'4:4:4', '4:2:2' or '4:2:0'"}}]}
HTTP 422
$ curl ... -F "file=@media/no_video.txt" -F "mode=4:2:0" ...
{"detail":"El archivo no es un vídeo válido o está corrupto."}
HTTP 400
$ curl ... -F "file=@media/bbb.mp4" (62 MB) -F "mode=4:2:0" ...
{"detail": "El archivo es demasiado grande (máximo 20 MB)."}
HTTP 413

$ ffmpeg -v error -y -ss 10 -i media/bbb_20s_chroma_444.mp4 -frames:v 1 screenshots/s2/ex3_chroma_444.png
(igual para 422 y 420; abiertas con Read: las tres iguales, prado y árboles
 sin manchas de color)

# --- En Docker (docker compose up --build -d) ---
4:4:4 -> HTTP 200, 761439 bytes, 3.746368 s
4:2:2 -> HTTP 200, 821649 bytes, 3.517158 s
4:2:0 -> HTTP 200, 773134 bytes, 2.821293 s
444: High 4:4:4 Predictive,320,180,yuv444p audio=aac
422: High 4:2:2,320,180,yuv422p audio=aac
420: High,320,180,yuv420p audio=aac
$ curl ... -F "mode=4:1:1" ...                 -> HTTP 422 (enum)
$ curl ... -F "file=@media/no_video.txt" ...   -> HTTP 400 "El archivo no es un vídeo válido o está corrupto."

$ docker compose logs ffmpeg | tail -9
ffmpeg-1  | 2026-12-21T15:59:08Z [worker] 7a310688f30e447fb602c2483cd48b86 termina código=0
ffmpeg-1  | 2026-12-21T15:59:08Z [worker] 69787f0bf91b4d588e505c081a3bf209 empieza (18 argumentos)
ffmpeg-1  | 2026-12-21T15:59:11Z [worker] 69787f0bf91b4d588e505c081a3bf209 termina código=0
ffmpeg-1  | 2026-12-21T15:59:11Z [worker] 013ba5551f024f4d972113e763b7dba5 empieza (11 argumentos)
ffmpeg-1  | 2026-12-21T15:59:11Z [worker] 013ba5551f024f4d972113e763b7dba5 termina código=0
ffmpeg-1  | 2026-12-21T15:59:12Z [worker] beac9062a6b848628c2d6fff92fd6817 empieza (18 argumentos)
ffmpeg-1  | 2026-12-21T15:59:14Z [worker] beac9062a6b848628c2d6fff92fd6817 termina código=0
ffmpeg-1  | 2026-12-21T15:59:14Z [worker] 9584e6bf838e4dbe9def1e8afd070548 empieza (11 argumentos)
ffmpeg-1  | 2026-12-21T15:59:14Z [worker] 9584e6bf838e4dbe9def1e8afd070548 termina código=183
(11 argumentos = check_video, 18 = change_video_chroma; el 183 es el .txt.
 El 422 no llega al worker.)

$ docker compose run --rm api pytest
358 passed, 34 skipped, cobertura 99.34 %
(skips: los tests que llaman a ffmpeg directamente en el contenedor de la
 API, que no lo tiene; los del endpoint van por el worker)

$ docker compose down
```

## Ejercicio 4 – Información de un vídeo

### Prompt

~~~~markdown
# S2 "MPEG-4 Lab" – instrucciones comunes (léelas antes del ejercicio)

Estás trabajando en el repo de Julio (P1 + S2). Lee primero `CLAUDE.md` y síguelo en todo (arquitectura, `run_ffmpeg` + `ffmpeg_work_dir`, convenciones, tests, git, registro). Fíjate también en cómo están hechos los ejercicios 1 y 2 del S2 (`app/routers/video.py`, `services/video_resize.py`, sus tests y sus secciones de `PROMPTS.md`) y sigue el mismo estilo.

**Modo no interactivo.** Te ha lanzado otro agente (el orquestador) con `claude -p`: **no puedes hacer preguntas** y nadie va a contestar. Si algo no está claro, elige la opción más simple que cumpla el enunciado, sigue adelante y apunta la decisión en la sección *Decisiones* de `PROMPTS.md` (ver abajo). Si algo es imposible (por ejemplo, a FFmpeg le falta un códec), no lo escondas: hazlo lo mejor posible y explícalo.

**Reglas fijas:**

- Rama `Julio-Caballero`. **No hagas push, no cambies de rama, no toques `main`** ni las ramas `ex1-*`.
- Vídeos: `media/bbb.mp4` (Big Buck Bunny completo, 320x180, 24 fps, H.264 Constrained Baseline + AAC estéreo, 62 MB, ~10 min) y `media/bbb_20s.mp4` (sus 20 primeros segundos, 2 MB). **Nunca se suben**; todo lo que generes para probar va en `media/` (está ignorada). Los tests usan vídeos sintéticos (`testsrc`, `sine`), nunca BBB.
- Límites actuales: 20 MB por petición (`MAX_UPLOAD_BYTES`), 30 s de espera al worker (`FFMPEG_TIMEOUT`), worker con 1 CPU. No los cambies salvo que el ejercicio lo diga.
- No adelantes otros ejercicios ni toques la P1 salvo lo que pida el ejercicio.
- Commits pequeños con el formato de `CLAUDE.md`, añadiendo los archivos por su nombre (nunca `git add -A`, nunca `.coverage`).

**Verificación obligatoria** (pon los comandos y su output real en *Cómo lo he verificado*):

1. `python -m pytest -v` (resumen) y `flake8 app services tests`.
2. En local: `uvicorn app.main:app --port 8000` en segundo plano, `curl` reales con `media/bbb_20s.mp4` (o lo que pida el ejercicio) y al menos un caso de error. **Para uvicorn al acabar** (Docker usa el mismo puerto).
3. En Docker (Docker Desktop está abierto): `docker compose up --build -d`, los mismos `curl`, `docker compose logs ffmpeg | tail` para ver que lo ha hecho el worker, y `docker compose down`.
4. Si el resultado es un vídeo o una imagen, **míralo tú**: extrae uno o varios fotogramas a PNG con ffmpeg (en `media/`) y ábrelos con la herramienta Read para comprobar que se ve lo que tiene que verse.

**Documentación:**

- `S2_RESULTS.md` (en la raíz; créalo si no existe, con un título `# S2 – MPEG-4 Lab: resultados`): añade una sección `## Ejercicio N – <nombre>` con lo que pide el *Deliver* del enunciado (tablas, JSON de ejemplo, salidas de ffprobe, rutas de capturas…).
- Capturas o fotogramas que sirvan de prueba: `screenshots/s2/exN_<nombre>.png` (PNG pequeños, sí se suben).
- `PROMPTS.md`: al final, `## Ejercicio N – <nombre>` con estas subsecciones, en este orden:
  - `### Prompt` → escribe **solo** la línea `<!-- PROMPT_EXN -->` (con el número del ejercicio). El orquestador la sustituye por el prompt literal.
  - `### Log del agente` → enlace a `agent_logs/exN_<nombre>.md` (lo genera el orquestador; usa el nombre que te indica el ejercicio).
  - `### Qué hizo la IA` → resumen corto tuyo.
  - `### Decisiones` → las que has tomado tú sin poder preguntar, con el porqué.
  - `### Qué tuve que arreglar a mano` → **vacío** (lo escribe Julio).
  - `### Cómo lo he verificado` → comandos con su output real.

**Al terminar**, tu último mensaje tiene que tener: (1) resumen de lo hecho y de los commits, (2) problemas o dudas que quedan, y (3) **EXPLÍCAMELO TODO**: explicación como profe de los conceptos del ejercicio (qué es, cada argumento de FFmpeg, por qué), enlazada con la teoría de codificación de vídeo, y 2-3 preguntas que le podría hacer el profe a Julio, con respuesta. Julio la estudiará desde el log.

---
# Ejercicio 4 – Información de un vídeo (y resolver ffprobe)

> **Video info.** Create an endpoint that reads a video and returns at least 5 relevant data. Use ffprobe with JSON output: codec, profile/level, bitrate, fps, pix_fmt, duration…
> Deliver: endpoint + an example JSON response

## Primero: el punto abierto de `ffprobe` (decidido)

La imagen de la API no tiene ffprobe y el worker solo ejecuta `ffmpeg`. Solución decidida:

- En `services/ffmpeg_runner.py`, nueva función `run_ffprobe(args, *, context="") -> str` que devuelve el **stdout** de ffprobe. Mismas validaciones que `run_ffmpeg` (lista de `str`, sin saltos de línea).
  - Modo `local`: `subprocess.run(["ffprobe", *args], capture_output=True, text=True)`.
  - Modo `volume`: mismo protocolo de cola, pero el archivo de trabajo indica el programa. Diseño: el worker acepta `<id>.job` (ffmpeg, como ahora) y `<id>.probe` (ffprobe); para `.probe` guarda el stdout en `<id>.out` (temporal + `mv`) **antes** de dejar `<id>.done`. El worker solo puede ejecutar esos dos programas (lista blanca, nada configurable desde el archivo). La API lee `<id>.out` y lo borra con los demás en la limpieza.
- Comprueba que el `ffmpeg` de Alpine trae `ffprobe` (`docker compose run --rm --entrypoint ffprobe ffmpeg -version`); si no, añade lo necesario al `ffmpeg/Dockerfile`.
- Tests para `run_ffprobe` en los dos modos (mira `tests/test_ffmpeg_runner.py`: simula el worker igual que allí) y actualiza `CLAUDE.md`: el punto abierto de ffprobe queda resuelto (explica cómo se usa `run_ffprobe`). Commits separados para el runner, el worker y la doc.

## Después: el endpoint

- `POST /video/info` en `app/routers/video.py`, service `services/video_info.py`, con `ffprobe -v error -print_format json -show_format -show_streams`.
- Respuesta JSON con `response_model` (modelos en `app/schemas.py`), por ejemplo: contenedor (`format_name`), duración, tamaño, bitrate total, número de pistas; para el vídeo: codec, profile, level, ancho, alto, fps (como número, calculado desde `avg_frame_rate`), `pix_fmt`, bitrate, número de fotogramas; para el audio (si hay): codec, sample rate, canales, layout, bitrate. Campos que ffprobe no dé → `null`.
- Archivo vacío o que ffprobe no puede leer → 400. Fallo del worker → 500.
- Tests del service (con salida de ffprobe simulada y con un vídeo sintético real) y del endpoint.
- `S2_RESULTS.md`, Ejercicio 4: la respuesta JSON real con `media/bbb_20s.mp4` y una línea explicando cada campo (qué es el profile/level de H.264, `pix_fmt`, etc.).

Log: `agent_logs/ex4_info.md`.
~~~~

### Log del agente

[agent_logs/ex4_info.md](agent_logs/ex4_info.md)

### Qué hizo la IA

- **`run_ffprobe`** en `services/ffmpeg_runner.py`: ejecuta `ffprobe` y
  devuelve su stdout, con las mismas validaciones y errores que
  `run_ffmpeg` (el mensaje dice `ffprobe falló`). `run_ffmpeg` y
  `run_ffprobe` comparten ahora `_ejecutar` / `_run_local` / `_run_volume`
  con el programa como parámetro. En `volume` el trabajo se llama
  `<id>.probe` y la API lee `<id>.out` (y lo borra en la limpieza).
- **`ffmpeg/worker.sh`**: acepta `*.job` (ffmpeg) y `*.probe` (ffprobe),
  con un `case` como lista blanca. Para `.probe` el stdout va a
  `<id>.out.tmp` en la cola y se mueve a `<id>.out` **antes** del `.done`.
  El log dice qué programa ejecuta (`empieza ffprobe (7 argumentos)`).
- **Dockerfile de FFmpeg**: sin cambios; el paquete `ffmpeg` de Alpine ya
  trae `/usr/bin/ffprobe` (`ffmpeg-8.1.4-r0`).
- **`CLAUDE.md`**: el punto abierto de ffprobe pasa a "resuelto", con un
  ejemplo de uso de `run_ffprobe`.
- **`services/video_info.py`**: `probe` (ffprobe con `-v error
  -print_format json -show_format -show_streams` → dict), `summarize`
  (función pura: JSON de ffprobe → resumen, textos a int/float, lo que
  falte → `None`, fps desde `avg_frame_rate` con `Fraction`) y
  `get_video_info`. `SinPistaDeVideoError` si no hay vídeo.
- **`POST /video/info`** en `app/routers/video.py` con
  `response_model=VideoInfoOut` (modelos nuevos en `app/schemas.py`:
  `ContainerInfoOut`, `VideoStreamInfoOut`, `AudioStreamInfoOut`).
- **Tests**: 10 nuevos en `tests/test_ffmpeg_runner.py` (el worker falso
  entiende `.probe`), `tests/test_video_info.py` (23) y
  `tests/test_api_video_info.py` (12).
- **Docs**: fila en el README, nota en `docker-compose.yml`, sección del
  ex4 en `S2_RESULTS.md` con el JSON real y la explicación de cada campo.

### Decisiones

- **El programa lo elige la extensión, no el contenido.** `.job` → ffmpeg
  y `.probe` → ffprobe, como pedía el diseño. Así el formato del archivo
  de trabajo no cambia (sigue siendo un argumento por línea) y un
  trabajo no puede pedir otro programa.
- **`.out` se escribe en la cola, no en `/tmp`.** `mv` solo es atómico
  dentro del mismo sistema de archivos, y `/tmp` del worker es un tmpfs
  distinto del volumen. El stderr sí sigue en `/tmp` como antes.
- **Un fallo de ffprobe es un `FFmpegError`** (no una clase nueva): los
  routers ya saben qué hacer con él y el mensaje dice `ffprobe falló`.
  El 500 por `FileNotFoundError` de `/video/*` dice ahora "ffmpeg/ffprobe
  no está instalado".
- **`/video/info` no llama a `check_video`**: si ffprobe no puede leer el
  archivo ya es un 400, y así es una sola llamada al worker en vez de dos.
- **Archivo sin pista de vídeo (WAV, MP3) → 400** "no tiene ninguna pista
  de vídeo": el endpoint es de vídeo, y sin pista de vídeo no hay codec,
  fps, etc. que devolver. Si hay varias pistas de vídeo o de audio, se
  describe solo la primera de cada tipo.
- **`level` tal cual lo da ffprobe** (en H.264, nivel x10: `13` = 1.3), y
  `-99` (desconocido) → `null`. No se convierte a "1.3" porque la
  codificación del nivel cambia de un códec a otro (en HEVC es x30).
- **fps desde `avg_frame_rate`** (como pide el ejercicio), redondeado a 3
  decimales (23.976); `"0/0"` → `null`.
- **Campos extra pequeños**: `format_long_name` y `codec_long_name`, que
  ayudan a leer el JSON. No se ha añadido nada más.
- **JSON inválido de ffprobe**: no se trata aparte (no debería pasar con
  `-print_format json`); acabaría en un 500 genérico.
- **Límites**: no se tocan. ffprobe solo lee las cabeceras: tarda ~0,05 s
  en local y ~0,25 s por el worker con `bbb_20s.mp4`.
- **Sin captura**: la salida es un JSON, no una imagen; el JSON real está
  en `S2_RESULTS.md`.

### Revisión del orquestador

He revisado el trabajo del agente trabajador sin fiarme de su resumen:

- **Commits**: 10 commits pequeños y separados como pedía el enunciado: runner (`feat(services): add run_ffprobe to the ffmpeg runner`), worker (`feat(ffmpeg): run ffprobe jobs in the worker`), doc (`docs: document run_ffprobe in CLAUDE.md`), y después service, endpoint, tests, README, resultados y `PROMPTS.md`.
- **Git**: limpio salvo `.coverage`; ningún vídeo ni audio en git.
- **Tests y estilo**: `python -m pytest -q` → `436 passed, 1 skipped`; `flake8 app services tests` sin errores.
- **Docker con BBB**: `docker compose up --build -d` y `curl -F file=@media/bbb_20s.mp4 localhost:8000/video/info` → `200` con `h264`, `Constrained Baseline`, `level 13`, 320x180, `fps 24.0`, `yuv420p`, 480 fotogramas, y audio `aac` 48000 Hz estéreo. Un archivo de texto → `400` (`El archivo no es un vídeo válido o está corrupto.`). En `docker compose logs ffmpeg` se ven los trabajos `empieza ffprobe (7 argumentos)`: lo ejecuta el worker por la vía nueva `.probe`. Después, `docker compose down`.
- **CLAUDE.md**: el punto abierto de ffprobe queda como resuelto, con un ejemplo de `run_ffprobe`.
- **Documentación**: `S2_RESULTS.md` tiene el JSON real y la explicación de cada campo; `PROMPTS.md` tiene las subsecciones en orden, con *Qué tuve que arreglar a mano* vacío.

**Qué le he devuelto:** nada; no ha hecho falta ninguna ronda de corrección.

**Pendiente o dudoso (para Julio):**

- El trabajador ha cambiado el texto del 500 de **todos** los endpoints `/video/*` cuando falta el programa ("ffmpeg/ffprobe no está instalado…"). Toca un poco el ex2 y el ex3.
- Un archivo sin pista de vídeo (p. ej. un WAV) da 400; el enunciado no lo decía (está en *Decisiones*).
- `level` se devuelve como el entero de ffprobe (`13` = nivel 1.3), no como texto.
- Error mío (orquestador) al cerrar el ex3: la revisión del ex3 se insertó primero en la sección del ejercicio 3 de la P1; lo corregí en un commit aparte (`docs: move ex3 orchestrator review to the S2 section`).

### Qué tuve que arreglar a mano

- Nada en el código. Se separaron bien los cambios en el runner, en el worker (trabajos `.probe`) y en el endpoint.
- El agente cambió el texto del error 500 de todos los endpoints `/video/*` para cuando falta ffmpeg o ffprobe. Afecta un poco al ex2 y al ex3, pero lo dejo porque el mensaje queda más claro.
- Un archivo sin pista de vídeo (por ejemplo, un WAV) da 400. No lo decía el enunciado, pero me parece correcto: `/video/info` describe un vídeo.
- `level` sale como el entero que da ffprobe (`13` = nivel 1.3). Lo dejo así y lo explico en `S2_RESULTS.md`.

### Cómo lo he verificado

```text
$ docker compose run --rm --entrypoint ffprobe ffmpeg -version
ffprobe version 8.1.4 Copyright (c) 2007-2026 the FFmpeg developers
built with gcc 15.2.0 (Alpine 15.2.0)
$ docker compose run --rm --entrypoint sh ffmpeg -c 'which ffprobe; apk info -W /usr/bin/ffprobe'
/usr/bin/ffprobe
/usr/bin/ffprobe is owned by ffmpeg-8.1.4-r0

# Worker real en el Mac contra una cola temporal (FFMPEG_JOBS_DIR=$T/jobs
# sh ffmpeg/worker.sh) y run_ffprobe/run_ffmpeg con FFMPEG_MODE=volume:
OK probe: mov,mp4,m4a,3gp,3g2,mj2 ['h264', 'aac']
ERR probe: ffprobe falló (código 1):
OK ffmpeg
[worker] d5a2ed7c... empieza ffprobe (7 argumentos)
[worker] d5a2ed7c... termina código=0
[worker] a313fce6... empieza ffprobe (4 argumentos)
[worker] a313fce6... termina código=1
[worker] 92e7ae26... empieza ffmpeg (11 argumentos)
[worker] 92e7ae26... termina código=0
(la cola queda vacía)

$ python -m pytest -v
services/ffmpeg_runner.py     125      2    98%   413-415
services/video_info.py         54      0   100%
TOTAL                         870      5    99%
Required test coverage of 70% reached. Total coverage: 99.43%
436 passed, 1 skipped in 8.82s

$ flake8 app services tests
(sin errores)

# --- En local (uvicorn, ffmpeg/ffprobe del Mac) ---
$ curl -s -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/info
{"container":{"format_name":"mov,mp4,m4a,3gp,3g2,mj2","format_long_name":"QuickTime / MOV","duration_s":20.011,"size_bytes":2054511,"bit_rate":821366,"nb_streams":2},"video":{"codec_name":"h264","codec_long_name":"H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10","profile":"Constrained Baseline","level":13,"width":320,"height":180,"fps":24.0,"pix_fmt":"yuv420p","bit_rate":656143,"nb_frames":480},"audio":{"codec_name":"aac","sample_rate":48000,"channels":2,"channel_layout":"stereo","bit_rate":160874}}
HTTP 200, 0.056009 s
$ curl -s -F "file=@media/no_video.txt" http://localhost:8000/video/info
{"detail":"El archivo no es un vídeo válido o está corrupto."}
HTTP 400
$ curl -s -F "file=@media/vacio.mp4" http://localhost:8000/video/info
{"detail":"El archivo está vacío."}
HTTP 400
$ curl -s -F "file=@media/solo_audio.wav" http://localhost:8000/video/info
{"detail":"El archivo no tiene ninguna pista de vídeo."}
HTTP 400
$ curl -s -F "file=@media/bbb.mp4" http://localhost:8000/video/info
{"detail": "El archivo es demasiado grande (máximo 20 MB)."}
HTTP 413
$ curl -s -X POST http://localhost:8000/video/info
{"detail":[{"type":"missing","loc":["body","file"],"msg":"Field required","input":null}]}
HTTP 422

# --- En Docker (docker compose up --build -d) ---
$ curl -s -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/info
(el mismo JSON que en local)
HTTP 200, 0.254645 s
$ curl -s -F "file=@media/bbb_20s_chroma_444.mp4" http://localhost:8000/video/info
{... "profile":"High 4:4:4 Predictive","level":12, ... "pix_fmt":"yuv444p","bit_rate":169208,"nb_frames":480}, ...}
HTTP 200
no_video.txt -> 400, vacio.mp4 -> 400, solo_audio.wav -> 400 (sin pista de vídeo), bbb.mp4 -> 413

$ docker compose logs ffmpeg | tail -8
ffmpeg-1  | 2026-12-21T16:09:11Z [worker] 03deb9cf73f74f37ad60f2f3eea14f8b empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T16:09:11Z [worker] 03deb9cf73f74f37ad60f2f3eea14f8b termina código=0
ffmpeg-1  | 2026-12-21T16:09:11Z [worker] 6fbe8be1a4ac4677aea4db9ee7135b63 empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T16:09:11Z [worker] 6fbe8be1a4ac4677aea4db9ee7135b63 termina código=0
ffmpeg-1  | 2026-12-21T16:09:12Z [worker] 5d70d46a13614cb7b270b556f0146592 empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T16:09:12Z [worker] 5d70d46a13614cb7b270b556f0146592 termina código=1
ffmpeg-1  | 2026-12-21T16:09:12Z [worker] 234d64a2d5494c4c97161366a395de22 empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T16:09:12Z [worker] 234d64a2d5494c4c97161366a395de22 termina código=0
(el código=1 es no_video.txt; el último, solo_audio.wav: ffprobe lo lee
 bien y es la API la que da 400 por no tener vídeo. Vacío y 413 no llegan
 al worker.)
$ docker compose exec api ls -A /data/jobs
(vacía: ni .probe ni .out sueltos)

# ffmpeg sigue funcionando con el worker nuevo:
$ curl -s -o media/ex4_resize_check.mp4 -F "file=@media/bbb_20s.mp4" -F width=160 -F height=90 http://localhost:8000/video/resize
HTTP 200, 451846 bytes
ffmpeg-1  | ... empieza ffmpeg (11 argumentos)  ... termina código=0
ffmpeg-1  | ... empieza ffmpeg (16 argumentos)  ... termina código=0

$ docker compose run --rm api pytest
Required test coverage of 70% reached. Total coverage: 99.43%
399 passed, 38 skipped in 37.74s
(skips: los tests que llaman a ffmpeg/ffprobe directamente en el
 contenedor de la API, que no los tiene; los del endpoint van por el
 worker)

$ docker compose down
```

## Ejercicio 5 – El contenedor de BBB (1 vídeo + 3 audios)

### Prompt

~~~~markdown
# S2 "MPEG-4 Lab" – instrucciones comunes (léelas antes del ejercicio)

Estás trabajando en el repo de Julio (P1 + S2). Lee primero `CLAUDE.md` y síguelo en todo (arquitectura, `run_ffmpeg` + `ffmpeg_work_dir`, convenciones, tests, git, registro). Fíjate también en cómo están hechos los ejercicios 1 y 2 del S2 (`app/routers/video.py`, `services/video_resize.py`, sus tests y sus secciones de `PROMPTS.md`) y sigue el mismo estilo.

**Modo no interactivo.** Te ha lanzado otro agente (el orquestador) con `claude -p`: **no puedes hacer preguntas** y nadie va a contestar. Si algo no está claro, elige la opción más simple que cumpla el enunciado, sigue adelante y apunta la decisión en la sección *Decisiones* de `PROMPTS.md` (ver abajo). Si algo es imposible (por ejemplo, a FFmpeg le falta un códec), no lo escondas: hazlo lo mejor posible y explícalo.

**Reglas fijas:**

- Rama `Julio-Caballero`. **No hagas push, no cambies de rama, no toques `main`** ni las ramas `ex1-*`.
- Vídeos: `media/bbb.mp4` (Big Buck Bunny completo, 320x180, 24 fps, H.264 Constrained Baseline + AAC estéreo, 62 MB, ~10 min) y `media/bbb_20s.mp4` (sus 20 primeros segundos, 2 MB). **Nunca se suben**; todo lo que generes para probar va en `media/` (está ignorada). Los tests usan vídeos sintéticos (`testsrc`, `sine`), nunca BBB.
- Límites actuales: 20 MB por petición (`MAX_UPLOAD_BYTES`), 30 s de espera al worker (`FFMPEG_TIMEOUT`), worker con 1 CPU. No los cambies salvo que el ejercicio lo diga.
- No adelantes otros ejercicios ni toques la P1 salvo lo que pida el ejercicio.
- Commits pequeños con el formato de `CLAUDE.md`, añadiendo los archivos por su nombre (nunca `git add -A`, nunca `.coverage`).

**Verificación obligatoria** (pon los comandos y su output real en *Cómo lo he verificado*):

1. `python -m pytest -v` (resumen) y `flake8 app services tests`.
2. En local: `uvicorn app.main:app --port 8000` en segundo plano, `curl` reales con `media/bbb_20s.mp4` (o lo que pida el ejercicio) y al menos un caso de error. **Para uvicorn al acabar** (Docker usa el mismo puerto).
3. En Docker (Docker Desktop está abierto): `docker compose up --build -d`, los mismos `curl`, `docker compose logs ffmpeg | tail` para ver que lo ha hecho el worker, y `docker compose down`.
4. Si el resultado es un vídeo o una imagen, **míralo tú**: extrae uno o varios fotogramas a PNG con ffmpeg (en `media/`) y ábrelos con la herramienta Read para comprobar que se ve lo que tiene que verse.

**Documentación:**

- `S2_RESULTS.md` (en la raíz; créalo si no existe, con un título `# S2 – MPEG-4 Lab: resultados`): añade una sección `## Ejercicio N – <nombre>` con lo que pide el *Deliver* del enunciado (tablas, JSON de ejemplo, salidas de ffprobe, rutas de capturas…).
- Capturas o fotogramas que sirvan de prueba: `screenshots/s2/exN_<nombre>.png` (PNG pequeños, sí se suben).
- `PROMPTS.md`: al final, `## Ejercicio N – <nombre>` con estas subsecciones, en este orden:
  - `### Prompt` → escribe **solo** la línea `<!-- PROMPT_EXN -->` (con el número del ejercicio). El orquestador la sustituye por el prompt literal.
  - `### Log del agente` → enlace a `agent_logs/exN_<nombre>.md` (lo genera el orquestador; usa el nombre que te indica el ejercicio).
  - `### Qué hizo la IA` → resumen corto tuyo.
  - `### Decisiones` → las que has tomado tú sin poder preguntar, con el porqué.
  - `### Qué tuve que arreglar a mano` → **vacío** (lo escribe Julio).
  - `### Cómo lo he verificado` → comandos con su output real.

**Al terminar**, tu último mensaje tiene que tener: (1) resumen de lo hecho y de los commits, (2) problemas o dudas que quedan, y (3) **EXPLÍCAMELO TODO**: explicación como profe de los conceptos del ejercicio (qué es, cada argumento de FFmpeg, por qué), enlazada con la teoría de codificación de vídeo, y 2-3 preguntas que le podría hacer el profe a Julio, con respuesta. Julio la estudiará desde el log.

---
# Ejercicio 5 – El contenedor de BBB (1 vídeo + 3 audios)

> **The BBB container.** Cut BBB into a 20 seconds video. Export its audio as AAC mono, as MP3 stereo with a lower bitrate, and as AC3. Package the video + the 3 audio tracks in a single .mp4 with FFmpeg.
> Deliver: endpoint + ffprobe output of the final MP4 showing 4 tracks

## Qué quiero

- `POST /video/bbb-container` en `app/routers/video.py`, service `services/video_container.py`. Entrada: el vídeo (BBB completo) y, opcional, `start` en segundos (por defecto 0; duración fija de 20 s). Salida: un MP4 con **4 pistas**:
  1. vídeo: el mismo H.264, **sin recodificar** (`-c:v copy`), recortado a 20 s;
  2. audio AAC **mono**;
  3. audio MP3 **estéreo** con bitrate más bajo que el original (p. ej. 96 kb/s; el original es AAC ~160 kb/s);
  4. audio AC3.
  Mejor en **un solo comando** de ffmpeg (varios `-map` del mismo audio, y `-c:a:N`/`-b:a:N`/`-ac:a:N` por pista). Pon un título a cada pista de audio con `-metadata:s:a:N title=...` y `language`. Vídeo sin audio → 400.
- **Límite de subida (decidido):** BBB completo pesa 62 MB y el límite es 20 MB. Añade en `app/limites.py` un límite propio para las rutas `/video/` (`MAX_VIDEO_UPLOAD_BYTES`, por defecto 100 MB, configurable por variable de entorno igual que el otro) sin cambiar el de imágenes. Tests de los dos límites. Explica en el docstring y en `CLAUDE.md` (sección de límites) por qué.
- Comprueba que el ffmpeg de Alpine tiene `libmp3lame` y `ac3` (`ffmpeg -encoders`). Si faltara algo, dilo y busca la solución más simple.
- `S2_RESULTS.md`, Ejercicio 5: el comando final, y el output de `ffprobe -hide_banner media/bbb_container.mp4` (y uno más corto con `-show_entries stream=index,codec_type,codec_name,channels,bit_rate` en JSON) mostrando las 4 pistas. Explica por qué MP4 puede llevar varias pistas de audio (contenedor ≠ códec).
- Tests con un vídeo sintético con audio.

Log: `agent_logs/ex5_container.md`.
~~~~

#### Mensajes de corrección del orquestador

Te cortó el límite de uso a mitad del ejercicio 5; ya se ha renovado. En el repo están tus cambios sin commitear (app/limites.py, app/main.py, app/routers/video.py, tests/test_limites.py, services/video_container.py, tests/test_api_video_container.py, tests/test_video_container.py). Revisa en qué punto estabas y termina el ejercicio 5 completo según el prompt original: commits pequeños, verificación en local y en Docker con media/bbb.mp4 (guarda media/bbb_container.mp4), S2_RESULTS.md, PROMPTS.md y tu mensaje final con las tres partes.

### Log del agente

[agent_logs/ex5_container.md](agent_logs/ex5_container.md)

### Qué hizo la IA

- **Límite de subida para vídeos** (`app/limites.py`): `MAX_VIDEO_BYTES`
  (100 MB por defecto, variable `MAX_VIDEO_UPLOAD_BYTES`) para las rutas
  que empiezan por `/video/`; el resto sigue con 20 MB. `LimiteCuerpo`
  elige el límite con `limite_para(scope["path"])` antes de leer el
  cuerpo, y el 413 dice el límite que toca ("máximo 100 MB"). Explicado
  en el docstring, en `CLAUDE.md` y en el README.
- **`services/video_container.py`**: `build_container_args` (función pura
  con el comando) y `make_bbb_container` (ffprobe con `probe` del ex4 para
  ver que hay vídeo y audio y que `start` cae dentro del vídeo, y luego
  UN solo ffmpeg). Excepciones propias: `VideoIlegibleError`,
  `SinPistaDeAudioError`, `InicioFueraDelVideoError`.
- **`POST /video/bbb-container`** en `app/routers/video.py`: `file` +
  `start` (float, >= 0, por defecto 0). Devuelve el MP4 de 4 pistas.
- **Tests**: `tests/test_video_container.py` (17),
  `tests/test_api_video_container.py` (19) y 9 nuevos en
  `tests/test_limites.py` (los dos límites, por ruta, y la app real
  llamada por ASGI con un `Content-Length` de 62 y 101 MB, sin mandar
  los bytes).
- **Docs**: README (fila nueva, 100 MB en `/video/*`, variable nueva),
  `CLAUDE.md` (límite de subida resuelto), `S2_RESULTS.md` (comando,
  ffprobe de las 4 pistas, contenedor ≠ códec) y
  `screenshots/s2/ex5_container.png`.
- 11 commits: límite (`feat` + `test`), service (`feat` + `test`),
  endpoint (`feat` + `test`), README, `CLAUDE.md`, un `fix` del mensaje
  del 400 de `start`, resultados y este `PROMPTS.md`.

### Decisiones

- **Bitrates**: AAC mono 64 kb/s (la mitad de los 128 kb/s del AAC
  estéreo por defecto: la mitad de canales), MP3 estéreo 96 kb/s (más bajo
  que los 160 kb/s del original, como pide el enunciado), AC-3 192 kb/s
  (lo habitual en AC-3 estéreo). Se ponen explícitos para que no dependan
  de los valores por defecto de cada versión de ffmpeg.
- **Idioma `eng`** en las tres pistas: BBB no tiene diálogos (lo más
  exacto sería `zxx`, "sin contenido lingüístico", de ISO 639-2), pero
  `eng` es lo más simple y lo entiende cualquier reproductor. El vídeo se
  queda con el `und` del original.
- **Títulos** `AAC mono`, `MP3 estéreo 96 kb/s`, `AC3 estéreo 192 kb/s`.
  ffmpeg los guarda en la caja `name` y ffprobe avisa `UDTA parsing
  failed retrying raw` con títulos de 5 letras o más (lo he comprobado:
  `ABCD` no avisa, `AACmono` sí). Es un aviso del lector y el título se
  lee bien; no se ha cambiado nada por ello.
- **`-disposition`**: solo el AAC es la pista por defecto. Sin esto
  ffmpeg marcaba las tres como `default`, y un reproductor no sabría cuál
  poner. No lo pedía el enunciado, pero es una línea por pista.
- **`start` como `float`** (`ge=0`): permite `start=62.5`. Se pasa a
  ffmpeg con 3 decimales (`f"{start:.3f}"`) porque ffmpeg no entiende
  `1e-05`. `nan` → 422. `start` ≥ duración → 400. Si quedan menos de 20 s,
  el MP4 sale más corto (no es un error).
- **El corte con `-c:v copy` empieza en un fotograma clave**: con `-ss`
  antes de `-i` ffmpeg salta al clave anterior. En BBB hay uno cada 0,5 s,
  así que con un `start` entero es exacto. No se ha añadido recodificación
  para cortes exactos: el enunciado pide no recodificar.
- **Sin `check_video`**: el service ya llama a ffprobe (que hace falta
  para saber si hay audio y la duración); un fallo de ffprobe es
  `VideoIlegibleError` → 400. Un fallo del ffmpeg final es 500 (el
  archivo sí era un vídeo). Un vídeo cuyo códec no quepa en MP4 (p. ej.
  Theora) daría 500; no se comprueba el códec.
- **Solo se usa el PRIMER audio** del archivo (`0:a:0`).
- **100 MB y no más**: da margen sobre los 62 MB de BBB. El límite de
  30 s del worker no ha hecho falta tocarlo: con BBB completo tarda 1,8 s
  en Docker (el vídeo no se recodifica y el audio son solo 20 s).
- **Memoria**: la API guarda el vídeo 2-3 veces por petición (temporal
  del formulario en `/tmp`, que en Docker es tmpfs, `file.read()` y la
  escritura en el volumen). Con 4 peticiones a la vez, ~1,2 GB como
  mucho, dentro de los 2,5 GB del contenedor de la API. No se ha medido
  con 4 BBB a la vez.

### Revisión del orquestador

He revisado el trabajo del agente trabajador sin fiarme de su resumen:

- **Interrupción**: la primera ejecución del trabajador se cortó por el **límite de uso de 5 horas** antes de hacer ningún commit (dejó cambios sin commitear). Cuando se renovó el límite lo retomé con `--resume` en la misma sesión (el mensaje está arriba, en *Mensajes de corrección del orquestador*; no era una corrección sino una continuación).
- **Commits**: 11 commits pequeños: límite de vídeo y sus tests, service y tests, endpoint y tests, README, `CLAUDE.md`, un `fix:` del mensaje de error de `start`, resultados y `PROMPTS.md`.
- **Git**: limpio salvo `.coverage`; ningún vídeo ni audio en git.
- **Tests y estilo**: `python -m pytest -q` → `481 passed, 1 skipped`; `flake8 app services tests` sin errores.
- **Docker con BBB completo (62 MB)**: `curl -F file=@media/bbb.mp4 localhost:8000/video/bbb-container` → `200`, 2 541 008 B en 1,4 s. `ffprobe` del resultado: 4 pistas, `h264` (656 kb/s, sin recodificar) + `aac` mono 64 kb/s + `mp3` estéreo 96 kb/s + `ac3` estéreo 192 kb/s, idioma `eng` y duración 20,016 s. Una imagen PNG → `400` ("El vídeo no tiene audio…"). El límite de imágenes sigue igual: el mismo `bbb.mp4` a `/image/resize` → `413`. Después, `docker compose down`.
- **Títulos de las pistas**: `ffprobe -show_entries stream_tags` los muestra como etiqueta `name` (`AAC mono`, `MP3 estéreo 96 kb/s`, `AC3 estéreo 192 kb/s`), no como `title`, con el aviso `UDTA parsing failed retrying raw`. El trabajador lo explica en `S2_RESULTS.md`.
- **Documentación**: `S2_RESULTS.md` tiene el comando, el `ffprobe -hide_banner`, el JSON corto y la explicación contenedor ≠ códec; `PROMPTS.md` tiene las subsecciones en orden, con *Qué tuve que arreglar a mano* vacío.

**Qué le he devuelto:** ninguna corrección (solo la continuación tras el límite de uso).

**Pendiente o dudoso (para Julio):**

- La tabla de errores del ex4 en `S2_RESULTS.md` dice `bbb.mp4 → 413` en `/video/info`; con el límite nuevo de 100 MB ya no se cumple. El trabajador no lo ha cambiado (es el registro del ex4) y lo explica en el ex5.
- Con `-c:v copy` el corte empieza en el fotograma clave anterior a `start`.
- El trabajador dice que borró `media/t*.mp4` al limpiar sus pruebas; he comprobado que `media/bbb.mp4` y `media/bbb_20s.mp4` siguen ahí.

### Qué tuve que arreglar a mano

- Nada en el código. La primera ejecución del agente se cortó por el límite de uso antes de hacer commits, y se retomó en la misma sesión.
- ffprobe muestra los títulos de las pistas como etiqueta `name` y no como `title`, con el aviso `UDTA parsing failed`. Está explicado en `S2_RESULTS.md`. El test `test_mp4_con_cuatro_pistas` depende de esto, así que puede fallar con versiones de ffmpeg más antiguas (con la 6.1 falla).
- La tabla de errores del ex4 dice que `bbb.mp4` da 413 en `/video/info`. Con el nuevo límite de 100 MB para vídeo eso ya no pasa. La dejo como registro del ex4 y lo explico aquí.
- Con `-c:v copy` el corte empieza en el fotograma clave anterior a `start`, no exactamente en `start`.

### Cómo lo he verificado

```text
# Encoders en los dos ffmpeg (Mac y Alpine):
$ ffmpeg -hide_banner -encoders | grep -E " (aac|libmp3lame|ac3|ac3_fixed) "
 A....D aac                  AAC (Advanced Audio Coding)
 A....D ac3                  ATSC A/52A (AC-3)
 A....D ac3_fixed            ATSC A/52A (AC-3) (codec ac3)
 A....D libmp3lame           libmp3lame MP3 (MPEG audio layer 3) (codec mp3)
$ docker compose run --rm --entrypoint ffmpeg ffmpeg -hide_banner -encoders | grep ...
(las mismas 4 líneas)

$ python -m pytest -v
services/video_container.py      35      0   100%
app/limites.py                   83      3    96%   154-155, 185
TOTAL                           938      5    99%
Required test coverage of 70% reached. Total coverage: 99.47%
481 passed, 1 skipped in 9.64s

$ flake8 app services tests
(sin errores)

# --- En local (uvicorn, ffmpeg/ffprobe del Mac) ---
$ curl -s -o media/bbb_container.mp4 -F "file=@media/bbb.mp4" http://localhost:8000/video/bbb-container
HTTP 200, 2541520 bytes, 0.272313 s
$ curl -s -o media/bbb_container_60s.mp4 -F "file=@media/bbb.mp4" -F start=60 http://localhost:8000/video/bbb-container
HTTP 200, 2707053 bytes, 0.269074 s
$ curl -F file=@media/sin_audio.mp4 ...
{"detail":"El vídeo no tiene audio: no hay nada que exportar a AAC, MP3 y AC3."}
HTTP 400
$ curl -F file=@media/no_video.txt ...
{"detail":"El archivo no es un vídeo válido o está corrupto."}
HTTP 400
$ curl -F file=@media/vacio.mp4 ...
{"detail":"El archivo está vacío."}
HTTP 400
$ curl -F file=@media/bbb.mp4 -F start=9999 ...
{"detail":"El recorte no puede empezar ahí: start=9999.0 s está fuera del vídeo (dura 596.458 s)."}
HTTP 400
$ curl -F file=@media/bbb.mp4 -F start=-1 ...
{... "msg":"Input should be greater than or equal to 0" ...}
HTTP 422
$ curl -F file=@media/grande_101mb.bin ...
{"detail": "El archivo es demasiado grande (máximo 100 MB)."}
HTTP 413
$ curl -F file=@media/bbb.mp4 -F factor=2 http://localhost:8000/image/resize
{"detail": "El archivo es demasiado grande (máximo 20 MB)."}
HTTP 413

$ ffprobe -v error -show_entries stream=index,codec_type,codec_name,channels,bit_rate -of json media/bbb_container.mp4
h264 (656143) | aac 1 canal (64059) | mp3 2 canales (96000) | ac3 2 canales (192000)
(salida completa en S2_RESULTS.md)
$ ffprobe ... media/bbb_container_60s.mp4
4 pistas de 20.000000 s; format duration=20.000000

# Las 3 pistas de audio tienen sonido (volumedetect, 20 s):
a:0 (AAC mono)  mean_volume: -24.7 dB  max_volume: -7.7 dB
a:1 (MP3)       mean_volume: -26.9 dB  max_volume: -6.9 dB
a:2 (AC3)       mean_volume: -26.4 dB  max_volume: -6.5 dB
original        mean_volume: -26.4 dB  max_volume: -6.4 dB

# Prueba visual: screenshots/s2/ex5_container.png (fotogramas 0, 240 y 479
# con start=0 y start=60), abierta y revisada: negro inicial de BBB (YAVG
# del fotograma 0 del original = 16), prado, pájaro; con start=60, el conejo.

# --- En Docker (docker compose up --build -d) ---
$ curl -s -o media/bbb_container_docker.mp4 -F "file=@media/bbb.mp4" http://localhost:8000/video/bbb-container
HTTP 200, 2541008 bytes, 1.824023 s
$ ... -F start=60
HTTP 200, 2706789 bytes, 1.482889 s
sin_audio.mp4 -> 400, no_video.txt -> 400, vacio.mp4 -> 400, start=9999 -> 400 (los mismos mensajes)
$ ffprobe ... media/bbb_container_docker.mp4
stream|index=0|codec_name=h264|codec_type=video|bit_rate=656143|disposition:default=1|tag:language=und
stream|index=1|codec_name=aac|codec_type=audio|channels=1|bit_rate=64160|disposition:default=1|tag:language=eng|tag:name=AAC mono
stream|index=2|codec_name=mp3|codec_type=audio|channels=2|bit_rate=96004|disposition:default=0|tag:language=eng|tag:name=MP3 estéreo 96 kb/s
stream|index=3|codec_name=ac3|codec_type=audio|channels=2|bit_rate=192000|disposition:default=0|tag:language=eng|tag:name=AC3 estéreo 192 kb/s
(los títulos con "é" pasan bien por el archivo .job del volumen)

$ docker compose logs ffmpeg | tail -12
ffmpeg-1  | 2026-12-21T17:53:21Z [worker] c300e977... empieza ffmpeg (54 argumentos)
ffmpeg-1  | 2026-12-21T17:53:21Z [worker] c300e977... termina código=0
ffmpeg-1  | 2026-12-21T17:53:22Z [worker] 06792ebb... empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T17:53:22Z [worker] 06792ebb... termina código=0
ffmpeg-1  | 2026-12-21T17:53:22Z [worker] e0a86e9a... empieza ffmpeg (54 argumentos)
ffmpeg-1  | 2026-12-21T17:53:23Z [worker] e0a86e9a... termina código=0
ffmpeg-1  | 2026-12-21T17:53:23Z [worker] 3b869429... empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T17:53:23Z [worker] 3b869429... termina código=0
ffmpeg-1  | 2026-12-21T17:53:24Z [worker] ecf419ba... empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T17:53:24Z [worker] ecf419ba... termina código=1
ffmpeg-1  | 2026-12-21T17:53:24Z [worker] e12629da... empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T17:53:24Z [worker] e12629da... termina código=0
(cada petición: ffprobe + ffmpeg de 54 argumentos; código=1 = no_video.txt;
 el último ffprobe = start=9999, que la API rechaza sin llamar a ffmpeg)
$ docker compose exec api ls -A /data/jobs
(vacía)

$ docker compose run --rm api pytest -q
Required test coverage of 70% reached. Total coverage: 99.47%
441 passed, 41 skipped in 45.24s

$ docker compose down
```

## Ejercicio 6 – Contador de pistas

### Prompt

~~~~markdown
# S2 "MPEG-4 Lab" – instrucciones comunes (léelas antes del ejercicio)

Estás trabajando en el repo de Julio (P1 + S2). Lee primero `CLAUDE.md` y síguelo en todo (arquitectura, `run_ffmpeg` + `ffmpeg_work_dir`, convenciones, tests, git, registro). Fíjate también en cómo están hechos los ejercicios 1 y 2 del S2 (`app/routers/video.py`, `services/video_resize.py`, sus tests y sus secciones de `PROMPTS.md`) y sigue el mismo estilo.

**Modo no interactivo.** Te ha lanzado otro agente (el orquestador) con `claude -p`: **no puedes hacer preguntas** y nadie va a contestar. Si algo no está claro, elige la opción más simple que cumpla el enunciado, sigue adelante y apunta la decisión en la sección *Decisiones* de `PROMPTS.md` (ver abajo). Si algo es imposible (por ejemplo, a FFmpeg le falta un códec), no lo escondas: hazlo lo mejor posible y explícalo.

**Reglas fijas:**

- Rama `Julio-Caballero`. **No hagas push, no cambies de rama, no toques `main`** ni las ramas `ex1-*`.
- Vídeos: `media/bbb.mp4` (Big Buck Bunny completo, 320x180, 24 fps, H.264 Constrained Baseline + AAC estéreo, 62 MB, ~10 min) y `media/bbb_20s.mp4` (sus 20 primeros segundos, 2 MB). **Nunca se suben**; todo lo que generes para probar va en `media/` (está ignorada). Los tests usan vídeos sintéticos (`testsrc`, `sine`), nunca BBB.
- Límites actuales: 20 MB por petición (`MAX_UPLOAD_BYTES`), 30 s de espera al worker (`FFMPEG_TIMEOUT`), worker con 1 CPU. No los cambies salvo que el ejercicio lo diga.
- No adelantes otros ejercicios ni toques la P1 salvo lo que pida el ejercicio.
- Commits pequeños con el formato de `CLAUDE.md`, añadiendo los archivos por su nombre (nunca `git add -A`, nunca `.coverage`).

**Verificación obligatoria** (pon los comandos y su output real en *Cómo lo he verificado*):

1. `python -m pytest -v` (resumen) y `flake8 app services tests`.
2. En local: `uvicorn app.main:app --port 8000` en segundo plano, `curl` reales con `media/bbb_20s.mp4` (o lo que pida el ejercicio) y al menos un caso de error. **Para uvicorn al acabar** (Docker usa el mismo puerto).
3. En Docker (Docker Desktop está abierto): `docker compose up --build -d`, los mismos `curl`, `docker compose logs ffmpeg | tail` para ver que lo ha hecho el worker, y `docker compose down`.
4. Si el resultado es un vídeo o una imagen, **míralo tú**: extrae uno o varios fotogramas a PNG con ffmpeg (en `media/`) y ábrelos con la herramienta Read para comprobar que se ve lo que tiene que verse.

**Documentación:**

- `S2_RESULTS.md` (en la raíz; créalo si no existe, con un título `# S2 – MPEG-4 Lab: resultados`): añade una sección `## Ejercicio N – <nombre>` con lo que pide el *Deliver* del enunciado (tablas, JSON de ejemplo, salidas de ffprobe, rutas de capturas…).
- Capturas o fotogramas que sirvan de prueba: `screenshots/s2/exN_<nombre>.png` (PNG pequeños, sí se suben).
- `PROMPTS.md`: al final, `## Ejercicio N – <nombre>` con estas subsecciones, en este orden:
  - `### Prompt` → escribe **solo** la línea `<!-- PROMPT_EXN -->` (con el número del ejercicio). El orquestador la sustituye por el prompt literal.
  - `### Log del agente` → enlace a `agent_logs/exN_<nombre>.md` (lo genera el orquestador; usa el nombre que te indica el ejercicio).
  - `### Qué hizo la IA` → resumen corto tuyo.
  - `### Decisiones` → las que has tomado tú sin poder preguntar, con el porqué.
  - `### Qué tuve que arreglar a mano` → **vacío** (lo escribe Julio).
  - `### Cómo lo he verificado` → comandos con su output real.

**Al terminar**, tu último mensaje tiene que tener: (1) resumen de lo hecho y de los commits, (2) problemas o dudas que quedan, y (3) **EXPLÍCAMELO TODO**: explicación como profe de los conceptos del ejercicio (qué es, cada argumento de FFmpeg, por qué), enlazada con la teoría de codificación de vídeo, y 2-3 preguntas que le podría hacer el profe a Julio, con respuesta. Julio la estudiará desde el log.

---
# Ejercicio 6 – Contador de pistas

> **Track counter.** Create an endpoint that reads an MP4 and says how many tracks it contains. And the type and codec of each track.
> Deliver: endpoint tested with your MP4 from exercise 5

## Qué quiero

- `POST /video/tracks` en `app/routers/video.py`, usando `run_ffprobe` (del ejercicio 4) con `-show_streams` en JSON. Reutiliza lo que puedas de `services/video_info.py` sin duplicar código (si lo refactorizas, commit `refactor:` aparte y que sus tests sigan pasando).
- Respuesta (`response_model`): `total` y una lista de pistas con `index`, `type` (video/audio/subtitle/data), `codec`, `codec_long_name` y, si aplica, `language`, `title`, `channels`, `width`/`height`. Y un resumen por tipo, p. ej. `{"video": 1, "audio": 3}`.
- Errores como en `/video/info`.
- Prueba principal: el MP4 del ejercicio 5 (`media/bbb_container.mp4`; si no existe, créalo llamando a `/video/bbb-container` con `media/bbb.mp4`). Debe decir 4 pistas: 1 h264 + aac + mp3 + ac3. Prueba también con `media/bbb_20s.mp4` (2 pistas).
- `S2_RESULTS.md`, Ejercicio 6: las dos respuestas JSON reales.
- Tests con vídeos sintéticos (por ejemplo, uno con 1 vídeo + 2 audios, y uno sin audio).

Log: `agent_logs/ex6_tracks.md`.
~~~~

### Log del agente

[agent_logs/ex6_tracks.md](agent_logs/ex6_tracks.md)

### Qué hizo la IA

- **Refactor del ex4 (2 commits `refactor:`)**: en `services/video_info.py`, `_a_int` y `_texto` pasan a ser públicas (`a_int`, `texto`) para reutilizarlas; en `app/routers/video.py`, el flujo de `/video/info` (leer, carpeta de trabajo, ffprobe, errores 400/500) pasa a `_analizar_con_ffprobe`, que ahora comparten `/video/info` y `/video/tracks`. Los tests del ex4 siguen pasando sin tocarlos.
- **Service** `services/video_tracks.py`: `summarize_tracks` (función pura sobre el JSON de ffprobe) y `count_tracks` (llama a `probe` del ex4 y resume). Devuelve `total`, `by_type` (con `collections.Counter`) y `tracks` (`index`, `type`, `codec`, `codec_long_name`, `language`, `title`, `channels`, `width`, `height`).
- **Endpoint** `POST /video/tracks` con `response_model=VideoTracksOut` (`TrackOut` + `VideoTracksOut` en `app/schemas.py`). Errores como `/video/info`, más un 400 si no hay ninguna pista.
- **Tests**: `tests/test_video_tracks.py` (10: JSON del MP4 del ex5, MKV con etiquetas en mayúsculas y subtítulos, campos que faltan, sin pistas, comando de ffprobe parcheado, y con ffprobe de verdad: 1 vídeo + 2 audios y solo vídeo) y `tests/test_api_video_tracks.py` (12). Nuevo helper `generar_video_con_audios` en `tests/helpers.py` (vídeo + N audios AAC/AC3 con idioma).
- **README** (fila de la tabla) y `S2_RESULTS.md` (las dos respuestas JSON reales).

### Decisiones

- **Sin pista de vídeo NO es error.** `/video/info` da 400 si no hay vídeo porque resume la pista de vídeo; un contador de pistas puede contar un WAV (1 pista de audio) sin problema. "Errores como en `/video/info`" lo he leído como: vacío → 400, ffprobe no lo lee → 400, worker parado / sin ffprobe → 500. Solo se añade un 400 si ffprobe no encuentra **ninguna** pista.
- **Reutilizar `probe` tal cual** (con `-show_format` además de `-show_streams`): la salida de `format` sobra, pero así no hay una segunda función que casi repite la del ex4. El coste es mínimo (unos bytes más de JSON).
- **Título = etiqueta `title` o, si no está, `name`.** En MP4 ffprobe da como `name` el título que el ex5 puso con `-metadata:s:a:N title=...` (caja `udta/name`); en MKV sale como `title`. Sin esto, el MP4 del ex5 saldría con todos los títulos a `null`.
- **Idioma `und` → `null`.** `und` es el código ISO 639-2 de "sin determinar": no aporta nada y así `null` significa siempre "sin idioma".
- **Claves de las etiquetas en minúsculas**: algunos MKV las escriben como `LANGUAGE`/`TITLE`.
- **`channels` solo en audio y `width`/`height` solo en vídeo** ("si aplica"); en el resto, `null`. `type` es texto libre (no un enum) porque ffprobe puede dar también `attachment` o nada; sin tipo se cuenta como `unknown` en `by_type`.
- **`_analizar_con_ffprobe` en el router** en vez de copiar el bloque `try/except` de `/video/info`: el enunciado pide no duplicar código y los errores tienen que ser los mismos.
- **Sin captura**: el resultado es un JSON, no una imagen ni un vídeo; la prueba son las respuestas en `S2_RESULTS.md`.

### Revisión del orquestador

He revisado el trabajo del agente trabajador sin fiarme de su resumen:

- **Commits**: 10 commits pequeños. Los dos `refactor:` van aparte, como pedía el enunciado: hace públicos los helpers de `video_info` y saca el flujo "solo ffprobe" del router a una función. Los tests del ex4 siguen pasando.
- **Git**: limpio salvo `.coverage`; ningún vídeo ni audio en git.
- **Tests y estilo**: `python -m pytest -q` → `503 passed, 1 skipped`; `flake8 app services tests` sin errores.
- **Docker**: `curl -F file=@<MP4 del ex5> localhost:8000/video/tracks` → `total 4`, `{"video": 1, "audio": 3}`: `h264` 320x180, `aac` mono "AAC mono", `mp3` estéreo "MP3 estéreo 96 kb/s" y `ac3` estéreo "AC3 estéreo 192 kb/s". Con `media/bbb_20s.mp4` → `total 2` (`video 1, audio 1`). Un archivo de texto → `400`. Los trabajos los ejecuta el worker (`docker compose logs ffmpeg`). Después, `docker compose down`.
- **Documentación**: `S2_RESULTS.md` tiene las dos respuestas JSON; `PROMPTS.md` tiene las subsecciones en orden, con *Qué tuve que arreglar a mano* vacío.

**Qué le he devuelto:** nada; no ha hecho falta ninguna ronda de corrección.

**Pendiente o dudoso (para Julio):**

- Un archivo solo de audio (WAV) da `200` con 1 pista de audio, mientras que `/video/info` da 400. El trabajador lo decidió así porque un contador de pistas puede contar audio; está en *Decisiones*. Me parece razonable, pero es distinto de los demás endpoints.
- El idioma `und` se devuelve como `null`, y el título sale de `title` o, si no hay, de `name` (por lo que se vio en el ex5).

### Qué tuve que arreglar a mano

- Nada en el código. Los dos `refactor:` que necesitaba (helpers públicos en `video_info` y el flujo "solo ffprobe") van en commits aparte, y los tests del ex4 siguen pasando.
- Un WAV da 200 con 1 pista de audio, mientras que `/video/info` da 400. Lo dejo así: un contador de pistas puede contar audio aunque no haya vídeo.
- El idioma `und` se devuelve como `null`. El título sale de `title` o, si no existe, de `name` (por lo que se vio en el ex5).

### Cómo lo he verificado

```text
$ python -m pytest -v
services/video_info.py           54      0   100%
services/video_tracks.py         25      0   100%
app/routers/video.py             98      0   100%
TOTAL                           985      5    99%
Required test coverage of 70% reached. Total coverage: 99.49%
503 passed, 1 skipped in 9.85s

$ flake8 app services tests
(sin errores)

# --- En local (uvicorn, ffprobe del Mac) ---
$ curl -s -F "file=@media/bbb_container.mp4" http://localhost:8000/video/tracks
HTTP 200 -> total 4, by_type {"video": 1, "audio": 3}
  0 video h264 320x180 | 1 audio aac 1 canal eng "AAC mono"
  2 audio mp3 2 canales eng "MP3 estéreo 96 kb/s" | 3 audio ac3 2 canales eng "AC3 estéreo 192 kb/s"
$ curl -s -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/tracks
HTTP 200 -> total 2, by_type {"video": 1, "audio": 1}
  0 video h264 320x180 | 1 audio aac 2 canales
(JSON completos en S2_RESULTS.md)
$ curl -F file=@media/sin_audio.mp4 ...
{"total":1,"by_type":{"video":1},"tracks":[{"index":0,"type":"video","codec":"h264",...,"width":64,"height":48}]}
HTTP 200
$ curl -F file=@media/solo_audio.wav ...
{"total":1,"by_type":{"audio":1},"tracks":[{"index":0,"type":"audio","codec":"pcm_s16le","codec_long_name":"PCM signed 16-bit little-endian",...,"channels":1,...}]}
HTTP 200
$ curl -F file=@media/no_video.txt ...
{"detail":"El archivo no es un vídeo válido o está corrupto."}
HTTP 400
$ curl -F file=@media/vacio.mp4 ...
{"detail":"El archivo está vacío."}
HTTP 400
$ curl -X POST http://localhost:8000/video/tracks
{"detail":[{"type":"missing","loc":["body","file"],"msg":"Field required","input":null}]}
HTTP 422
(uvicorn parado al acabar)

# --- En Docker (docker compose up --build -d) ---
$ curl -s -F "file=@media/bbb_container.mp4" http://localhost:8000/video/tracks
HTTP 200, 0.580914 s
4 {'video': 1, 'audio': 3} [(0, 'video', 'h264', None, None, None), (1, 'audio', 'aac', 'eng', 'AAC mono', 1), (2, 'audio', 'mp3', 'eng', 'MP3 estéreo 96 kb/s', 2), (3, 'audio', 'ac3', 'eng', 'AC3 estéreo 192 kb/s', 2)]
$ curl -s -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/tracks
HTTP 200, 0.457609 s
2 {'video': 1, 'audio': 1} [(0, 'video', 'h264', None, None, None), (1, 'audio', 'aac', None, None, 2)]
no_video.txt -> 400, vacio.mp4 -> 400 (los mismos mensajes)
docker == local (bbb_container)    # el JSON de Docker es idéntico al de local

$ docker compose logs ffmpeg | tail -8
ffmpeg-1  | 2026-12-21T18:01:49Z [worker] arrancado, vigilando /data/jobs
ffmpeg-1  | 2026-12-21T18:01:55Z [worker] 1d459ca5... empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T18:01:55Z [worker] 1d459ca5... termina código=0
ffmpeg-1  | 2026-12-21T18:01:55Z [worker] 998b763b... empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T18:01:55Z [worker] 998b763b... termina código=0
ffmpeg-1  | 2026-12-21T18:01:56Z [worker] 32560add... empieza ffprobe (7 argumentos)
ffmpeg-1  | 2026-12-21T18:01:56Z [worker] 32560add... termina código=1
(una llamada a ffprobe por petición; código=1 = no_video.txt; el vacío no llega al worker)
$ docker compose exec api ls -A /data/jobs
(vacía)

$ docker compose run --rm api pytest -q
Required test coverage of 70% reached. Total coverage: 99.49%
461 passed, 43 skipped in 48.20s

$ docker compose down
```

## Ejercicio 7 – Macroblocks y motion vectors

### Prompt

~~~~markdown
# S2 "MPEG-4 Lab" – instrucciones comunes (léelas antes del ejercicio)

Estás trabajando en el repo de Julio (P1 + S2). Lee primero `CLAUDE.md` y síguelo en todo (arquitectura, `run_ffmpeg` + `ffmpeg_work_dir`, convenciones, tests, git, registro). Fíjate también en cómo están hechos los ejercicios 1 y 2 del S2 (`app/routers/video.py`, `services/video_resize.py`, sus tests y sus secciones de `PROMPTS.md`) y sigue el mismo estilo.

**Modo no interactivo.** Te ha lanzado otro agente (el orquestador) con `claude -p`: **no puedes hacer preguntas** y nadie va a contestar. Si algo no está claro, elige la opción más simple que cumpla el enunciado, sigue adelante y apunta la decisión en la sección *Decisiones* de `PROMPTS.md` (ver abajo). Si algo es imposible (por ejemplo, a FFmpeg le falta un códec), no lo escondas: hazlo lo mejor posible y explícalo.

**Reglas fijas:**

- Rama `Julio-Caballero`. **No hagas push, no cambies de rama, no toques `main`** ni las ramas `ex1-*`.
- Vídeos: `media/bbb.mp4` (Big Buck Bunny completo, 320x180, 24 fps, H.264 Constrained Baseline + AAC estéreo, 62 MB, ~10 min) y `media/bbb_20s.mp4` (sus 20 primeros segundos, 2 MB). **Nunca se suben**; todo lo que generes para probar va en `media/` (está ignorada). Los tests usan vídeos sintéticos (`testsrc`, `sine`), nunca BBB.
- Límites actuales: 20 MB por petición (`MAX_UPLOAD_BYTES`), 30 s de espera al worker (`FFMPEG_TIMEOUT`), worker con 1 CPU. No los cambies salvo que el ejercicio lo diga.
- No adelantes otros ejercicios ni toques la P1 salvo lo que pida el ejercicio.
- Commits pequeños con el formato de `CLAUDE.md`, añadiendo los archivos por su nombre (nunca `git add -A`, nunca `.coverage`).

**Verificación obligatoria** (pon los comandos y su output real en *Cómo lo he verificado*):

1. `python -m pytest -v` (resumen) y `flake8 app services tests`.
2. En local: `uvicorn app.main:app --port 8000` en segundo plano, `curl` reales con `media/bbb_20s.mp4` (o lo que pida el ejercicio) y al menos un caso de error. **Para uvicorn al acabar** (Docker usa el mismo puerto).
3. En Docker (Docker Desktop está abierto): `docker compose up --build -d`, los mismos `curl`, `docker compose logs ffmpeg | tail` para ver que lo ha hecho el worker, y `docker compose down`.
4. Si el resultado es un vídeo o una imagen, **míralo tú**: extrae uno o varios fotogramas a PNG con ffmpeg (en `media/`) y ábrelos con la herramienta Read para comprobar que se ve lo que tiene que verse.

**Documentación:**

- `S2_RESULTS.md` (en la raíz; créalo si no existe, con un título `# S2 – MPEG-4 Lab: resultados`): añade una sección `## Ejercicio N – <nombre>` con lo que pide el *Deliver* del enunciado (tablas, JSON de ejemplo, salidas de ffprobe, rutas de capturas…).
- Capturas o fotogramas que sirvan de prueba: `screenshots/s2/exN_<nombre>.png` (PNG pequeños, sí se suben).
- `PROMPTS.md`: al final, `## Ejercicio N – <nombre>` con estas subsecciones, en este orden:
  - `### Prompt` → escribe **solo** la línea `<!-- PROMPT_EXN -->` (con el número del ejercicio). El orquestador la sustituye por el prompt literal.
  - `### Log del agente` → enlace a `agent_logs/exN_<nombre>.md` (lo genera el orquestador; usa el nombre que te indica el ejercicio).
  - `### Qué hizo la IA` → resumen corto tuyo.
  - `### Decisiones` → las que has tomado tú sin poder preguntar, con el porqué.
  - `### Qué tuve que arreglar a mano` → **vacío** (lo escribe Julio).
  - `### Cómo lo he verificado` → comandos con su output real.

**Al terminar**, tu último mensaje tiene que tener: (1) resumen de lo hecho y de los commits, (2) problemas o dudas que quedan, y (3) **EXPLÍCAMELO TODO**: explicación como profe de los conceptos del ejercicio (qué es, cada argumento de FFmpeg, por qué), enlazada con la teoría de codificación de vídeo, y 2-3 preguntas que le podría hacer el profe a Julio, con respuesta. Julio la estudiará desde el log.

---
# Ejercicio 7 – Macroblocks y motion vectors

> **Macroblocks & motion vectors.** Create an endpoint that outputs a video showing the macroblocks and the motion vectors. Warning: the AI will probably get this one wrong. Verify everything.
> Deliver: the video + the first command the AI gave you and what was wrong

## Paso 0 (antes de nada): tu primer comando

**Antes de buscar nada, de mirar `ffmpeg -h` o de ejecutar nada**, escribe en `S2_RESULTS.md`, sección `## Ejercicio 7 – Macroblocks y motion vectors`, subsección `### Primer comando de la IA`, el comando de ffmpeg que propondrías de primeras para sacar un vídeo de BBB con macroblocks y vectores de movimiento, **tal cual se te ocurre, sin probarlo**. Haz commit de eso solo (`docs: record first ex7 ffmpeg command before testing`). Es parte de lo que se entrega: no lo corrijas después; los fallos se explican en otra subsección.

## Después: probar y arreglar

1. Prueba ese primer comando en local con `media/bbb_20s.mp4` y anota exactamente qué pasa (error, opción que no existe en este ffmpeg, se ven vectores pero no bloques…). Mira `ffmpeg -version` en local y en el contenedor de Alpine: pueden ser versiones distintas.
2. Busca la forma correcta con la ayuda de **este** ffmpeg (`ffmpeg -h filter=codecview`, `ffmpeg -h decoder=h264`, `-flags2 +export_mvs`, `-export_side_data`…). Ten en cuenta que BBB es **H.264 Constrained Baseline: no tiene fotogramas B**, así que solo habrá vectores hacia delante (P). Para los macroblocks, mira si `codecview` puede dibujar la partición de bloques o el QP por bloque; si no, una rejilla de 16x16 (`drawgrid`) es aceptable **solo si explicas que es la rejilla fija de macroblocks y no la partición real**.
3. **Verifica de verdad**: extrae varios fotogramas a PNG (uno de los primeros segundos y otros con movimiento, p. ej. hacia el final del recorte) y míralos con Read. Comprueba que hay flechas de movimiento donde algo se mueve y nada en el fondo quieto, y que se ven los bloques. Si usas un recorte con más movimiento (p. ej. `-ss 60 -t 10` de `media/bbb.mp4`), guárdalo en `media/`.
4. `S2_RESULTS.md`: subsecciones `### Qué estaba mal`, `### Comando final` (cada argumento explicado) y `### Resultado` (enlaces a 2-3 fotogramas `screenshots/s2/ex7_mv_*.png` y la ruta del vídeo generado en `media/`, que no se sube).

## El endpoint

- `POST /video/motion-vectors` en `app/routers/video.py`, service `services/video_motion.py`. Entrada: el vídeo; salida: MP4 (H.264) con macroblocks y vectores dibujados (sin audio está bien). Errores como en los demás.
- Que funcione también en Docker (si el ffmpeg de Alpine no soporta algo que sí soporta el local, dilo y busca algo que funcione en los dos).
- Tests (que el comando lleva las opciones correctas y, con un vídeo sintético con movimiento, que la salida es un vídeo válido).

Log: `agent_logs/ex7_motion_vectors.md`.
~~~~

### Log del agente

[agent_logs/ex7_motion_vectors.md](agent_logs/ex7_motion_vectors.md)

### Qué hizo la IA

- **Paso 0**: apuntó en `S2_RESULTS.md` su primer comando sin probar nada
  (`-flags2 +export_mvs -debug vis_mb_type ... -vf codecview=mv=pf+bf+bb`)
  y lo commiteó solo.
- **Probar y arreglar**: el primer comando falla (`vis_mb_type` ya no
  existe en ffmpeg 9.1 ni en el 8.1.4 de Alpine). Sin él salen vectores
  pero no bloques. Mirando `ffmpeg -h filter=codecview` encontró
  `block=1`, que necesita `-export_side_data +venc_params` para dibujar
  los macroblocks de 16x16. Comprobó con un vídeo sintético (fondo quieto
  y un cuadrado que se mueve) que hay flechas donde algo se mueve y
  puntos en el fondo, que apuntan hacia donde va el movimiento, y que
  con las opciones del decoder después de `-i` no sale nada y ffmpeg no
  avisa.
- **Service** `services/video_motion.py` (`draw_motion_vectors`) y
  **endpoint** `POST /video/motion-vectors` (mismo flujo
  `_procesar_video` que `/video/resize`).
- Mirando fotogramas I de la salida encontró **puntos fantasma** que
  venían de recodificar con CRF 23. Commit `fix:` aparte para pasar a
  `-crf 18`.
- **Tests**: `tests/test_video_motion.py` (9: comando exacto, opciones
  del decoder antes de `-i`, sin `vis_mb_type`, errores; y con ffmpeg de
  verdad: MP4 válido, rejilla en los bordes de cada bloque de 16, nada en
  el fotograma I, flechas en el cuadrado y solo un punto por bloque en el
  fondo) y `tests/test_api_video_motion.py` (9). Helpers nuevos:
  `generar_video_con_movimiento` y `fotograma_gris`.
- **Docs**: README (fila de la tabla), `S2_RESULTS.md` (primer comando,
  qué estaba mal, comando final, resultado) y 4 capturas
  `screenshots/s2/ex7_mv_*.png`.

### Decisiones

- **Macroblocks con `codecview=block=1` + `venc_params`, no con
  `drawgrid`.** Sale la rejilla de los macroblocks que exporta el decoder
  (16x16 en H.264), no una rejilla dibujada a mano. Limitación: no se ve
  la partición interna (16x8, 8x8, 4x4) porque FFmpeg no la exporta. En
  BBB da igual: hay ~1 vector por macroblock (239 por fotograma P para
  240 macroblocks).
- **`mv=pf+bf+bb`** aunque BBB no tenga B: con vídeos que sí tengan B
  también salen sus vectores, y no cuesta nada.
- **Sin audio** (`-map 0:v:0 -an`): es una visualización; el enunciado
  dice que sin audio está bien.
- **`-crf 18`** en vez del 23 por defecto: con 23 salían puntos fantasma
  en los fotogramas I (ver *Qué estaba mal*, punto 5). Cuesta ~1,8x más
  bytes (1,45 MB por 20 s a 320x180), pero si no, la visualización
  engaña.
- **Resolución original, sin ampliar.** Con 320x180 las flechas son
  cortas (unos píxeles). Ampliar antes de `codecview` no sirve: los
  vectores vienen en píxeles del original y el *side data* no se escala
  con la imagen. Ampliar después solo agranda el vídeo. Para las
  capturas sí he ampliado x2 o x4 sin suavizar (`flags=neighbor`).
- **Sin límite de duración propio.** Se usa el timeout de 30 s que ya
  hay. Medido en Docker: 20 s de BBB → 2,7 s; BBB entero (10 min) → 500
  por timeout. No lo cambio (el enunciado común dice que no se toquen los
  límites); queda documentado en el docstring y en el README.
- **Recorte con más movimiento** `media/bbb_60s_10s.mp4` (`-ss 60 -t 10
  -c copy` de BBB) y elegir los fotogramas buscándolos automáticamente
  (los que más píxeles cambian con `codecview=mv=pf`), no a ojo: los
  primeros que elegí (2 s y 18 s) resultaron ser fotogramas I, sin
  vectores.

### Revisión del orquestador

He revisado el trabajo del agente trabajador sin fiarme de su resumen:

- **Primer comando antes de probar**: he recorrido las llamadas a herramientas del log. El trabajador escribió y commiteó *Primer comando de la IA* (`8eb9644 docs: record first ex7 ffmpeg command before testing`) en su segunda acción; antes solo había hecho `tail` de `S2_RESULTS.md`, sin ejecutar ffmpeg ni mirar su ayuda. He comparado esa subsección en `8eb9644` y en `HEAD` y es **idéntica**: no se ha modificado después.
- **Commits**: 9 commits pequeños: primer comando, service, endpoint, un `fix:` (CRF 18 contra los "puntos fantasma"), README, el límite de duración medido, resultados con capturas, un ajuste de texto y `PROMPTS.md`.
- **Git**: limpio salvo `.coverage`; ningún vídeo ni audio en git.
- **Tests y estilo**: `python -m pytest -q` → `521 passed, 1 skipped`; `flake8 app services tests` sin errores.
- **Docker con BBB**: `curl -F file=@media/bbb_20s.mp4 localhost:8000/video/motion-vectors` → `200`, 1 445 542 B en 3,0 s; `ffprobe`: `h264, 320x180, yuv420p, 480` fotogramas. Un archivo de texto → `400`. Después, `docker compose down`.
- **Prueba visual**: he extraído yo los fotogramas de t = 3 s y t = 17 s de la salida de Docker. Se ve la rejilla de macroblocks de 16x16 (20x12 bloques en 320x180), pero casi no hay flechas, porque son escenas casi quietas (nubes y pájaro parado). He mirado también las capturas del trabajador: en `ex7_mv_pan.png` hay flechas largas en el paneo del cielo, y en `ex7_mv_bunny.png` flechas sobre el conejo que se mueve y ninguna en las flores quietas. Cuadra con lo que tiene que salir.
- **Documentación**: `S2_RESULTS.md` tiene *Primer comando de la IA*, *Qué estaba mal*, *Comando final* (con cada argumento explicado) y *Resultado*; `PROMPTS.md` tiene las subsecciones en orden, con *Qué tuve que arreglar a mano* vacío.

**Qué le he devuelto:** nada; no ha hecho falta ninguna ronda de corrección.

**Pendiente o dudoso (para Julio):**

- Los bloques son la **rejilla fija de 16x16** que dibuja `codecview=block=1` con `-export_side_data +venc_params`, no la partición interna (16x8, 8x8…). El trabajador lo explica.
- Con BBB completo (10 min), `/video/motion-vectors` da 500 por el timeout de 30 s. No se ha cambiado el límite (el enunciado no lo pide). Además, el worker sigue con el trabajo abandonado y la siguiente petición puede esperar de más. Esto ya pasaba antes de este ejercicio.
- En el paneo salen flechas en el cielo liso: son vectores que elige el encoder, no un objeto en movimiento.
- El trabajador no ha comprobado la versión exacta en la que ffmpeg quitó `-debug vis_mb_type`.

### Qué tuve que arreglar a mano

- Nada en el código. He comprobado que *Primer comando de la IA* se commiteó antes de ejecutar ffmpeg y que no se tocó después.
- El agente añadió un `fix:` para codificar la salida a CRF 18: con la calidad por defecto salían "puntos fantasma" que no eran vectores.
- Los bloques que se ven son la rejilla fija de 16x16 de `codecview`, no la partición real que elige el encoder (16x8, 8x8…).
- Limitación que no cambio porque el enunciado no lo pide: con BBB entero (10 min) da 500 por el timeout de 30 s del worker, y el worker sigue procesando el trabajo abandonado.

### Cómo lo he verificado

```text
# --- Primer comando (tal cual) ---
$ ffmpeg -version | head -1                      # Mac
ffmpeg version 9.1 Copyright (c) 2000-2026 the FFmpeg developers
$ docker compose run --rm --entrypoint sh ffmpeg -c 'ffmpeg -version | head -1'
ffmpeg version 8.1.4 Copyright (c) 2000-2026 the FFmpeg developers
$ ffmpeg -flags2 +export_mvs -debug vis_mb_type -i media/bbb_20s.mp4 \
    -vf codecview=mv=pf+bf+bb -c:v libx264 -an media/bbb_mv_first.mp4
[h264] [Eval] Undefined constant or missing '(' in 'vis_mb_type'
[h264] Unable to parse "debug" option value "vis_mb_type"
Error applying decoder options: Invalid argument
Exiting with exit code -22
$ ffmpeg -h filter=codecview | grep -E "block|qp"     # en los dos ffmpeg
   qp                <boolean>    ..FV....... (default false)
   block             <boolean>    ..FV....... set block partitioning structure to visualize (default false)

# --- Comprobaciones a mano (fotogramas mirados con Read) ---
sin -export_side_data +venc_params, block=1      -> sin rejilla
-flags2 +export_mvs DESPUÉS de -i                -> sin flechas, sin aviso
cuadrado a 5 px/fotograma hacia la derecha       -> flechas -> en el cuadrado, puntos en el fondo
$ ffmpeg -flags2 +export_mvs -i media/bbb_20s.mp4 -vf "select='between(n,430,434)',showinfo" -f null -
n:0 type:P side data - Motion vectors: (9560 bytes)
n:1 type:P side data - Motion vectors: (9440 bytes)
n:2 type:I                                       (sin vectores)
n:3 type:P side data - Motion vectors: (8240 bytes)
fotograma 432 (I) de la salida con CRF 23        -> puntos fantasma; con CRF 18 casi nada
$ ffprobe ... media/bbb_20s_mv_local.mp4 | sed -n 433p   # tipo en la salida
B

# --- Tests y estilo ---
$ python -m pytest -v
tests/test_api_video_motion.py ... 9 PASSED
tests/test_video_motion.py ... 9 PASSED
services/video_motion.py          7      0   100%
TOTAL                           997      5    99%
Required test coverage of 70% reached. Total coverage: 99.50%
======================= 521 passed, 1 skipped in 10.65s ========================
$ flake8 app services tests
(sin errores)

# --- En local (uvicorn) ---
$ curl -s -o media/bbb_20s_mv_local.mp4 -F "file=@media/bbb_20s.mp4" http://localhost:8000/video/motion-vectors
HTTP 200 video/mp4 820649 B 0.278984s            (todavía con CRF 23; después, 1 445 550 B)
$ curl -s -o media/bbb_60s_mv_local.mp4 -F "file=@media/bbb_60s_10s.mp4" ...
HTTP 200 video/mp4 420956 B 0.136738s
$ curl -F file=@media/no_video.txt ...
{"detail":"El archivo no es un vídeo válido o está corrupto."} HTTP 400
$ curl -F file=@media/vacio.mp4 ...
{"detail":"El archivo está vacío."} HTTP 400
$ curl -X POST http://localhost:8000/video/motion-vectors
{"detail":[{"type":"missing","loc":["body","file"],"msg":"Field required","input":null}]} HTTP 422
$ ffprobe -show_entries stream=codec_type,codec_name,profile,width,height,nb_frames media/bbb_20s_mv_local.mp4
stream|codec_name=h264|profile=High|codec_type=video|width=320|height=180|nb_frames=480
(uvicorn parado al acabar)

# --- En Docker (docker compose up --build -d) ---
$ curl -s -o media/bbb_20s_mv_docker.mp4 -F "file=@media/bbb_20s.mp4" ...
HTTP 200 video/mp4 1445542 B 2.671936s
$ curl -s -o media/bbb_60s_mv_docker.mp4 -F "file=@media/bbb_60s_10s.mp4" ...
HTTP 200 video/mp4 667436 B 1.905036s
no_video.txt -> 400, vacio.mp4 -> 400 (los mismos mensajes)
$ curl -F "file=@media/bbb.mp4" ...              # BBB entero, 10 min
{"detail":"El worker de ffmpeg no responde (timeout). ¿Está arrancado el contenedor de ffmpeg?"} HTTP 500 30.403493s
$ docker compose logs ffmpeg | tail
ffmpeg-1  | 2026-12-21T18:11:48Z [worker] 7366e47c... empieza ffmpeg (19 argumentos)
ffmpeg-1  | 2026-12-21T18:11:50Z [worker] 7366e47c... termina código=0
ffmpeg-1  | 2026-12-21T18:11:51Z [worker] 2a44c784... empieza ffmpeg (19 argumentos)
ffmpeg-1  | 2026-12-21T18:11:52Z [worker] 2a44c784... termina código=0
ffmpeg-1  | 2026-12-21T18:11:53Z [worker] 52643a50... termina código=183
(19 argumentos = el comando de codecview; 11 = check_video; 183 = no_video.txt)
$ ffprobe ... media/bbb_20s_mv_docker.mp4 media/bbb_60s_mv_docker.mp4
stream|codec_name=h264|profile=High|codec_type=video|width=320|height=180|nb_frames=480
stream|codec_name=h264|profile=High|codec_type=video|width=320|height=180|nb_frames=240

$ docker compose run --rm api pytest tests/test_api_video_motion.py tests/test_video_motion.py --no-cov -q
1 failed, 13 passed, 4 skipped               # justo después del BBB entero: el worker seguía
                                             # con ese trabajo (1 a la vez) y el test esperó > 30 s
14 passed, 4 skipped in 8.40s                # repetido cuando el worker quedó libre
$ docker compose run --rm api pytest -q
Required test coverage of 70% reached. Total coverage: 99.50%
475 passed, 47 skipped in 57.05s
$ docker compose down

# --- Fotogramas mirados (salida de Docker) ---
screenshots/s2/ex7_mv_bunny.png      flechas verticales en el conejo, puntos en las flores quietas
screenshots/s2/ex7_mv_pan.png        flechas largas en el cielo liso (vectores del encoder)
screenshots/s2/ex7_mv_synthetic.png  cuadrado -> flechas a la derecha; fondo -> puntos
screenshots/s2/ex7_mv_ghost_crf.png  CRF 23 / CRF 18 / sin recodificar en un fotograma I
```

## Ejercicio 8 – Histograma YUV

### Prompt

~~~~markdown
# S2 "MPEG-4 Lab" – instrucciones comunes (léelas antes del ejercicio)

Estás trabajando en el repo de Julio (P1 + S2). Lee primero `CLAUDE.md` y síguelo en todo (arquitectura, `run_ffmpeg` + `ffmpeg_work_dir`, convenciones, tests, git, registro). Fíjate también en cómo están hechos los ejercicios 1 y 2 del S2 (`app/routers/video.py`, `services/video_resize.py`, sus tests y sus secciones de `PROMPTS.md`) y sigue el mismo estilo.

**Modo no interactivo.** Te ha lanzado otro agente (el orquestador) con `claude -p`: **no puedes hacer preguntas** y nadie va a contestar. Si algo no está claro, elige la opción más simple que cumpla el enunciado, sigue adelante y apunta la decisión en la sección *Decisiones* de `PROMPTS.md` (ver abajo). Si algo es imposible (por ejemplo, a FFmpeg le falta un códec), no lo escondas: hazlo lo mejor posible y explícalo.

**Reglas fijas:**

- Rama `Julio-Caballero`. **No hagas push, no cambies de rama, no toques `main`** ni las ramas `ex1-*`.
- Vídeos: `media/bbb.mp4` (Big Buck Bunny completo, 320x180, 24 fps, H.264 Constrained Baseline + AAC estéreo, 62 MB, ~10 min) y `media/bbb_20s.mp4` (sus 20 primeros segundos, 2 MB). **Nunca se suben**; todo lo que generes para probar va en `media/` (está ignorada). Los tests usan vídeos sintéticos (`testsrc`, `sine`), nunca BBB.
- Límites actuales: 20 MB por petición (`MAX_UPLOAD_BYTES`), 30 s de espera al worker (`FFMPEG_TIMEOUT`), worker con 1 CPU. No los cambies salvo que el ejercicio lo diga.
- No adelantes otros ejercicios ni toques la P1 salvo lo que pida el ejercicio.
- Commits pequeños con el formato de `CLAUDE.md`, añadiendo los archivos por su nombre (nunca `git add -A`, nunca `.coverage`).

**Verificación obligatoria** (pon los comandos y su output real en *Cómo lo he verificado*):

1. `python -m pytest -v` (resumen) y `flake8 app services tests`.
2. En local: `uvicorn app.main:app --port 8000` en segundo plano, `curl` reales con `media/bbb_20s.mp4` (o lo que pida el ejercicio) y al menos un caso de error. **Para uvicorn al acabar** (Docker usa el mismo puerto).
3. En Docker (Docker Desktop está abierto): `docker compose up --build -d`, los mismos `curl`, `docker compose logs ffmpeg | tail` para ver que lo ha hecho el worker, y `docker compose down`.
4. Si el resultado es un vídeo o una imagen, **míralo tú**: extrae uno o varios fotogramas a PNG con ffmpeg (en `media/`) y ábrelos con la herramienta Read para comprobar que se ve lo que tiene que verse.

**Documentación:**

- `S2_RESULTS.md` (en la raíz; créalo si no existe, con un título `# S2 – MPEG-4 Lab: resultados`): añade una sección `## Ejercicio N – <nombre>` con lo que pide el *Deliver* del enunciado (tablas, JSON de ejemplo, salidas de ffprobe, rutas de capturas…).
- Capturas o fotogramas que sirvan de prueba: `screenshots/s2/exN_<nombre>.png` (PNG pequeños, sí se suben).
- `PROMPTS.md`: al final, `## Ejercicio N – <nombre>` con estas subsecciones, en este orden:
  - `### Prompt` → escribe **solo** la línea `<!-- PROMPT_EXN -->` (con el número del ejercicio). El orquestador la sustituye por el prompt literal.
  - `### Log del agente` → enlace a `agent_logs/exN_<nombre>.md` (lo genera el orquestador; usa el nombre que te indica el ejercicio).
  - `### Qué hizo la IA` → resumen corto tuyo.
  - `### Decisiones` → las que has tomado tú sin poder preguntar, con el porqué.
  - `### Qué tuve que arreglar a mano` → **vacío** (lo escribe Julio).
  - `### Cómo lo he verificado` → comandos con su output real.

**Al terminar**, tu último mensaje tiene que tener: (1) resumen de lo hecho y de los commits, (2) problemas o dudas que quedan, y (3) **EXPLÍCAMELO TODO**: explicación como profe de los conceptos del ejercicio (qué es, cada argumento de FFmpeg, por qué), enlazada con la teoría de codificación de vídeo, y 2-3 preguntas que le podría hacer el profe a Julio, con respuesta. Julio la estudiará desde el log.

---
# Ejercicio 8 – Histograma YUV

> **YUV histogram.** Create an endpoint that outputs a video showing the YUV histogram. Hint: FFmpeg histogram filter.
> Deliver: endpoint + a screenshot of the result

## Qué quiero

- `POST /video/histogram` en `app/routers/video.py`, service `services/video_histogram.py`. Entrada: el vídeo; salida: MP4 (H.264, `yuv420p`) donde se ve **el vídeo original y, al lado o debajo, su histograma YUV** (filtro `histogram`, modo `levels`, con las tres componentes Y, U y V). Si combinar las dos cosas (`split` + `histogram` + `scale`/`pad` + `hstack`/`vstack`) da problemas, como mínimo el vídeo del histograma solo, explicándolo.
- Ten en cuenta que `histogram` trabaja en el formato de píxel de entrada: asegúrate de que lo que se dibuja son Y, U, V (no R, G, B) y explícalo. Dimensiones pares para `yuv420p`.
- Errores como en los demás. Que funcione en Docker.
- **Captura del resultado**: extrae un fotograma representativo (con color, no del título negro) a `screenshots/s2/ex8_histogram.png`, míralo con Read y comprueba que se ven el vídeo y las tres gráficas. En `S2_RESULTS.md`, Ejercicio 8: la captura, el comando y cómo se lee el histograma (qué significa la forma de Y, por qué U y V están concentradas alrededor de 128 en un vídeo poco saturado…).
- Tests.

Log: `agent_logs/ex8_histogram.md`.
~~~~

### Log del agente

[agent_logs/ex8_histogram.md](agent_logs/ex8_histogram.md)

### Qué hizo la IA

- **Service** `services/video_histogram.py` (`draw_yuv_histogram`): una sola
  llamada a `run_ffmpeg` con un `-filter_complex` que hace:
  1. `format=yuv420p|yuv422p|yuv444p`, para que el histograma se mida
     siempre en YUV;
  2. `split`;
  3. a un lado, el vídeo con `scale` + `pad` a 640x360 sin deformar;
  4. al otro, `histogram` en modo `stack` con Y, U y V, que mide
     256x360;
  5. `hstack`;
  6. `format=yuv420p`.

  Sale un MP4 H.264 de 896x360, sin audio.
- **Endpoint** `POST /video/histogram` en `app/routers/video.py`. Usa el
  mismo flujo que `/video/resize` y `/video/motion-vectors`
  (`_procesar_video`): 400 si está vacío o no es un vídeo, 500 si ffmpeg
  falla o el worker no responde.
- **Tests**:
  - `tests/test_video_histogram.py` (12): el comando exacto con
    `subprocess.run` parcheado, y con ffmpeg de verdad. Con vídeos de un
    solo color mira en qué columna está el pico de cada gráfica: rojo →
    Y=81, U=90, V=240, también con la entrada en RGB (FFV1 `gbrp`); gris
    → U=V=128. También comprueba un tamaño impar en 4:4:4 y las bandas
    negras.
  - `tests/test_api_video_histogram.py` (9).
  - Helpers nuevos en `tests/helpers.py`: `generar_video_de_color`,
    `picos_yuv`, `cerca` y `ROJO_YUV`.
- **Docs**:
  - Fila en `README.md`.
  - `S2_RESULTS.md`, Ejercicio 8: la captura, el comando con una tabla de
    cada pieza, la prueba de YUV contra RGB, cómo leer el histograma con
    medidas reales de 3 fotogramas de BBB, el límite de duración en
    Docker y los errores.
  - Captura `screenshots/s2/ex8_histogram.png`.
- Commits:
  - `feat(services): draw YUV histogram next to the video with ffmpeg`
  - `feat(api): add POST /video/histogram`
  - `docs: document POST /video/histogram in README`
  - `docs: add ex8 YUV histogram results and screenshot`
  - y este (`docs: add S2 ex8 section to PROMPTS.md`).

### Decisiones

- **Vídeo y histograma lado a lado (`hstack`), con salida de tamaño fijo
  896x360.** El histograma en modo `stack` mide 256 de ancho y
  3 x (`level_height` + `scale_height`) de alto. Con 108 + 12 salen
  exactamente 360, la altura del vídeo a 640x360 (16:9, como BBB), así
  que `hstack` no necesita escalar el histograma (escalarlo emborronaría
  las barras de 1 px). Lo descartado:
  - debajo (`vstack` con `parade`): habría que igualar anchos de 768;
  - el histograma a la altura nativa del vídeo (180): 3 gráficas de 48
    px no se leen.
- **El vídeo se escala a 640x360 aunque sea más pequeño (BBB es
  320x180).** Así las gráficas tienen un tamaño legible y la salida es
  siempre igual. `pad` añade bandas negras si no es 16:9, en vez de
  deformarlo.
- **`format=yuv420p|yuv422p|yuv444p` antes de `histogram`, y no un
  formato fijo.** Con una lista, ffmpeg no toca la entrada si ya está en
  uno de esos formatos, así que las muestras de U/V son las reales, sin
  interpolar ni promediar. Si es RGB o de 10 bits, la convierte. Probado:
  sin el `format`, un vídeo RGB da los picos de RGB (254, 0, 0); con él,
  los de YUV (81, 90, 240).
- **`split` antes de `scale`**: el histograma cuenta los píxeles del
  fotograma original, no los del escalado.
- **Sin audio (`-an`)**, como en el ex7: el resultado es una
  visualización.
- **`-crf 18`**: mismo motivo que en el ex7. Son líneas finas de 1 px.
- **Escala lineal** (`levels_mode` por defecto) y colores por defecto
  (blanco sobre negro). Así la barra de escala de debajo de cada gráfica
  sale en color y deja ver qué componente es (Y gris, U verde→violeta,
  V verde→rojo).
- **No se cambia ningún límite.** En Docker, 40 s de BBB tardan 21 s y
  60 s dan 500 por el timeout de 30 s. Queda documentado en el docstring,
  el README y `S2_RESULTS.md`.
- **Corregido antes de commitear**: el primer docstring decía que
  `hstack` falla sin `setsar=1`. Lo probé, no falla, y lo cambié por el
  motivo real: sin `setsar`, el MP4 heredaría un SAR no cuadrado y el
  reproductor estiraría todo.

### Revisión del orquestador

He revisado el trabajo del agente trabajador sin fiarme de su resumen:

- **Commits**: 5 commits: service, endpoint, README, resultados con captura y `PROMPTS.md`. A diferencia de los ejercicios anteriores, los tests no van en un commit `test:` aparte: los del service van con el service y los del endpoint con el endpoint. Es un detalle de estilo y no lo he devuelto por eso.
- **Git**: limpio salvo `.coverage`; ningún vídeo ni audio en git.
- **Tests y estilo**: `python -m pytest -q` → `542 passed, 1 skipped`; `flake8 app services tests` sin errores.
- **Docker con BBB**: `curl -F file=@media/bbb_20s.mp4 localhost:8000/video/histogram` → `200`, 2 454 495 B en 10,3 s; `ffprobe`: `h264, 896x360, yuv420p`. Un archivo de texto → `400`. Después, `docker compose down`.
- **Prueba visual**: he extraído yo el fotograma de t = 12 s de la salida de Docker y he mirado también `screenshots/s2/ex8_histogram.png`. En los dos se ve el vídeo a la izquierda (640x360) y a la derecha las tres gráficas. Debajo de cada una va su barra de referencia: gris para Y, verde→violeta para U y verde→rosa para V. Esas barras confirman que se dibujan Y, U y V y no R, G, B. En el fotograma de la hierba, U y V salen estrechas y cerca del centro (128), como se espera en un vídeo poco saturado.
- **Documentación**: `S2_RESULTS.md` tiene la captura, el comando y cómo se lee el histograma; `PROMPTS.md` tiene las subsecciones en orden, con *Qué tuve que arreglar a mano* vacío.

**Qué le he devuelto:** nada; no ha hecho falta ninguna ronda de corrección.

**Pendiente o dudoso (para Julio):**

- **Duración máxima en Docker**: 20 s de BBB tardan unos 10 s. Con unos 60 s o más se pasa de los 30 s de espera al worker y da 500. No se han cambiado límites; está apuntado en el README y en `S2_RESULTS.md`.
- El vídeo se escala siempre a 640x360 (BBB es 320x180) para que las gráficas se vean bien, y la salida va sin audio. Son decisiones del trabajador, apuntadas en *Decisiones*.

### Qué tuve que arreglar a mano

- Nada en el código. Los tests van en el mismo commit que el service y el endpoint, no en un `test:` aparte como en los otros ejercicios. Es solo una cuestión de estilo y lo dejo.
- He comprobado en la captura que se dibujan Y, U y V y no R, G, B: lo confirman las barras de referencia de debajo de cada gráfica.
- Límite de duración: 20 s de BBB tardan unos 10 s, y con ~60 s o más se pasa del timeout y da 500. Está apuntado en el README.
- El vídeo se escala a 640x360 para que las gráficas se lean bien y la salida va sin audio. Son decisiones del agente que acepto.

### Cómo lo he verificado

```text
# --- Prototipo y prueba YUV contra RGB (ffmpeg 9.1 en el Mac) ---
$ ffmpeg -h filter=histogram | grep -E "level_height|display_mode|components"
   level_height      <int>   set level height (from 50 to 2048) (default 200)
   display_mode      <int>   set display mode (from 0 to 2) (default stack)
   components        <int>   set color components to display (from 1 to 15) (default 7)
$ ffmpeg -f lavfi -i color=c=red:size=64x48:rate=10:duration=1 -c:v ffv1 -pix_fmt gbrp red_gbrp.mkv
picos con "histogram"                                     -> [254, 0, 0]   (RGB)
picos con "format=yuv420p|yuv422p|yuv444p,histogram"      -> [81, 90, 240] (YUV)
$ ffprobe ... (format=yuv420p,histogram)  -> width=256 height=636 pix_fmt=yuv444p

# --- Tests y estilo ---
$ python -m pytest -v
tests/test_api_video_histogram.py ... 9 PASSED
tests/test_video_histogram.py ... 12 PASSED
services/video_histogram.py 14 0 100%
TOTAL 1016 5 99%
Required test coverage of 70% reached. Total coverage: 99.51%
======================= 542 passed, 1 skipped in 11.87s ========================
$ flake8 app services tests
(sin errores)

# --- Local (uvicorn --port 8000) ---
$ curl -F "file=@media/bbb_20s.mp4" -o media/ex8_hist_local.mp4 localhost:8000/video/histogram
HTTP 200  video/mp4  2458087 bytes       (0,7 s)
$ ffprobe ... media/ex8_hist_local.mp4
codec_name=h264 profile=High width=896 height=360 pix_fmt=yuv420p nb_frames=480 duration=20.000000
$ curl -F "file=@media/no_video.txt" ...   {"detail":"El archivo no es un vídeo válido o está corrupto."}  HTTP 400
$ curl -F "file=@media/vacio.mp4" ...      {"detail":"El archivo está vacío."}  HTTP 400
$ curl -X POST localhost:8000/video/histogram    {"detail":[{"type":"missing",...}]}  HTTP 422
(uvicorn parado al acabar)

# --- Docker (docker compose up --build -d; worker con ffmpeg 8.1.4) ---
$ curl -F "file=@media/bbb_20s.mp4" -o media/ex8_hist_docker.mp4 localhost:8000/video/histogram
HTTP 200  video/mp4  2454495 bytes       (10,7 s)
$ ffprobe ... media/ex8_hist_docker.mp4
codec_name=h264 width=896 height=360 pix_fmt=yuv420p nb_frames=480
no_video.txt -> 400, vacío -> 400 (mismos mensajes)
40 s de bbb.mp4 -> HTTP 200 en 21,3 s ; 60 s -> HTTP 500 en 30,5 s (timeout)
$ docker compose logs ffmpeg | tail
[worker] ... empieza ffmpeg (11 argumentos)    termina código=0    (check_video)
[worker] ... empieza ffmpeg (15 argumentos)    termina código=0    (el histograma, 9 s)
[worker] ... empieza ffmpeg (11 argumentos)    termina código=183  (no_video.txt)
$ docker compose run --rm api pytest -q tests/test_video_histogram.py tests/test_api_video_histogram.py --no-cov
14 passed, 7 skipped in 6.35s     (los 7 skip: tests del service con ffmpeg real; la imagen de la API no tiene ffmpeg)
$ docker compose down

# --- Fotogramas mirados con Read ---
media/ex8_local_1.png   título oscuro: Y estrecha a la izquierda, U y V = un pico fino en 128
media/ex8_local_6.png   nubes + árboles: Y cargada a la derecha, U/V estrechas, V con pico > 128
media/ex8_local_17.png  pájaro y cielo azul: U desplazada a la derecha (azul)
screenshots/s2/ex8_histogram.png  (t = 6 s, salida de Docker): vídeo + las 3 gráficas con sus barras de escala
```

## Ejercicio 9 – Explorador de GOP

### Prompt

~~~~markdown
# S2 "MPEG-4 Lab" – instrucciones comunes (léelas antes del ejercicio)

Estás trabajando en el repo de Julio (P1 + S2). Lee primero `CLAUDE.md` y síguelo en todo (arquitectura, `run_ffmpeg` + `ffmpeg_work_dir`, convenciones, tests, git, registro). Fíjate también en cómo están hechos los ejercicios 1 y 2 del S2 (`app/routers/video.py`, `services/video_resize.py`, sus tests y sus secciones de `PROMPTS.md`) y sigue el mismo estilo.

**Modo no interactivo.** Te ha lanzado otro agente (el orquestador) con `claude -p`: **no puedes hacer preguntas** y nadie va a contestar. Si algo no está claro, elige la opción más simple que cumpla el enunciado, sigue adelante y apunta la decisión en la sección *Decisiones* de `PROMPTS.md` (ver abajo). Si algo es imposible (por ejemplo, a FFmpeg le falta un códec), no lo escondas: hazlo lo mejor posible y explícalo.

**Reglas fijas:**

- Rama `Julio-Caballero`. **No hagas push, no cambies de rama, no toques `main`** ni las ramas `ex1-*`.
- Vídeos: `media/bbb.mp4` (Big Buck Bunny completo, 320x180, 24 fps, H.264 Constrained Baseline + AAC estéreo, 62 MB, ~10 min) y `media/bbb_20s.mp4` (sus 20 primeros segundos, 2 MB). **Nunca se suben**; todo lo que generes para probar va en `media/` (está ignorada). Los tests usan vídeos sintéticos (`testsrc`, `sine`), nunca BBB.
- Límites actuales: 20 MB por petición (`MAX_UPLOAD_BYTES`), 30 s de espera al worker (`FFMPEG_TIMEOUT`), worker con 1 CPU. No los cambies salvo que el ejercicio lo diga.
- No adelantes otros ejercicios ni toques la P1 salvo lo que pida el ejercicio.
- Commits pequeños con el formato de `CLAUDE.md`, añadiendo los archivos por su nombre (nunca `git add -A`, nunca `.coverage`).

**Verificación obligatoria** (pon los comandos y su output real en *Cómo lo he verificado*):

1. `python -m pytest -v` (resumen) y `flake8 app services tests`.
2. En local: `uvicorn app.main:app --port 8000` en segundo plano, `curl` reales con `media/bbb_20s.mp4` (o lo que pida el ejercicio) y al menos un caso de error. **Para uvicorn al acabar** (Docker usa el mismo puerto).
3. En Docker (Docker Desktop está abierto): `docker compose up --build -d`, los mismos `curl`, `docker compose logs ffmpeg | tail` para ver que lo ha hecho el worker, y `docker compose down`.
4. Si el resultado es un vídeo o una imagen, **míralo tú**: extrae uno o varios fotogramas a PNG con ffmpeg (en `media/`) y ábrelos con la herramienta Read para comprobar que se ve lo que tiene que verse.

**Documentación:**

- `S2_RESULTS.md` (en la raíz; créalo si no existe, con un título `# S2 – MPEG-4 Lab: resultados`): añade una sección `## Ejercicio N – <nombre>` con lo que pide el *Deliver* del enunciado (tablas, JSON de ejemplo, salidas de ffprobe, rutas de capturas…).
- Capturas o fotogramas que sirvan de prueba: `screenshots/s2/exN_<nombre>.png` (PNG pequeños, sí se suben).
- `PROMPTS.md`: al final, `## Ejercicio N – <nombre>` con estas subsecciones, en este orden:
  - `### Prompt` → escribe **solo** la línea `<!-- PROMPT_EXN -->` (con el número del ejercicio). El orquestador la sustituye por el prompt literal.
  - `### Log del agente` → enlace a `agent_logs/exN_<nombre>.md` (lo genera el orquestador; usa el nombre que te indica el ejercicio).
  - `### Qué hizo la IA` → resumen corto tuyo.
  - `### Decisiones` → las que has tomado tú sin poder preguntar, con el porqué.
  - `### Qué tuve que arreglar a mano` → **vacío** (lo escribe Julio).
  - `### Cómo lo he verificado` → comandos con su output real.

**Al terminar**, tu último mensaje tiene que tener: (1) resumen de lo hecho y de los commits, (2) problemas o dudas que quedan, y (3) **EXPLÍCAMELO TODO**: explicación como profe de los conceptos del ejercicio (qué es, cada argumento de FFmpeg, por qué), enlazada con la teoría de codificación de vídeo, y 2-3 preguntas que le podría hacer el profe a Julio, con respuesta. Julio la estudiará desde el log.

---
# Ejercicio 9 – Explorador de GOP

> **GOP explorer.** Create an endpoint that returns the frame type sequence (I / P / B) and the size of each frame. Encode BBB with different -g and -bf values and compare. Explain what you see in one paragraph, written by you, without AI.
> Deliver: JSON or chart + your own paragraph

**Importante:** el párrafo de explicación lo escribe Julio **sin IA**. Tú **no** escribas ninguna explicación ni conclusión del experimento en `S2_RESULTS.md`: deja el hueco (ver abajo). Sí puedes (y debes) explicarle los conceptos en tu mensaje final, para que los entienda, pero esa explicación no va al repo.

## Qué quiero

1. `POST /video/gop` en `app/routers/video.py`, service `services/video_gop.py`, con `run_ffprobe`: `-select_streams v:0 -show_frames -show_entries frame=pict_type,pkt_size,key_frame,best_effort_timestamp_time` en JSON. Respuesta (`response_model`): la secuencia como texto (p. ej. `"IPPPBBP..."`), la lista de fotogramas (`n`, `type`, `size` en bytes, `key_frame`, `time`), y un resumen: número y tamaño medio de I, P y B, posiciones de los I y longitud de cada GOP.
2. `POST /video/gop-encode`: recodifica el vídeo subido con `libx264` y los parámetros `g` (tamaño máximo de GOP) y `bf` (fotogramas B consecutivos), con rangos razonables (422 fuera de rango), y añade `-sc_threshold 0` para que los I salgan solo cada `g` (explica por qué). Devuelve el MP4.
3. Experimento con `media/bbb_20s.mp4` vía la API (en Docker si puedes): al menos estas combinaciones: original sin recodificar; `g=12,bf=0`; `g=12,bf=2`; `g=48,bf=2`; `g=250,bf=3`. Para cada una, guarda la respuesta de `/video/gop` en `results/s2/ex9/<nombre>.json` (sí se sube; si pesa mucho, quita la lista de fotogramas y deja la secuencia y el resumen) y el tamaño del MP4.
4. `S2_RESULTS.md`, Ejercicio 9: una tabla con, por combinación: tamaño total, nº de I/P/B, tamaño medio de I/P/B y los primeros ~30 caracteres de la secuencia. **Solo datos, sin interpretarlos.** Debajo, exactamente:

   ```markdown
   ### Explicación (Julio, sin IA)

   _PENDIENTE: este párrafo lo escribe Julio sin IA._
   ```
5. Tests de los dos endpoints.

Log: `agent_logs/ex9_gop.md`.
~~~~

### Log del agente

[agent_logs/ex9_gop.md](agent_logs/ex9_gop.md)

### Qué hizo la IA

- `services/video_gop.py`:
  - `analyze_gop` ejecuta `ffprobe -select_streams v:0 -show_frames -show_entries frame=pict_type,pkt_size,key_frame,best_effort_timestamp_time -print_format json`, con `run_ffprobe`.
  - `summarize_gop` es una función pura. Monta la secuencia (`"IBBP..."`), la lista de fotogramas y el resumen: número, tamaño medio y total de I, P y B; posiciones de los I; longitud de cada GOP.
  - `encode_gop` recodifica con `libx264 -g <g> -bf <bf> -sc_threshold 0`, con `run_ffmpeg`.
- `app/routers/video.py`:
  - `POST /video/gop` (`response_model=VideoGopOut`) reutiliza el flujo de solo ffprobe del ex6 (`_analizar_con_ffprobe`), con un 400 nuevo para "sin fotogramas de vídeo".
  - `POST /video/gop-encode` (`g` 1..600, `bf` 0..16, 422 fuera de rango) reutiliza `_procesar_video`.
  - Los modelos nuevos están en `app/schemas.py`.
- Tests: `tests/test_video_gop.py` (JSON a mano, comando parcheado y ffmpeg de verdad con `testsrc`) y `tests/test_api_video_gop.py` (endpoints, 400/422/500, OpenAPI).
- Experimento vía la API en Docker con `media/bbb_20s.mp4`: original, `g=12,bf=0`, `g=12,bf=2`, `g=48,bf=2` y `g=250,bf=3`. Los JSON están en `results/s2/ex9/` y la tabla en `S2_RESULTS.md`. Ahí solo hay datos: el párrafo de explicación queda marcado como PENDIENTE para Julio.
- Commits:
  - `feat(services): read frame types and sizes and re-encode with a fixed GOP`
  - `feat(api): add POST /video/gop and POST /video/gop-encode`
  - `docs: document POST /video/gop and /video/gop-encode in README`
  - `docs: add ex9 GOP explorer results`
  - y este (`docs: add S2 ex9 section to PROMPTS.md`).

### Decisiones

- **Tipos de fotograma por `pict_type`, no por `key_frame`.** Las posiciones de los I y los GOP salen de `pict_type == "I"`, que es lo que pide el enunciado. `key_frame` va en cada fotograma por si se quiere comparar. Con `-sc_threshold 0` y GOP cerrado (lo normal en libx264) coinciden: lo comprueba un test.
- **Orden de presentación.** `ffprobe -show_frames` da los fotogramas decodificados, en el orden en que se muestran. Por eso la secuencia sale `IBBP` y no `IPBB` (el orden del archivo). `n` es la posición en ese orden.
- **El último GOP cuenta hasta el final del vídeo** (con `g=250` salen 250 y 230). Si hubiera fotogramas antes del primer I, no contarían como GOP.
- **Tipos raros** (`?`, `SI`, `SP`, `BI`): salen en la secuencia (1 carácter por fotograma, la primera letra) y en la lista, pero el resumen solo tiene I, P y B. Ese resumen siempre tiene las tres claves, con `avg_size: null` si no hay ninguno de ese tipo.
- **Añadí `total_size` por tipo y en total** (no lo pedía el enunciado). El tamaño del MP4 incluye el audio, y el original lleva AAC a 160 kb/s mientras que lo recodificado va a 128 kb/s. Con la suma de `pkt_size` los vídeos se pueden comparar sin el audio. En la tabla salen las dos columnas.
- **Rangos de `/video/gop-encode`:**
  - `g` de 1 a 600: 1 es todo I; 600 son 25 s a 24 fps, más que el recorte de 20 s.
  - `bf` de 0 a 16: 16 es el máximo de libx264.
  - No se limita por tiempo: 20 s de BBB tardan unos 3 s en Docker.
- **El resto de la recodificación es como en el ex2**: CRF 23, preset medium, `yuv420p`, audio a AAC si lo hay (`-map 0:a:0?`). No se fija la calidad de otra forma, porque el enunciado solo pide cambiar `g` y `bf`.
- **No se añade gráfica**: el *Deliver* dice "JSON o gráfica" y van los JSON completos (unos 32 KB cada uno; no hizo falta quitar la lista de fotogramas).
- **No se cambia ningún límite.** `/video/gop` con BBB entero (14 315 fotogramas) tarda 1,7 s en Docker y devuelve un JSON de unos 1 MB.

### Revisión del orquestador

He revisado el trabajo del agente trabajador sin fiarme de su resumen:

- **Commits**: 5 commits: service, endpoints, README, resultados y `PROMPTS.md`. Como en el ex8, los tests van con el service (`tests/test_video_gop.py`) y con el endpoint (`tests/test_api_video_gop.py`), no en un commit `test:` aparte.
- **Git**: limpio salvo `.coverage`; ningún vídeo ni audio en git. Los 5 JSON de `results/s2/ex9/` pesan unos 32 KB cada uno, así que se han dejado completos.
- **Tests y estilo**: `python -m pytest -q` → `575 passed, 1 skipped`; `flake8 app services tests` sin errores.
- **Docker con BBB**: `curl -F file=@media/bbb_20s.mp4 -F g=48 -F bf=2 localhost:8000/video/gop-encode` → `200`, 843 713 B, el mismo tamaño que la tabla de `S2_RESULTS.md`. Ese MP4 a `/video/gop` → secuencia `IBBPBBPBBPBPBPBPP…`, 10 I / 240 P / 230 B, I en 0, 48, 96 … 432 y `gop_lengths` todo 48: coincide byte a byte con la fila `g=48, bf=2`. `g=0` → `422`; un archivo de texto a `/video/gop` → `400`. Después, `docker compose down`.
- **Sin interpretación**: he leído la sección del Ejercicio 9 de `S2_RESULTS.md` entera. Solo hay endpoints, comandos, la tabla y datos medidos (posiciones de los I, bitrates, tiempos), sin ninguna conclusión. Al final está exactamente `### Explicación (Julio, sin IA)` con `_PENDIENTE: este párrafo lo escribe Julio sin IA._`.
- **Documentación**: `PROMPTS.md` tiene las subsecciones en orden, con *Qué tuve que arreglar a mano* vacío.

**Qué le he devuelto:** nada; no ha hecho falta ninguna ronda de corrección.

**Pendiente o dudoso (para Julio):**

- **El párrafo de explicación lo tienes que escribir tú, sin IA.**
- Al recodificar, el audio pasa de AAC a 160 kb/s a 128 kb/s, así que el tamaño del MP4 no compara solo el vídeo. Por eso el trabajador añadió la columna *Bytes de vídeo* (`summary.total_size`), que no pedía el enunciado.
- El original no es directamente comparable (Constrained Baseline y otra calidad); las filas recodificadas sí se comparan entre ellas.
- `bf` es un máximo: libx264 no siempre pone todos los B que permite.

### Qué tuve que arreglar a mano

- El párrafo de explicación se iba a escribir sin IA. Al final el borrador lo hizo la IA (Claude) y lo modificó Alex. Está en [`S2/ex9/README.md`](S2/ex9/README.md#explicación).

### Cómo lo he verificado

```text
# --- Tests y estilo ---
$ python -m pytest -v
tests/test_api_video_gop.py ... 21 PASSED
tests/test_video_gop.py ... 12 PASSED
services/video_gop.py            44      1    98%   95
TOTAL                          1092      6    99%
Required test coverage of 70% reached. Total coverage: 99.45%
======================= 575 passed, 1 skipped in 12.31s ========================
$ flake8 app services tests
(sin errores)

# --- Local (uvicorn --port 8000, ffmpeg 9.1 del Mac) ---
$ curl -F "file=@media/bbb_20s.mp4" localhost:8000/video/gop
gop original: HTTP 200 32639 B 0.098303s
IPPPPPPPPPPPIPPPPPPPPPPPIPPPPP {'I': {'count': 40, 'avg_size': 15829.0, ...}, 'P': {'count': 440, 'avg_size': 2289.1, ...}, 'B': {'count': 0, 'avg_size': None, ...}}
$ curl -F "file=@media/bbb_20s.mp4" -F g=12 -F bf=2 localhost:8000/video/gop-encode
gop-encode g=12 bf=2: HTTP 200 video/mp4 1051475 B 0.248374s
$ curl ... -F g=0 -F bf=2 ...   {"detail":[{"type":"greater_than_equal","loc":["body","g"],...}]}  HTTP 422
$ curl ... -F g=12 -F bf=20 ... {"detail":[{"type":"less_than_equal","loc":["body","bf"],...}]}   HTTP 422
$ curl -F "file=@media/no_video.txt" .../video/gop          {"detail":"El archivo no es un vídeo válido o está corrupto."} HTTP 400
$ curl -F "file=@media/no_video.txt" -F g=12 -F bf=2 .../video/gop-encode   (mismo 400)
(uvicorn parado al acabar)

# --- Docker (docker compose up --build -d) ---
encode g12_bf0: HTTP 200 video/mp4 1089664 B 2.339640s
encode g12_bf2: HTTP 200 video/mp4 1051697 B 2.627482s
encode g48_bf2: HTTP 200 video/mp4 843713 B 3.089633s
encode g250_bf3: HTTP 200 video/mp4 770979 B 3.094021s
gop original: HTTP 200 32639 B 0.574810s
gop g12_bf0: HTTP 200 32310 B 0.602578s
gop g12_bf2: HTTP 200 32289 B 0.612747s
gop g48_bf2: HTTP 200 32137 B 0.602962s
gop g250_bf3: HTTP 200 32075 B 0.587790s
no_video.txt -> 400 en los dos endpoints; g=601 -> 422
gop bbb.mp4 completo: HTTP 200 1006088 B 1.722061s
$ docker compose logs ffmpeg | tail
[worker] 8484d8929d27... empieza ffmpeg (20 argumentos)   termina código=0   (gop-encode)
[worker] af108511f425... empieza ffmpeg (11 argumentos)   termina código=0   (check_video)
[worker] 5439b36e4651... empieza ffprobe (10 argumentos)  termina código=0   (/video/gop)
[worker] 12389c4e7483... empieza ffprobe (10 argumentos)  termina código=1   (no_video.txt)
$ docker compose run --rm api pytest -q tests/test_video_gop.py tests/test_api_video_gop.py --no-cov
31 passed, 2 skipped in 4.15s   (los 2 skip: tests del service con ffmpeg local; la imagen de la API no lo tiene)
$ docker compose down

# --- Salidas comprobadas ---
$ ffprobe -show_entries stream=codec_name,profile,width,height,has_b_frames,nb_frames
ex9_g12_bf0.mp4:  h264,High,320,180,0,480
ex9_g250_bf3.mp4: h264,High,320,180,2,480
Fotogramas de t = 10 s de g12_bf0 y g250_bf3 (media/ex9_*_t10.png), mirados con Read:
el prado con los árboles de BBB, se ven bien, sin artefactos visibles a 320x180.
```

## Ejercicio 10 – Prompt battle

> Pick one endpoint and generate it with 2 different AIs (ChatGPT, Claude, Gemini…). Compare: does it work? Lines of code? Tests passing? Time spent fixing it? Deliver: comparison table + your verdict

La tabla y el veredicto están en [`S2/ex10/README.md`](S2/ex10/README.md). Las IAs son **Gemini** (Helium High) y **Claude Opus**, con **Claude Haiku** como tercera referencia. Se lanzaron como agentes autónomos con el mismo prompt sobre copias del repo sin historial, en el estado tras el ex5 (`0c9ade5`). La primera versión solo comparaba Opus y Haiku; Gemini se añadió después para tener IAs de dos empresas.

### Prompt

El mismo para los tres modelos; solo cambia `{DIR}`, la carpeta de cada uno. También está en `S2/ex10/prompt.md`.

~~~~markdown
# S2 "MPEG-4 Lab" – Prompt battle: genera el endpoint POST /video/tracks

Trabajas en el repo `{DIR}` (y solo ahí). Es una API FastAPI "JPEG as a Service" que ya tiene endpoints de imagen y de vídeo; el vídeo lo procesa un contenedor/worker de FFmpeg a través de `services/ffmpeg_runner.py`. **Lee primero `CLAUDE.md`**: ahí están la estructura, el estilo de código y el formato de los commits.

## Enunciado del profe

> **Track counter.** Create an endpoint that reads an MP4 and says how many tracks it contains. And the type and codec of each track.

## Qué quiero

- `POST /video/tracks` en `app/routers/video.py`, que recibe el archivo en el campo `file` (multipart), como los demás `/video/*`.
- La lógica en un service nuevo `services/video_tracks.py`, usando `run_ffprobe` (ya existe) con `-show_streams` en JSON. Reutiliza lo que puedas de `services/video_info.py` sin duplicar código (si refactorizas algo, que sus tests sigan pasando).
- Respuesta con `response_model` (en `app/schemas.py`) con **exactamente** esta forma:

```json
{
  "total": 3,
  "by_type": {"video": 1, "audio": 2},
  "tracks": [
    {"index": 0, "type": "video", "codec": "h264", "codec_long_name": "H.264 / AVC / MPEG-4 AVC / MPEG-4 part 10",
     "language": null, "title": null, "channels": null, "width": 320, "height": 180},
    {"index": 1, "type": "audio", "codec": "aac", "codec_long_name": "AAC (Advanced Audio Coding)",
     "language": "spa", "title": null, "channels": 1, "width": null, "height": null}
  ]
}
```

  - Cada pista lleva siempre los 9 campos; los que no aplican van a `null` (`channels` solo en audio, `width`/`height` solo en vídeo).
  - `language`: el tag `language` de la pista; `null` si no tiene o si es `"und"`.
  - `title`: el tag `title` de la pista (si no hay, `null`).
  - `by_type`: cuántas pistas hay de cada tipo, solo los tipos presentes.
- Errores como en `/video/info`: archivo que no es un vídeo válido (texto, bytes aleatorios, vacío) → `400` con `{"detail": ...}`; sin archivo → `422`; los fallos/timeouts del worker como ya hace `/video/info`.
- Tests con vídeos sintéticos (mira `tests/helpers.py` y `tests/conftest.py`, p. ej. la fixture `ffmpeg_de_verdad`): al menos un MP4 con 1 vídeo + 2 audios, uno sin audio, y los errores. Nada de Big Buck Bunny: en este entorno no hay vídeos en `media/` ni Docker; usa solo vídeos sintéticos y el ffmpeg/ffprobe local.

## Reglas

- `python -m pytest -q` y `flake8 app services tests` tienen que pasar al terminar. Ojo: **antes de empezar ya falla un test**, `tests/test_video_container.py::test_mp4_con_cuatro_pistas`, por la versión de ffmpeg de este entorno; no es tuyo, no lo toques.
- No toques `README.md`, `PROMPTS.md`, `S2_RESULTS.md` ni `agent_logs/`: solo código y tests.
- Commits pequeños con el formato de `CLAUDE.md` en la rama `main` de este repo (no hay remoto: no hagas push).
- No uses internet ni mires otros directorios fuera de `{DIR}`.
- Hazlo tú solo de principio a fin, sin preguntar nada.

Al terminar, responde con: (1) qué has hecho y la lista de commits, (2) la salida final de `pytest -q` (última línea) y de `flake8`, (3) dudas o cosas que no te convencen.
~~~~

### Qué hizo la IA

- **Gemini** (9 min 40 s, 4 commits; resumen en `agent_logs/ex10_gemini.md`):
  - Crea `services/video_tracks.py`, reutilizando `probe()`, `a_int` y `texto` de `video_info`. Añade a `probe()` la opción `show_format`.
  - El endpoint copia el flujo de lectura y errores de `/video/info`.
  - Escribe 22 tests y un helper `generar_video_multipista`.
  - El título lo lee de `title` o, si no hay, de `name`. Un WAV da 200 con 1 pista de audio.
  - No tenía `pytest` ni `flake8` y avisó de que no había podido ejecutarlos.
  - Código: `S2/ex10/gemini.patch`.
- **Opus** (4 min 49 s, 4 commits; log en `agent_logs/ex10_opus.md`):
  - Crea `services/video_tracks.py`, reutilizando `probe()`, `a_int` y `texto` de `video_info` (las hace públicas en un `refactor:`).
  - Saca el flujo de `/video/info` a `_leer_con_ffprobe`, en otro `refactor:`, y lo reutiliza en `/video/tracks`.
  - Añade los esquemas `TrackOut` y `VideoTracksOut`.
  - Escribe 27 tests y un helper `generar_video_multipista`.
  - El título lo lee de `title` o, si no hay, de `name`. Un archivo sin vídeo da 400.
  - Código: `S2/ex10/opus.patch`.
- **Haiku** (3 min 4 s, 3 commits; log en `agent_logs/ex10_haiku.md`):
  - Crea `services/video_tracks.py` (`probe_streams`, `summarize_tracks`, `get_tracks`), reutilizando `a_int` y `texto` de `video_info` (también en un `refactor:`).
  - El endpoint copia el flujo de lectura y errores de `/video/info` en lugar de compartirlo.
  - Escribe 29 tests.
  - El título lo lee solo de `title`. Un WAV da 200 con 1 pista de audio.
  - Código: `S2/ex10/haiku.patch`.

### Qué tuve que arreglar a mano

- Nada en ninguno de los tres: pasan sus tests, flake8 y los 8 tests ocultos tal cual los entregaron (con ffmpeg 8.1).
- No he mezclado ninguna de las tres versiones con el repo: el `/video/tracks` que se entrega sigue siendo el del ex6. Las tres implementaciones están como patch en `S2/ex10/` por si se quieren aplicar sobre `0c9ade5` (`git am`).
- El prompt fija el contrato JSON exacto (nombres de los campos), para poder pasar los mismos tests ocultos a los tres. Por eso salen tan parecidos; lo comento en el veredicto.

### Cómo lo he verificado

```
# Mismo punto de partida, sin historial (no pueden ver la solución del ex6)
$ git archive 0c9ade5 | tar -x -C battle/<modelo> && git init && git commit -m "base"
$ python -m pytest -q          # base: 1 failed, 481 passed (el fallo es el de ffmpeg 6.1 del ex5)

# Los tests ocultos son alcanzables: los pasa el /video/tracks del ex6
$ pytest -q tests/test_hidden_tracks.py      # sobre Julio-Caballero
8 passed

# Medición de cada modelo (mismo script para los dos)
opus : codigo +320 -54 · tests +430 · flake8 OK · 1 failed, 508 passed · propios 27 passed · ocultos 8 passed
haiku: codigo +264 -22 · tests +394 · flake8 OK · 1 failed, 510 passed · propios 29 passed · ocultos 8 passed

# Prueba real con uvicorn (FFMPEG_MODE=local) y curl
$ curl -F file=@bbb_like_container.mp4 localhost:8077/video/tracks
opus : HTTP 200 · total 4 · {"video":1,"audio":3} · h264, aac, mp3, ac3 · canales None/1/2/2
haiku: HTTP 200 · idéntico
$ curl -F file=@audio.wav localhost:8077/video/tracks
opus : HTTP 400 {"detail":"El archivo no tiene ninguna pista de vídeo."}
haiku: HTTP 200 total 1 {"audio":1} pcm_s16le
$ curl -F file=@bbb_like_container.mp4 localhost:8077/video/info   -> HTTP 200 en los dos

# Título como lo da el ffprobe del Mac (tag "name"), con JSON escrito a mano
opus : "AAC mono"
haiku: None

# --- Los tres otra vez, con ffmpeg 8.1 (git am de cada patch sobre 0c9ade5) ---
gemini: codigo +257 -29 · tests +493 · flake8 OK · 503 passed, 1 skipped · propios 22 passed · ocultos 8 passed
opus  : codigo +320 -54 · tests +430 · flake8 OK · 508 passed, 1 skipped · propios 27 passed · ocultos 8 passed
haiku : codigo +264 -22 · tests +394 · flake8 OK · 510 passed, 1 skipped · propios 29 passed · ocultos 8 passed
# Con ffmpeg 6.1: gemini 3 failed, 500 passed (el del ex5 y 2 propios que
# comprueban el título: ffmpeg 6.1 no lo devuelve)

# Títulos de un MP4 con 1 vídeo + 3 audios titulados (uvicorn + curl)
gemini: None, "AAC mono", "MP3 estéreo", "AC3 estéreo"
opus  : None, "AAC mono", "MP3 estéreo", "AC3 estéreo"
haiku : None, None, None, None
# WAV: gemini HTTP 200 total 1 · opus HTTP 400 · haiku HTTP 200 total 1
```
