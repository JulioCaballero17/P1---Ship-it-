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
