# S2 – Ejercicio 3: Chroma subsampling (trabajador)

---

## ❯ Mensaje del orquestador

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

*Sesión `fdc2c6b6-e9d4-48e5-bb55-865adf8b9208` · modelo `claude-opus-5-5` · permisos `auto`*

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat app/routers/video.py services/video_resize.py && grep -n "ChromaMode" -A8 app/schemas.py && ls tests services screenshots/s2 && ls media && git log --oneline | head -12
```

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat tests/test_video_resize.py && grep -n "video" -i tests/test_*.py | grep -v test_video_resize | head -30 && cat tests/conftest.py | head -80
```

<details><summary>resultado</summary>

```text
"""Router de vídeo (S2 – MPEG-4 Lab): ``POST /video/resize``.

Aquí irán todos los endpoints de vídeo del S2. Igual que ``image.py``, el
router no monta comandos de ffmpeg (eso es ``services/video_resize.py``):

1. Lee la subida; si está vacía -> 400.
2. La guarda en la carpeta de ``ffmpeg_work_dir()`` con un nombre fijo.
3. Comprueba con ffmpeg que es un vídeo (``check_video``); si no -> 400.
4. Cambia la resolución (``resize_video``) y devuelve el MP4.
5. Si ffmpeg falla, no está instalado o el worker no responde -> 500.

Límites (punto abierto de ``CLAUDE.md``, decidido en el ex2: NO se
cambian). Se mantienen los de las imágenes de la P1:

- **20 MB por petición** (``MAX_UPLOAD_BYTES``, middleware ``LimiteCuerpo``
  de ``app/limites.py``): un vídeo más grande recibe 413 antes de llegar
  aquí. Big Buck Bunny entero (``media/bbb.mp4``, ~62 MB) NO cabe; para
  probar se usa un recorte de 20 s (``media/bbb_20s.mp4``, ~2 MB), que es
  también el vídeo con el que trabaja el resto del S2.
- **30 s de espera al worker** (``FFMPEG_TIMEOUT``) por cada ejecución de
  ffmpeg. Por eso la salida es como mucho 960x540 (ver ``ANCHO_MAX`` y
  ``ALTO_MAX``): es lo más grande que, con el recorte de 20 s, se codifica
  con holgura en el contenedor de FFmpeg (1 CPU).
- Como mucho ``MAX_PESADAS`` peticiones pesadas a la vez (503 si no).

``comprobar_pixeles`` (el límite de 4 megapíxeles de las imágenes) no se
usa: Pillow no abre un vídeo, así que no haría nada. El tamaño de SALIDA
está limitado por ``width`` <= 960 y ``height`` <= 540.

Fuentes:
… (331 líneas más)
```

</details>

<details><summary>resultado</summary>

```text
"""Tests de services.video_resize (S2, ex2: cambiar la resolución).

Dos tipos, como en ``test_resize.py``:

- **Con ``subprocess.run`` parcheado**: comprueban EXACTAMENTE qué comando
  de ffmpeg se monta, sin necesitar ffmpeg.
- **Con ffmpeg de verdad** (skip si no está instalado): generan vídeos
  sintéticos con ``testsrc`` + ``sine`` (nunca Big Buck Bunny) y miran el
  resultado con ``ffmpeg -i`` (sin ffprobe: no está decidido cómo se
  ejecuta, ver CLAUDE.md).

Fuentes:
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - ``skipif`` + ``shutil.which``:
      https://docs.pytest.org/en/stable/how-to/skipping.html
    - ``ffmpeg -i`` sin salida describe los streams en el stderr:
      https://ffmpeg.org/ffmpeg.html#Main-options
"""

import re
import shutil
import subprocess
from pathlib import Path
from unittest import mock

import pytest

from services.ffmpeg_runner import FFmpegError
from services.video_resize import check_video, resize_video
… (252 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat tests/test_api_video.py && cat tests/helpers.py | sed -n '1,200p' | grep -n "def \|ffprobe" ; sed -n 83,100p app/schemas.py; grep -n "ffmpeg_de_verdad" -A12 tests/conftest.py | head -30; grep -n "^#\|^##" PROMPTS.md | tail -20; ls S2_RESULTS.md 2>/dev/null && grep -n "^#" S2_RESULTS.md
```

<details><summary>resultado</summary>

```text
"""Tests de POST /video/resize (S2, ex2).

Como en ``test_api_image.py``:

- **Con ffmpeg de verdad** (fixture ``ffmpeg_de_verdad``): en local usan el
  ffmpeg instalado; dentro de ``docker compose run api pytest`` el vídeo
  sintético, el resize y las comprobaciones los hace el contenedor de
  FFmpeg por el volumen compartido. Si no hay ninguno, skip.
- **Con el service parcheado** (``monkeypatch``): para provocar los
  errores de ffmpeg (500) sin depender de él.

Los vídeos son sintéticos (``testsrc`` + ``sine``), nunca Big Buck Bunny.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - Subir archivos con TestClient (``files=``, ``data=``):
      https://www.python-httpx.org/quickstart/#sending-multipart-file-uploads
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
    - Firma de un MP4 (caja ``ftyp`` al principio): ISO/IEC 14496-12,
      https://en.wikipedia.org/wiki/ISO_base_media_file_format
"""

import pytest

from services.ffmpeg_runner import FFmpegError, FFmpegTimeoutError
from tests.helpers import generar_video, tamano_del_video, tiene_audio

URL = "/video/resize"


… (183 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 40,120p tests/helpers.py; sed -n 2360,2520p PROMPTS.md; ls; grep -n "video" README.md | head
```

<details><summary>resultado</summary>

```text
# Fuentes:
#   - testsrc (fuentes de vídeo):
#     https://ffmpeg.org/ffmpeg-filters.html#Video-Sources
#   - sine: https://ffmpeg.org/ffmpeg-filters.html#sine
#   - lavfi: https://ffmpeg.org/ffmpeg-devices.html#lavfi


def generar_video(ancho: int = 64, alto: int = 48, segundos: int = 1,
                  audio: bool = True) -> bytes:
    """Genera un MP4 sintético (H.264 y, si ``audio``, AAC) y devuelve sus
    bytes.

    Args:
        ancho: Ancho en píxeles.
        alto: Alto en píxeles.
        segundos: Duración.
        audio: Si lleva una pista de audio (un seno de 440 Hz).

    Returns:
        Los bytes del MP4.
    """
    with ffmpeg_work_dir() as carpeta:
        salida = carpeta / "sintetico.mp4"
        args = ["-y", "-f", "lavfi", "-i",
                f"testsrc=size={ancho}x{alto}:rate=10:duration={segundos}"]
        if audio:
            args += ["-f", "lavfi", "-i",
                     f"sine=frequency=440:duration={segundos}"]
        args += ["-c:v", "libx264", "-pix_fmt", "yuv420p"]
        if audio:
… (206 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 1,200p services/chroma.py | grep -n "import\|def \|PIX\|444\|dict" ; grep -n "chroma" -i app/routers/image.py | head -20
```

<details><summary>resultado</summary>

```text
49:importa de ``services.resize``).
52:from pathlib import Path
57:from services.ffmpeg_runner import run_ffmpeg
61:#   yuv444p: Y, U y V a resolución completa (no se pierde croma).
64:PIX_FMTS: dict[str, str] = {
65:    "4:4:4": "yuv444p",
71:def subsample_chroma(input_path: str | Path, output_path: str | Path,
87:            :data:`PIX_FMTS`).
105:    if mode not in PIX_FMTS:
108:            f"(usa uno de {', '.join(PIX_FMTS)})"
110:    pix_fmt = PIX_FMTS[mode]
1:"""Router de imagen: ``POST /image/resize`` y ``POST /image/chroma``.
7:``services/chroma.py`` los montan y ejecutan. El router solo:
55:from app.schemas import ChromaMode
56:from services.chroma import subsample_chroma
60:# prefix="/image": las rutas quedan como /image/resize y /image/chroma.
222:@router.post("/chroma", response_class=Response, responses=RESPUESTA_PNG)
223:def chroma_image(
226:    mode: Annotated[ChromaMode, Form(description="Submuestreo de croma: "
247:        lambda entrada, salida: subsample_chroma(entrada, salida, mode.value))
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 55,125p services/chroma.py; sed -n 215,260p app/routers/image.py; ffmpeg -version | head -1
```

<details><summary>resultado</summary>

```text
# re-exportada en services.resize) si falla: así la API puede capturar
# "cualquier fallo de ffmpeg" con un solo tipo.
from services.ffmpeg_runner import run_ffmpeg

# Modo de submuestreo (como lo escribimos en clase) -> formato de píxel
# planar de 8 bits de FFmpeg:
#   yuv444p: Y, U y V a resolución completa (no se pierde croma).
#   yuv422p: U y V a la mitad de ANCHO (misma altura).
#   yuv420p: U y V a la mitad de ancho Y de alto (1/4 de las muestras).
PIX_FMTS: dict[str, str] = {
    "4:4:4": "yuv444p",
    "4:2:2": "yuv422p",
    "4:2:0": "yuv420p",
}


def subsample_chroma(input_path: str | Path, output_path: str | Path,
                     mode: str) -> Path:
    """Pasa una imagen por el submuestreo de croma ``mode`` y la guarda en
    un formato visible (PNG RGB).

    Ejecuta (en una sola línea)::

        ffmpeg -y -i <input_path> -vf format=<pix_fmt>,format=rgb24
            <output_path>

    Args:
        input_path: Ruta de la imagen de entrada (cualquier formato que lea
            ffmpeg: JPEG, PNG...).
        output_path: Ruta de salida; con extensión ``.png`` ffmpeg guarda
… (73 líneas más)
```

</details>

⏺ Voy a crear `services/video_chroma.py` (reutilizando `PIX_FMTS` de `services/chroma.py`), después el endpoint y los tests.

**🔧 Write**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/services/video_chroma.py

"""Cambiar el submuestreo de croma de un vídeo con FFmpeg. S2, ex3.

La salida es SIEMPRE un MP4 con vídeo H.264 (``libx264``) en el formato de
píxel del modo pedido y, si la entrada tiene audio, el primer audio
recodificado a AAC:

======  ===========  =====================================================
Modo    ``pix_fmt``  Croma (U y V) respecto a la luma (Y)
======  ===========  =====================================================
4:4:4   yuv444p      resolución completa: 3 muestras por píxel
4:2:2   yuv422p      mitad de ancho, mismo alto: 2 muestras por píxel
4:2:0   yuv420p      mitad de ancho y de alto: 1,5 muestras por píxel
======  ===========  =====================================================

Los formatos son los mismos que en ``POST /image/chroma`` (P1, ex4), así
que se reutiliza su tabla :data:`services.chroma.PIX_FMTS`.

Comparación justa: en los tres modos el comando es IDÉNTICO salvo
``-pix_fmt``. Mismo encoder (``libx264``), mismo preset (``medium``) y
misma calidad (``-crf 23``, los valores por defecto de libx264, puestos a
mano para que se vea que son iguales). Así la diferencia de tamaño solo
viene del croma.

Perfiles de H.264: el perfil (qué herramientas puede usar el decodificador)
depende del croma. ``yuv420p`` -> High; ``yuv422p`` -> High 4:2:2;
``yuv444p`` -> High 4:4:4 Predictive. libx264 elige el perfil solo según
el ``pix_fmt``. Los dos últimos son perfiles "profesionales": la mayoría de
navegadores y móviles (que decodifican por hardware solo 4:2:0) NO los
reproducen. VLC o ffplay sí.

Tamaños impares: en 4:2:0 (y en 4:2:2 para el ancho) el croma va en
bloques de 2 píxeles, así que libx264 no codifica un vídeo de ancho o alto
impar en esos modos: ffmpeg falla y la API da 500. No se recorta ni se
escala para no tocar nada más que el croma (ver ``PROMPTS.md``, ex3,
Decisiones).

Este módulo no comprueba nada de HTTP: lo hace ``app/routers/video.py``.
Para saber si el archivo es un vídeo se usa ``check_video`` del ex2
(``services/video_resize.py``).

… (80 líneas más)
```

<details><summary>resultado</summary>

```text
File created successfully at: /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/services/video_chroma.py (file state is current in your context — no need to Read it back)
```

</details>

⏺ Ahora el router: saco el flujo común (leer → comprobar → procesar) a un helper para que `/resize` y `/chroma` lo compartan.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python - <<'EOF'
from pathlib import Path
p = Path("app/routers/video.py")
s = p.read_text()

s = s.replace('''"""Router de vídeo (S2 – MPEG-4 Lab): ``POST /video/resize``.

Aquí irán todos los endpoints de vídeo del S2. Igual que ``image.py``, el
router no monta comandos de ffmpeg (eso es ``services/video_resize.py``):

1. Lee la subida; si está vacía -> 400.
2. La guarda en la carpeta de ``ffmpeg_work_dir()`` con un nombre fijo.
3. Comprueba con ffmpeg que es un vídeo (``check_video``); si no -> 400.
4. Cambia la resolución (``resize_video``) y devuelve el MP4.
5. Si ffmpeg falla, no está instalado o el worker no responde -> 500.
''', '''"""Router de vídeo (S2 – MPEG-4 Lab): ``POST /video/resize`` (ex2) y
``POST /video/chroma`` (ex3).

Aquí irán todos los endpoints de vídeo del S2. Igual que ``image.py``, el
router no monta comandos de ffmpeg (eso es ``services/video_resize.py`` y
``services/video_chroma.py``). Los dos endpoints siguen el mismo flujo
(``_procesar_video``):

1. Lee la subida; si está vacía -> 400.
2. La guarda en la carpeta de ``ffmpeg_work_dir()`` con un nombre fijo.
3. Comprueba con ffmpeg que es un vídeo (``check_video``); si no -> 400.
4. Lo procesa (resolución o croma) y devuelve el MP4.
5. Si ffmpeg falla, no está instalado o el worker no responde -> 500.
''')

s = s.replace('''from typing import Annotated
''', '''from pathlib import Path
from typing import Annotated, Callable
''')
s = s.replace('''from app.limites import limitar_concurrencia
''', '''from app.limites import limitar_concurrencia
from app.schemas import ChromaMode
''')
s = s.replace('''from services.video_resize import check_video, resize_video
''', '''from services.video_chroma import change_video_chroma
from services.video_resize import check_video, resize_video
''')

old_err_start = s.index("def _error_500")
old_err_end = s.index('@router.post("/resize"')
s = s[:old_err_start] + '''def _error_500(error: Exception, accion: str) -> HTTPException:
    """Traduce un fallo de ffmpeg (o del worker) en un 500 con un mensaje
    claro, como en ``image.py``.

    Args:
        error: La excepción que ha lanzado el service.
        accion: Qué estaba haciendo ffmpeg, para el mensaje (p. ej.
            ``"cambiar la resolución del vídeo"``).

    Returns:
        La ``HTTPException`` 500 que hay que lanzar.
    """
    # FFmpegTimeoutError va ANTES porque es una subclase de FFmpegError.
    if isinstance(error, FFmpegTimeoutError):
        detalle = ("El worker de ffmpeg no responde (timeout). ¿Está "
                   "arrancado el contenedor de ffmpeg?")
    elif isinstance(error, FileNotFoundError):
        detalle = "ffmpeg no está instalado en la máquina donde corre la API."
    else:
        detalle = f"ffmpeg falló al {accion}."
    return HTTPException(status_code=500, detail=detalle)


def _procesar_video(file: UploadFile,
                    procesar: Callable[[Path, Path], object],
                    accion: str) -> Response:
    """Flujo común de los endpoints de vídeo: leer, comprobar, procesar
    con ffmpeg y devolver el MP4.

    Args:
        file: Vídeo subido.
        procesar: Función ``(entrada, salida)`` del service que escribe el
            MP4 en ``salida``.
        accion: Qué hace ``procesar``, para el mensaje del 500.

    Returns:
        Response: El MP4 (``video/mp4``).

    Raises:
        HTTPException: 400 si el archivo está vacío o no es un vídeo; 500
            si ffmpeg falla, no está instalado o el worker no responde.
    """
    datos = file.file.read()
    if not datos:
        raise HTTPException(status_code=400, detail="El archivo está vacío.")

    with ffmpeg_work_dir() as carpeta:
        # Nombres fijos, nunca el del cliente. La entrada no lleva
        # extensión: ffmpeg detecta el formato mirando el contenido. La
        # salida sí (.mp4 -> contenedor MP4).
        entrada = carpeta / "entrada"
        salida = carpeta / "salida.mp4"
        entrada.write_bytes(datos)

        # 1) ¿Es un vídeo? Un FFmpegError aquí es culpa del archivo -> 400.
        #    Pero si el worker no responde o falta ffmpeg, es nuestro -> 500.
        try:
            check_video(entrada)
        except (FFmpegTimeoutError, FileNotFoundError) as error:
            raise _error_500(error, accion)
        except FFmpegError:
            raise HTTPException(
                status_code=400,
                detail="El archivo no es un vídeo válido o está corrupto.",
            )

        # 2) Procesar. Aquí cualquier fallo es un 500.
        try:
            procesar(entrada, salida)
        except (FFmpegError, FileNotFoundError) as error:
            raise _error_500(error, accion)

        # Leer DENTRO del "with": al salir, la carpeta se borra.
        mp4 = salida.read_bytes()
    return Response(content=mp4, media_type="video/mp4")


''' + s[old_err_end:]

body_start = s.index("    # Endpoint \"def\" (no async)")
s = s[:body_start] + '''    # Endpoint "def" (no async): FastAPI lo ejecuta en un hilo, así que
    # leer el archivo y esperar a ffmpeg no bloquea al resto de la API.
    # lambda: "congela" width y height y deja una función (entrada, salida).
    return _procesar_video(
        file,
        lambda entrada, salida: resize_video(entrada, salida, width, height),
        "cambiar la resolución del vídeo",
    )


@router.post("/chroma", response_class=Response,
             responses=RESPUESTA_MP4_CROMA)
def chroma_video_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo a recodificar "
                                                 "(MP4, MKV, MOV...).")],
    mode: Annotated[ChromaMode, Form(description="Submuestreo de croma: "
                                                 "4:4:4, 4:2:2 o 4:2:0.")],
) -> Response:
    """Recodifica el vídeo en H.264 con el submuestreo de croma elegido y
    lo devuelve en MP4 (y, si tiene audio, AAC).

    Mismo encoder y mismos ajustes en los tres modos (solo cambia el
    ``pix_fmt``: ``yuv444p``, ``yuv422p`` o ``yuv420p``), para poder
    comparar los tamaños. OJO: 4:4:4 y 4:2:2 usan los perfiles High 4:4:4
    Predictive y High 4:2:2 de H.264, que muchos navegadores no
    reproducen (VLC o ffplay sí).

    Args:
        file: Vídeo subido (como mucho 20 MB).
        mode: ``"4:4:4"``, ``"4:2:2"`` o ``"4:2:0"`` (otro valor -> 422).

    Returns:
        Response: El MP4 (``video/mp4``), con la misma resolución.

    Raises:
        HTTPException: 400 si el archivo está vacío o no es un vídeo; 500
            si ffmpeg falla (p. ej. tamaño impar en 4:2:0), no está
            instalado o el worker no responde.
    """
    # mode.value es el texto ("4:2:0"), que es lo que espera el service.
    return _procesar_video(
        file,
        lambda entrada, salida: change_video_chroma(entrada, salida,
                                                    mode.value),
        "cambiar el submuestreo de croma del vídeo",
    )
'''

s = s.replace('''# Límites de ancho y alto.''', '''RESPUESTA_MP4_CROMA = {
    200: {
        "content": {"video/mp4": {}},
        "description": "El vídeo con el croma pedido, en MP4 (H.264 "
                       "yuv444p / yuv422p / yuv420p + AAC).",
    },
}

# Límites de ancho y alto.''')
p.write_text(s)
EOF
sed -n 60,80p app/routers/video.py; tail -80 app/routers/video.py | head -40; flake8 app services tests
```

<details><summary>resultado</summary>

```text
Exit code 1
from services.video_chroma import change_video_chroma
from services.video_resize import check_video, resize_video

# prefix="/video": las rutas quedan como /video/resize.
# tags=["video"]: en /docs salen juntas bajo "video".
# Procesa archivos -> como mucho MAX_PESADAS a la vez (app/limites.py).
router = APIRouter(prefix="/video", tags=["video"],
                   dependencies=[Depends(limitar_concurrencia)])

# Para /docs y /openapi.json: la respuesta 200 es un MP4 (no JSON).
RESPUESTA_MP4 = {
    200: {
        "content": {"video/mp4": {}},
        "description": "El vídeo con la nueva resolución, en MP4 "
                       "(H.264 + AAC).",
    },
}

RESPUESTA_MP4_CROMA = {
    200: {
        "content": {"video/mp4": {}},
        # Leer DENTRO del "with": al salir, la carpeta se borra.
        mp4 = salida.read_bytes()
    return Response(content=mp4, media_type="video/mp4")


@router.post("/resize", response_class=Response, responses=RESPUESTA_MP4)
def resize_video_endpoint(
    file: Annotated[UploadFile, File(description="Vídeo a redimensionar "
… (35 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python - <<'EOF'
from pathlib import Path
p = Path("services/video_chroma.py"); s = p.read_text()
s = s.replace("""    - Formatos de píxel y croma: https://trac.ffmpeg.org/wiki/Chroma%20Subsampling
    - Opción ``-pix_fmt``: https://ffmpeg.org/ffmpeg.html#Advanced-Video-options
""", """    - Formatos de píxel y croma:
      https://trac.ffmpeg.org/wiki/Chroma%20Subsampling
    - Opción ``-pix_fmt``:
      https://ffmpeg.org/ffmpeg.html#Advanced-Video-options
""")
s = s.replace("""    - Opción ``-map`` (y el ``?``): https://ffmpeg.org/ffmpeg.html#Advanced-options
""", """    - Opción ``-map`` (y el ``?``):
      https://ffmpeg.org/ffmpeg.html#Advanced-options
""")
p.write_text(s)
p = Path("app/routers/video.py"); s = p.read_text()
s = s.replace("""# prefix="/video": las rutas quedan como /video/resize.""", """# prefix="/video": las rutas quedan como /video/resize y /video/chroma.""")
s = s.replace("from typing import Annotated, Callable\n", "from typing import Annotated\n").replace("from pathlib import Path\n", "from collections.abc import Callable\nfrom pathlib import Path\n")
p.write_text(s)
EOF
flake8 app services tests && python -m pytest tests/test_api_video.py tests/test_video_resize.py --no-cov -q 2>&1 | tail -3
```

<details><summary>resultado</summary>

```text
...................................                                      [100%]
35 passed in 1.20s
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && sed -n 1,39p tests/helpers.py; tail -5 tests/helpers.py
```

<details><summary>resultado</summary>

```text
"""Funciones de ayuda para los tests de los endpoints (ejercicio 7).

Van aquí y no en conftest.py porque conftest.py es para fixtures: pytest lo
carga él solo, y importarlo a mano desde un test ("from tests.conftest
import ...") lo cargaría dos veces.
Fuente (sección "conftest.py: sharing fixtures across multiple files"):
https://docs.pytest.org/en/stable/reference/fixtures.html
"""

from io import BytesIO

from PIL import Image

from services.ffmpeg_runner import FFmpegError, ffmpeg_work_dir, run_ffmpeg


def imagen_a_bytes(img: Image.Image, formato: str = "PNG") -> bytes:
    """Guarda una imagen de Pillow en memoria y devuelve sus bytes, para
    subirla en un test como si fuera un archivo.

    Args:
        img: La imagen.
        formato: Formato de Pillow ("PNG" por defecto, sin pérdidas).

    Returns:
        Los bytes del archivo.
    """
    buffer = BytesIO()
    img.save(buffer, format=formato)
    return buffer.getvalue()
… (14 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> tests/helpers.py <<'EOF'


# --- S2, ex3: croma de un vídeo ---------------------------------------------

def bytes_por_pixel(mp4: bytes) -> float:
    """Bytes por píxel del primer fotograma SIN comprimir, en el formato
    de píxel con el que está codificado el vídeo.

    ffmpeg decodifica 1 fotograma y lo guarda en crudo (``-f rawvideo``);
    sin ``-pix_fmt`` se queda en el formato del vídeo (yuv444p, yuv422p o
    yuv420p). Dividiendo su tamaño por ancho x alto salen 3, 2 o 1,5
    bytes por píxel. Así se sabe el croma sin ffprobe, y pasa por
    ``run_ffmpeg`` (funciona también con el worker de Docker).

    Args:
        mp4: Bytes del vídeo.

    Returns:
        Bytes por píxel (3.0 = 4:4:4, 2.0 = 4:2:2, 1.5 = 4:2:0).
    """
    ancho, alto = tamano_del_video(mp4)
    with ffmpeg_work_dir() as carpeta:
        entrada = carpeta / "video"
        crudo = carpeta / "fotograma.yuv"
        entrada.write_bytes(mp4)
        run_ffmpeg(["-y", "-i", str(entrada), "-frames:v", "1",
                    "-f", "rawvideo", str(crudo)],
                   context="al sacar un fotograma en crudo")
        return crudo.stat().st_size / (ancho * alto)
EOF
cat > tests/test_video_chroma.py <<'EOF'
"""Tests de services.video_chroma (S2, ex3: croma de un vídeo).

Como ``test_video_resize.py``:

- **Con ``subprocess.run`` parcheado**: comprueban EXACTAMENTE qué comando
  de ffmpeg se monta en cada modo, sin necesitar ffmpeg.
- **Con ffmpeg de verdad** (skip si no está instalado): vídeos sintéticos
  con ``testsrc`` + ``sine`` (nunca Big Buck Bunny); el ``pix_fmt`` y el
  perfil de H.264 se leen con ``ffmpeg -i`` (sin ffprobe, ver CLAUDE.md).

Fuentes:
    - ``unittest.mock.patch``:
      https://docs.python.org/3/library/unittest.mock.html#patch
    - ``skipif`` + ``shutil.which``:
      https://docs.pytest.org/en/stable/how-to/skipping.html
    - ``pytest.mark.parametrize``:
      https://docs.pytest.org/en/stable/how-to/parametrize.html
"""

import shutil
import subprocess
from pathlib import Path
from unittest import mock

import pytest

from services.ffmpeg_runner import FFmpegError
from services.video_chroma import change_video_chroma
from tests.helpers import bytes_por_pixel, generar_video

SUBPROCESS_RUN = "services.ffmpeg_runner.subprocess.run"

hay_ffmpeg = pytest.mark.skipif(shutil.which("ffmpeg") is None,
                                reason="ffmpeg no está instalado")

# modo -> (pix_fmt, perfil de H.264 que elige libx264, bytes por píxel)
MODOS = {
    "4:4:4": ("yuv444p", "High 4:4:4 Predictive", 3.0),
    "4:2:2": ("yuv422p", "High 4:2:2", 2.0),
    "4:2:0": ("yuv420p", "High", 1.5),
}


def _proceso(returncode: int, stderr: str = "") -> subprocess.CompletedProcess:
    """Resultado falso de subprocess.run con el código indicado."""
    return subprocess.CompletedProcess(args=[], returncode=returncode,
                                       stdout="", stderr=stderr)


def _stream_de_video(ruta: Path) -> str:
    """La línea ``Stream #...: Video:`` que escribe ``ffmpeg -i``, p. ej.
    ``Video: h264 (High 4:4:4 Predictive) (avc1 / ...), yuv444p(...)``."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(ruta)],
                       capture_output=True, text=True)
    return next(linea for linea in r.stderr.splitlines()
                if "Stream #" in linea and "Video:" in linea)


# --- Comando (sin ffmpeg) ----------------------------------------------------

@pytest.mark.parametrize("modo", list(MODOS))
@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_comando_igual_en_los_tres_modos_salvo_pix_fmt(mock_run, tmp_path,
                                                       modo):
    """Mismo encoder y mismos ajustes; solo cambia ``-pix_fmt``."""
    entrada = tmp_path / "entrada"
    salida = tmp_path / "salida.mp4"
    assert change_video_chroma(entrada, salida, modo) == salida
    mock_run.assert_called_once()
    assert mock_run.call_args.args[0] == [
        "ffmpeg", "-y", "-i", str(entrada),
        "-map", "0:v:0", "-map", "0:a:0?",
        "-c:v", "libx264", "-preset", "medium", "-crf", "23",
        "-pix_fmt", MODOS[modo][0],
        "-c:a", "aac",
        str(salida),
    ]


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_devuelve_la_ruta_como_path(mock_run, tmp_path):
    """Devuelve un Path aunque la salida se pase como str."""
    salida = str(tmp_path / "salida.mp4")
    assert change_video_chroma("entrada", salida, "4:2:0") == Path(salida)


@pytest.mark.parametrize("modo", ["4:1:1", "420", "", "yuv420p"])
@mock.patch(SUBPROCESS_RUN, return_value=_proceso(0))
def test_modo_invalido_da_value_error_sin_llamar_a_ffmpeg(mock_run, modo):
    """Un modo que no es de los tres -> ValueError y ffmpeg ni se llama."""
    with pytest.raises(ValueError, match="modo de croma no válido"):
        change_video_chroma("entrada", "salida.mp4", modo)
    mock_run.assert_not_called()


@mock.patch(SUBPROCESS_RUN, return_value=_proceso(1, "Invalid data found"))
def test_lanza_error_si_ffmpeg_falla(mock_run, tmp_path):
    """Código != 0 -> FFmpegError con el modo y el motivo."""
    with pytest.raises(FFmpegError, match="código 1") as info:
        change_video_chroma("entrada", tmp_path / "salida.mp4", "4:2:2")
    assert "4:2:2 (yuv422p)" in str(info.value)
    assert "Invalid data found" in str(info.value)


# --- Con ffmpeg de verdad ----------------------------------------------------

@pytest.fixture
def video_con_audio(tmp_path) -> Path:
    """MP4 sintético de 64x48, 1 s, con audio (yuv420p, como BBB)."""
    ruta = tmp_path / "entrada.mp4"
    ruta.write_bytes(generar_video(64, 48, audio=True))
    return ruta


@hay_ffmpeg
@pytest.mark.parametrize("modo", list(MODOS))
def test_real_pix_fmt_perfil_y_audio(video_con_audio, tmp_path, modo):
    """Cada modo sale con su pix_fmt y su perfil de H.264, con audio."""
    pix_fmt, perfil, bpp = MODOS[modo]
    salida = change_video_chroma(video_con_audio, tmp_path / "salida.mp4",
                                 modo)
    video = _stream_de_video(salida)
    assert f"Video: h264 ({perfil})" in video, video
    assert pix_fmt in video
    assert bytes_por_pixel(salida.read_bytes()) == bpp


@hay_ffmpeg
def test_real_sin_audio(tmp_path):
    """Sin audio en la entrada, el "?" de ``-map 0:a:0?`` evita el error."""
    entrada = tmp_path / "mudo.mp4"
    entrada.write_bytes(generar_video(64, 48, audio=False))
    salida = change_video_chroma(entrada, tmp_path / "salida.mp4", "4:4:4")
    assert "yuv444p" in _stream_de_video(salida)


@hay_ffmpeg
def test_real_menos_croma_ocupa_menos(tmp_path):
    """Con los mismos ajustes, 4:4:4 >= 4:2:2 >= 4:2:0 en bytes (testsrc
    tiene mucho color, así que la diferencia se nota)."""
    entrada = tmp_path / "entrada.mp4"
    entrada.write_bytes(generar_video(320, 240, segundos=2, audio=False))
    tamanos = [
        change_video_chroma(entrada, tmp_path / f"{i}.mp4", modo)
        .stat().st_size
        for i, modo in enumerate(MODOS)
    ]
    assert tamanos[0] > tamanos[1] > tamanos[2]


@hay_ffmpeg
def test_real_tamano_impar(tmp_path):
    """Ancho impar: 4:4:4 funciona (no hay bloques de croma), pero 4:2:0
    no se puede (el croma va en bloques de 2x2) -> FFmpegError."""
    entrada = tmp_path / "impar.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                    "testsrc=size=63x48:rate=10:duration=1",
                    "-c:v", "libx264", "-pix_fmt", "yuv444p", str(entrada)],
                   check=True)
    change_video_chroma(entrada, tmp_path / "ok.mp4", "4:4:4")
    with pytest.raises(FFmpegError):
        change_video_chroma(entrada, tmp_path / "mal.mp4", "4:2:0")
EOF
python -m pytest tests/test_video_chroma.py --no-cov -q 2>&1 | tail -15
```

<details><summary>resultado</summary>

```text
        tiene mucho color, así que la diferencia se nota)."""
        entrada = tmp_path / "entrada.mp4"
        entrada.write_bytes(generar_video(320, 240, segundos=2, audio=False))
        tamanos = [
            change_video_chroma(entrada, tmp_path / f"{i}.mp4", modo)
            .stat().st_size
            for i, modo in enumerate(MODOS)
        ]
>       assert tamanos[0] > tamanos[1] > tamanos[2]
E       assert 12080 > 12690

tests/test_video_chroma.py:148: AssertionError
=========================== short test summary info ============================
FAILED tests/test_video_chroma.py::test_real_menos_croma_ocupa_menos - assert...
1 failed, 14 passed in 0.64s
```

</details>

⏺ Hallazgo interesante: con testsrc el 4:4:4 ocupa menos que el 4:2:2. Lo investigo antes de decidir qué afirmar en el test.

**🔧 Bash**

```text
$ cd /tmp && rm -rf chromt && mkdir chromt && cd chromt && ffmpeg -v error -f lavfi -i testsrc=size=320x240:rate=10:duration=2 -c:v libx264 -pix_fmt yuv420p in.mp4 && for p in yuv444p yuv422p yuv420p; do ffmpeg -v error -y -i in.mp4 -c:v libx264 -preset medium -crf 23 -pix_fmt $p o_$p.mp4; echo $p $(stat -f %z o_$p.mp4); done; cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && for p in yuv444p yuv422p yuv420p; do /usr/bin/time -p ffmpeg -v error -y -i media/bbb_20s.mp4 -map 0:v:0 -map 0:a:0? -c:v libx264 -preset medium -crf 23 -pix_fmt $p -c:a aac media/tmp_$p.mp4 2>&1 | grep real; echo $p $(stat -f %z media/tmp_$p.mp4); done
```

<details><summary>resultado</summary>

```text
yuv444p 12080
yuv422p 12690
yuv420p 11082
(eval):1: no matches found: 0:a:0?
stat: media/tmp_yuv444p.mp4: stat: No such file or directory
yuv444p
(eval):1: no matches found: 0:a:0?
stat: media/tmp_yuv422p.mp4: stat: No such file or directory
yuv422p
(eval):1: no matches found: 0:a:0?
stat: media/tmp_yuv420p.mp4: stat: No such file or directory
yuv420p
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python - <<'EOF'
from pathlib import Path
p = Path("tests/test_video_chroma.py"); s = p.read_text()
s = s.replace('''def test_real_menos_croma_ocupa_menos(tmp_path):
    """Con los mismos ajustes, 4:4:4 >= 4:2:2 >= 4:2:0 en bytes (testsrc
    tiene mucho color, así que la diferencia se nota)."""''', '''def test_real_4_2_0_es_el_que_menos_ocupa(tmp_path):
    """Con los mismos ajustes, 4:2:0 es el MP4 más pequeño. Entre 4:4:4 y
    4:2:2 no hay un orden fijo: con este testsrc el 4:4:4 ocupa MENOS que
    el 4:2:2 (12080 vs 12690 bytes en el Mac). En H.264 el tamaño no
    sigue el 3 : 2 : 1,5 de los crudos (ver S2_RESULTS.md, ex3)."""''')
s = s.replace("    assert tamanos[0] > tamanos[1] > tamanos[2]\n",
              "    assert tamanos[2] < min(tamanos[0], tamanos[1])\n")
p.write_text(s)
EOF
python -m pytest tests/test_video_chroma.py --no-cov -q 2>&1 | tail -2
```

<details><summary>resultado</summary>

```text
...............                                                          [100%]
15 passed in 0.62s
```

</details>

⏺ Ahora los tests del endpoint.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat > tests/test_api_video_chroma.py <<'EOF'
"""Tests de POST /video/chroma (S2, ex3).

Como ``test_api_video.py``:

- **Con ffmpeg de verdad** (fixture ``ffmpeg_de_verdad``): en local, el
  ffmpeg instalado; dentro de ``docker compose run api pytest``, el worker
  por el volumen. El croma de la salida se comprueba midiendo los bytes
  por píxel de un fotograma en crudo (``bytes_por_pixel``), que también
  pasa por ``run_ffmpeg``.
- **Con el service parcheado** (``monkeypatch``): para los errores 500.

Los vídeos son sintéticos (``testsrc`` + ``sine``), nunca Big Buck Bunny.

Fuentes:
    - https://fastapi.tiangolo.com/tutorial/testing/
    - Subir archivos con TestClient (``files=``, ``data=``):
      https://www.python-httpx.org/quickstart/#sending-multipart-file-uploads
    - monkeypatch: https://docs.pytest.org/en/stable/how-to/monkeypatch.html
"""

import pytest

from services.ffmpeg_runner import FFmpegError, FFmpegTimeoutError
from tests.helpers import (bytes_por_pixel, generar_video, tamano_del_video,
                           tiene_audio)

URL = "/video/chroma"


def _subir(client, contenido: bytes, mode, nombre: str = "video.mp4"):
    """POST /video/chroma con un archivo y el modo en el formulario."""
    return client.post(URL, files={"file": (nombre, contenido, "video/mp4")},
                       data={"mode": mode})


@pytest.fixture
def mp4_con_audio(ffmpeg_de_verdad) -> bytes:
    """MP4 sintético de 64x48, 1 s, con audio (yuv420p)."""
    return generar_video(64, 48, audio=True)


# --- Con ffmpeg de verdad ----------------------------------------------------

@pytest.mark.parametrize("modo, bpp", [("4:4:4", 3.0), ("4:2:2", 2.0),
                                       ("4:2:0", 1.5)])
def test_chroma_devuelve_mp4_con_el_croma_pedido(client, mp4_con_audio,
                                                 modo, bpp):
    """MP4 del mismo tamaño, con audio, y con 3 / 2 / 1,5 bytes por
    píxel sin comprimir (= yuv444p / yuv422p / yuv420p)."""
    r = _subir(client, mp4_con_audio, modo)
    assert r.status_code == 200
    assert r.headers["content-type"] == "video/mp4"
    assert r.content[4:8] == b"ftyp"
    assert tamano_del_video(r.content) == (64, 48)
    assert tiene_audio(r.content)
    assert bytes_por_pixel(r.content) == bpp


def test_chroma_video_sin_audio(client, ffmpeg_de_verdad):
    """Sin audio en la entrada -> 200 y sin audio en la salida."""
    mudo = generar_video(64, 48, audio=False)
    r = _subir(client, mudo, "4:2:2")
    assert r.status_code == 200
    assert not tiene_audio(r.content)
    assert bytes_por_pixel(r.content) == 2.0


@pytest.mark.parametrize("contenido", [b"esto no es un video",
                                       b"\x00" * 1000],
                         ids=["texto", "ceros"])
def test_archivo_que_no_es_video_da_400(client, ffmpeg_de_verdad,
                                        contenido):
    """Texto o basura -> 400 (culpa del cliente), no 500."""
    r = _subir(client, contenido, "4:2:0", nombre="x.txt")
    assert r.status_code == 400
    assert "no es un vídeo" in r.json()["detail"]


# --- Sin ffmpeg (validación y errores) ---------------------------------------

def test_archivo_vacio_da_400(client):
    """Vacío -> 400 antes de llamar a ffmpeg."""
    r = _subir(client, b"", "4:2:0")
    assert r.status_code == 400
    assert "vacío" in r.json()["detail"]


@pytest.mark.parametrize("modo", ["4:1:1", "420", "yuv420p", ""])
def test_modo_invalido_da_422(client, modo):
    """Un modo que no es del enum ChromaMode -> 422 de FastAPI."""
    r = _subir(client, b"da igual", modo)
    assert r.status_code == 422


def test_falta_el_modo_da_422(client):
    """Falta el campo ``mode`` -> 422."""
    r = client.post(URL, files={"file": ("v.mp4", b"x", "video/mp4")})
    assert r.status_code == 422


def test_el_modo_llega_al_service_como_texto(client, monkeypatch):
    """El router pasa ``mode.value`` ("4:4:4"...) al service."""
    pedidos = []
    monkeypatch.setattr("app.routers.video.check_video", lambda e: None)

    def chroma_falso(entrada, salida, mode):
        pedidos.append(mode)
        salida.write_bytes(b"mp4")

    monkeypatch.setattr("app.routers.video.change_video_chroma",
                        chroma_falso)
    for modo in ["4:4:4", "4:2:2", "4:2:0"]:
        r = _subir(client, b"video", modo)
        assert r.status_code == 200
        assert r.content == b"mp4"
    assert pedidos == ["4:4:4", "4:2:2", "4:2:0"]


@pytest.mark.parametrize("error, texto", [
    (FFmpegError("falló"), "ffmpeg falló al cambiar el submuestreo"),
    (FFmpegTimeoutError("timeout"), "no responde"),
    (FileNotFoundError("ffmpeg"), "no está instalado"),
])
def test_errores_al_cambiar_el_croma_dan_500(client, monkeypatch, error,
                                             texto):
    """Si falla la recodificación, el worker no responde o no hay ffmpeg
    -> 500."""
    def chroma_que_falla(*args, **kwargs):
        raise error

    monkeypatch.setattr("app.routers.video.check_video", lambda e: None)
    monkeypatch.setattr("app.routers.video.change_video_chroma",
                        chroma_que_falla)
    r = _subir(client, b"video", "4:4:4")
    assert r.status_code == 500
    assert texto in r.json()["detail"]


@pytest.mark.parametrize("error, codigo", [
    (FFmpegError("no es un vídeo"), 400),
    (FFmpegTimeoutError("timeout"), 500),
    (FileNotFoundError("ffmpeg"), 500),
])
def test_errores_al_comprobar_el_video(client, monkeypatch, error, codigo):
    """En la comprobación, un fallo de ffmpeg es culpa del archivo (400);
    si el worker no responde o falta ffmpeg, es nuestra (500)."""
    def check_que_falla(entrada):
        raise error

    monkeypatch.setattr("app.routers.video.check_video", check_que_falla)
    r = _subir(client, b"video", "4:2:0")
    assert r.status_code == codigo
EOF
flake8 app services tests && python -m pytest -q 2>&1 | tail -15
```

<details><summary>resultado</summary>

```text
services/color.py              15      0   100%
services/dct.py                37      0   100%
services/dwt.py                23      0   100%
services/ffmpeg_runner.py     111      2    98%   329-331
services/metrics.py            51      0   100%
services/mini_jpeg.py          49      0   100%
services/resize.py              8      0   100%
services/rle.py                20      0   100%
services/video_chroma.py       12      0   100%
services/video_resize.py        9      0   100%
services/zigzag.py             31      0   100%
---------------------------------------------------------
TOTAL                         757      5    99%
Required test coverage of 70% reached. Total coverage: 99.34%
391 passed, 1 skipped in 7.88s
```

</details>

⏺ Todo pasa (391 passed, flake8 limpio). Añado la fila del README y hago los commits.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && python - <<'EOF'
from pathlib import Path
p = Path("README.md"); s = p.read_text()
row = [l for l in s.splitlines() if l.startswith("| `POST /video/resize`")][0]
new = "| `POST /video/chroma` | Recodifica un vídeo en H.264 con el submuestreo de croma elegido (mismos ajustes en los tres modos; 4:4:4 y 4:2:2 no se ven en muchos navegadores) | vídeo (máx. 20 MB) + `mode` (`4:4:4`, `4:2:2` o `4:2:0`) | MP4 (H.264 `yuv444p`/`yuv422p`/`yuv420p` + AAC) |"
s = s.replace(row, row + "\n" + new); p.write_text(s)
EOF
grep -n "curl.*video/resize" README.md | head -3
```

<details><summary>resultado</summary>

```text
(Bash completed with no output)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && T="

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git add services/video_chroma.py && git commit -q -m "feat(services): add video chroma subsampling with libx264$T" && git add app/routers/video.py && git commit -q -m "feat(api): add POST /video/chroma

Extract the shared read/check/encode flow of /video/resize into
_procesar_video so both video endpoints reuse it.$T" && git add tests/helpers.py tests/test_video_chroma.py tests/test_api_video_chroma.py && git commit -q -m "test: add video chroma service and endpoint tests$T" && git add README.md && git commit -q -m "docs: add POST /video/chroma to README$T" && git log --oneline | head -4
```

<details><summary>resultado</summary>

```text
14c8498 docs: add POST /video/chroma to README
7b71cb2 test: add video chroma service and endpoint tests
4c1e05c feat(api): add POST /video/chroma
8abd13b feat(services): add video chroma subsampling with libx264
```

</details>

⏺ Verificación en local con uvicorn y BBB.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && source .venv/bin/activate && (uvicorn app.main:app --port 8000 > /tmp/uvicorn_ex3.log 2>&1 & echo $! > /tmp/uvicorn_ex3.pid) && sleep 3 && for m in 444 422 420; do mode="${m:0:1}:${m:1:1}:${m:2:1}"; curl -s -o media/bbb_20s_chroma_$m.mp4 -w "$mode -> HTTP %{http_code}, %{size_download} bytes, %{time_total} s\n" -F "file=@media/bbb_20s.mp4" -F "mode=$mode" http://localhost:8000/video/chroma; done; echo "no es video" > media/no_video.txt; curl -s -w "\nHTTP %{http_code}\n" -F "file=@media/bbb_20s.mp4" -F "mode=4:1:1" http://localhost:8000/video/chroma; curl -s -w "\nHTTP %{http_code}\n" -F "file=@media/no_video.txt" -F "mode=4:2:0" http://localhost:8000/video/chroma; curl -s -w "\nHTTP %{http_code}\n" -F "file=@media/bbb.mp4" -F "mode=4:2:0" http://localhost:8000/video/chroma; kill $(cat /tmp/uvicorn_ex3.pid); sleep 1; lsof -i :8000 | head -2
```

<details><summary>resultado</summary>

```text
4:4:4 -> HTTP 200, 757895 bytes, 0.329754 s
4:2:2 -> HTTP 200, 821427 bytes, 0.285806 s
4:2:0 -> HTTP 200, 772912 bytes, 0.262409 s
{"detail":[{"type":"enum","loc":["body","mode"],"msg":"Input should be '4:4:4', '4:2:2' or '4:2:0'","input":"4:1:1","ctx":{"expected":"'4:4:4', '4:2:2' or '4:2:0'"}}]}
HTTP 422
{"detail":"El archivo no es un vídeo válido o está corrupto."}
HTTP 400
{"detail": "El archivo es demasiado grande (máximo 20 MB)."}
HTTP 413
```

</details>

⏺ Resultado llamativo: el 4:4:4 ocupa *menos* que el 4:2:0. Lo analizo con ffprobe (bitrate solo de vídeo y opciones de x264 guardadas en el stream).

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && for m in 444 422 420; do f=bbb_20s_chroma_$m.mp4; echo "== $f ($(stat -f %z $f) bytes)"; ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,profile,pix_fmt,width,height,bit_rate -show_entries format=duration,bit_rate -of default=nw=1 $f; ffprobe -v error -select_streams a:0 -show_entries stream=codec_name,bit_rate -of default=nw=1 $f; strings $f | grep -o "x264 - core[^ ]*\|chroma_qp_offset=[-0-9]*\|crf=[0-9.]*" | head -3; done; echo "== original"; ffprobe -v error -select_streams v:0 -show_entries stream=profile,pix_fmt,bit_rate -of default=nw=1 bbb_20s.mp4
```

<details><summary>resultado</summary>

```text
== bbb_20s_chroma_444.mp4 (757895 bytes)
codec_name=h264
profile=High 4:4:4 Predictive
width=320
height=180
pix_fmt=yuv444p
bit_rate=169208
duration=20.010667
bit_rate=302996
codec_name=aac
bit_rate=128098
x264 - core
chroma_qp_offset=4
crf=23.0
== bbb_20s_chroma_422.mp4 (821427 bytes)
codec_name=h264
profile=High 4:2:2
width=320
height=180
pix_fmt=yuv422p
bit_rate=194620
duration=20.010667
bit_rate=328395
codec_name=aac
bit_rate=128098
x264 - core
chroma_qp_offset=-2
crf=23.0
== bbb_20s_chroma_420.mp4 (772912 bytes)
codec_name=h264
… (16 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && for p in yuv444p yuv422p yuv420p; do ffmpeg -v error -y -i bbb_20s.mp4 -t 1 -f rawvideo -pix_fmt $p raw_1s_$p.yuv; echo "$p 1s crudo: $(stat -f %z raw_1s_$p.yuv) bytes, frames=$(( $(stat -f %z raw_1s_$p.yuv) ))"; done; echo; echo "--- experimento: chroma_qp_offset forzado a -2 en los tres ---"; for p in yuv444p yuv422p yuv420p; do ffmpeg -v error -y -i bbb_20s.mp4 -an -c:v libx264 -preset medium -crf 23 -x264-params chroma-qp-offset=-2 -pix_fmt $p exp_off_$p.mp4; echo "$p $(stat -f %z exp_off_$p.mp4) bytes  $(strings exp_off_$p.mp4 | grep -o 'chroma_qp_offset=[-0-9]*')"; done; echo "--- solo vídeo, ajustes por defecto ---"; for p in yuv444p yuv422p yuv420p; do ffmpeg -v error -y -i bbb_20s.mp4 -an -c:v libx264 -preset medium -crf 23 -pix_fmt $p exp_def_$p.mp4; echo "$p $(stat -f %z exp_def_$p.mp4) bytes"; done
```

<details><summary>resultado</summary>

```text
yuv444p 1s crudo: 4147200 bytes, frames=4147200
yuv422p 1s crudo: 2764800 bytes, frames=2764800
yuv420p 1s crudo: 2073600 bytes, frames=2073600

--- experimento: chroma_qp_offset forzado a -2 en los tres ---
yuv444p 452719 bytes  chroma_qp_offset=2
yuv422p 532603 bytes  chroma_qp_offset=-4
yuv420p 473128 bytes  chroma_qp_offset=-4
--- solo vídeo, ajustes por defecto ---
yuv444p 428795 bytes
yuv422p 492327 bytes
yuv420p 443812 bytes
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && ffmpeg -v error -y -i bbb_20s.mp4 -an -c:v libx264 -preset medium -crf 23 -x264-params chroma-qp-offset=-6 -pix_fmt yuv444p exp_eq_yuv444p.mp4; echo "yuv444p (offset efectivo igual que 4:2:0) $(stat -f %z exp_eq_yuv444p.mp4) bytes $(strings exp_eq_yuv444p.mp4 | grep -o 'chroma_qp_offset=[-0-9]*')"; for m in 444 422 420; do ffmpeg -v error -y -ss 10 -i bbb_20s_chroma_$m.mp4 -frames:v 1 ../screenshots/s2/ex3_chroma_$m.png; done; ffmpeg -v error -y -ss 10 -i bbb_20s.mp4 -frames:v 1 frame_original_10s.png; ls -la ../screenshots/s2/
```

<details><summary>resultado</summary>

```text
yuv444p (offset efectivo igual que 4:2:0) 536405 bytes chroma_qp_offset=-2
total 1680
drwxr-xr-x@ 6 juliocaballerocarrion  staff     192 Dec 21 16:58 .
drwxr-xr-x@ 7 juliocaballerocarrion  staff     224 Dec 21 16:32 ..
-rw-r--r--@ 1 juliocaballerocarrion  staff  580691 Dec 21 16:36 ex2_docs_video_resize.png
-rw-r--r--@ 1 juliocaballerocarrion  staff   87300 Dec 21 16:58 ex3_chroma_420.png
-rw-r--r--@ 1 juliocaballerocarrion  staff   91701 Dec 21 16:58 ex3_chroma_422.png
-rw-r--r--@ 1 juliocaballerocarrion  staff   93356 Dec 21 16:58 ex3_chroma_444.png
```

</details>

⏺ Con el mismo `chroma_qp_offset` efectivo el orden ya es el de la teoría (4:4:4 > 4:2:2 > 4:2:0). Miro los fotogramas.

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/screenshots/s2/ex3_chroma_444.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/screenshots/s2/ex3_chroma_422.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

**🔧 Read**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/screenshots/s2/ex3_chroma_420.png
```

<details><summary>resultado</summary>

```text
[image]
```

</details>

⏺ Los tres se ven iguales (como se espera: el original ya era 4:2:0). Lo confirmo con números: PSNR de cada salida frente al original, por plano.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/media" && for m in 444 422 420; do echo -n "$m: "; ffmpeg -hide_banner -i bbb_20s_chroma_$m.mp4 -i bbb_20s.mp4 -lavfi "[0:v]format=yuv444p[a];[1:v]format=yuv444p[b];[a][b]psnr" -f null - 2>&1 | grep -o "PSNR y:.*"; done
```

<details><summary>resultado</summary>

```text
444: PSNR y:40.709937 u:43.801149 v:44.715147 average:42.720208 min:37.957279 max:inf
422: PSNR y:40.826083 u:45.910479 v:46.681606 average:43.638777 min:38.361395 max:inf
420: PSNR y:40.857236 u:44.730500 v:45.408676 average:43.172010 min:37.869753 max:inf
```

</details>

⏺ Ahora Docker.

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && docker compose up --build -d 2>&1 | tail -4 && sleep 5 && for m in 444 422 420; do mode="${m:0:1}:${m:1:1}:${m:2:1}"; curl -s -o media/docker_chroma_$m.mp4 -w "$mode -> HTTP %{http_code}, %{size_download} bytes, %{time_total} s\n" -F "file=@media/bbb_20s.mp4" -F "mode=$mode" http://localhost:8000/video/chroma; done; for m in 444 422 420; do echo "$m: $(ffprobe -v error -select_streams v:0 -show_entries stream=profile,pix_fmt,width,height -of csv=p=0 media/docker_chroma_$m.mp4) audio=$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 media/docker_chroma_$m.mp4)"; done; curl -s -w "\nHTTP %{http_code}\n" -F "file=@media/bbb_20s.mp4" -F "mode=4:1:1" http://localhost:8000/video/chroma; curl -s -w "\nHTTP %{http_code}\n" -F "file=@media/no_video.txt" -F "mode=4:2:0" http://localhost:8000/video/chroma; docker compose logs ffmpeg | tail -9
```

<details><summary>resultado</summary>

```text
 Container practice1-ffmpeg-1 Starting 
 Container practice1-ffmpeg-1 Started 
 Container practice1-api-1 Starting 
 Container practice1-api-1 Started 
4:4:4 -> HTTP 200, 761439 bytes, 3.746368 s
4:2:2 -> HTTP 200, 821649 bytes, 3.517158 s
4:2:0 -> HTTP 200, 773134 bytes, 2.821293 s
444: High 4:4:4 Predictive,320,180,yuv444p audio=aac
422: High 4:2:2,320,180,yuv422p audio=aac
420: High,320,180,yuv420p audio=aac
{"detail":[{"type":"enum","loc":["body","mode"],"msg":"Input should be '4:4:4', '4:2:2' or '4:2:0'","input":"4:1:1","ctx":{"expected":"'4:4:4', '4:2:2' or '4:2:0'"}}]}
HTTP 422
{"detail":"El archivo no es un vídeo válido o está corrupto."}
HTTP 400
ffmpeg-1  | 2026-12-21T15:59:08Z [worker] 7a310688f30e447fb602c2483cd48b86 termina código=0
ffmpeg-1  | 2026-12-21T15:59:08Z [worker] 69787f0bf91b4d588e505c081a3bf209 empieza (18 argumentos)
ffmpeg-1  | 2026-12-21T15:59:11Z [worker] 69787f0bf91b4d588e505c081a3bf209 termina código=0
ffmpeg-1  | 2026-12-21T15:59:11Z [worker] 013ba5551f024f4d972113e763b7dba5 empieza (11 argumentos)
ffmpeg-1  | 2026-12-21T15:59:11Z [worker] 013ba5551f024f4d972113e763b7dba5 termina código=0
ffmpeg-1  | 2026-12-21T15:59:12Z [worker] beac9062a6b848628c2d6fff92fd6817 empieza (18 argumentos)
ffmpeg-1  | 2026-12-21T15:59:14Z [worker] beac9062a6b848628c2d6fff92fd6817 termina código=0
ffmpeg-1  | 2026-12-21T15:59:14Z [worker] 9584e6bf838e4dbe9def1e8afd070548 empieza (11 argumentos)
ffmpeg-1  | 2026-12-21T15:59:14Z [worker] 9584e6bf838e4dbe9def1e8afd070548 termina código=183
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && for m in 444 422 420; do echo "$m video bit_rate=$(ffprobe -v error -select_streams v:0 -show_entries stream=bit_rate -of csv=p=0 media/docker_chroma_$m.mp4)"; done; docker compose run --rm api pytest -q 2>&1 | tail -3; docker compose down 2>&1 | tail -2
```

<details><summary>resultado</summary>

```text
444 video bit_rate=170534
422 video bit_rate=194617
420 video bit_rate=175211
TOTAL                         757      5    99%
Required test coverage of 70% reached. Total coverage: 99.34%
358 passed, 34 skipped in 33.75s
 Network practice1_default Removing 
 Network practice1_default Removed
```

</details>

⏺ Todo verificado en Docker (358 passed, 34 skipped). Escribo `S2_RESULTS.md` y la sección de `PROMPTS.md`.

**🔧 Write**

```text
/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/S2_RESULTS.md

# S2 – MPEG-4 Lab: resultados

## Ejercicio 3 – Chroma subsampling

Endpoint: `POST /video/chroma` (`file` + `mode` = `4:4:4` | `4:2:2` |
`4:2:0`). Devuelve un MP4 con H.264 (`libx264`) en `yuv444p` / `yuv422p` /
`yuv420p` y el audio en AAC. Comando (idéntico en los tres modos salvo
`-pix_fmt`):

```text
ffmpeg -y -i entrada -map 0:v:0 -map 0:a:0? -c:v libx264 -preset medium -crf 23 -pix_fmt <yuv444p|yuv422p|yuv420p> -c:a aac salida.mp4
```

Vídeo de prueba: `media/bbb_20s.mp4` (Big Buck Bunny, 20 s, 320x180,
24 fps, H.264 Constrained Baseline `yuv420p`, 2 054 511 bytes).

### 1. MP4 que devuelve el endpoint (en local, Mac)

```text
$ curl -s -o media/bbb_20s_chroma_444.mp4 -F "file=@media/bbb_20s.mp4" -F "mode=4:4:4" http://localhost:8000/video/chroma
```

| Modo  | Tamaño del MP4 | Bitrate total | Bitrate vídeo | Bitrate audio (AAC) | vs 4:2:0 (vídeo) |
|-------|---------------:|--------------:|--------------:|--------------------:|-----------------:|
| 4:4:4 | 757 895 B      | 303,0 kb/s    | 169,2 kb/s    | 128,1 kb/s          | 0,97 ×           |
| 4:2:2 | 821 427 B      | 328,4 kb/s    | 194,6 kb/s    | 128,1 kb/s          | 1,11 ×           |
| 4:2:0 | 772 912 B      | 309,0 kb/s    | 175,2 kb/s    | 128,1 kb/s          | 1 ×              |

En Docker (worker Alpine, 1 CPU) sale casi lo mismo: 761 439 / 821 649 /
773 134 bytes (vídeo 170,5 / 194,6 / 175,2 kb/s). La pequeña diferencia es
por la versión de libx264 y el número de hilos.

### 2. ffprobe de cada salida

```text
$ ffprobe -v error -select_streams v:0 -show_entries stream=codec_name,profile,pix_fmt,width,height,bit_rate -of default=nw=1 media/bbb_20s_chroma_<m>.mp4
```

| Modo  | codec_name | profile               | pix_fmt | width x height | audio |
|-------|------------|-----------------------|---------|----------------|-------|
… (104 líneas más)
```

<details><summary>resultado</summary>

```text
File created successfully at: /Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-/S2_RESULTS.md (file state is current in your context — no need to Read it back)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && flake8 app services tests; echo "flake8 exit=$?"; python -m pytest -v 2>&1 | grep -E "video_chroma|video_chroma.py|passed|SKIPPED" | tail -40
```

<details><summary>resultado</summary>

```text
flake8 exit=0
tests/test_api_video_chroma.py::test_chroma_devuelve_mp4_con_el_croma_pedido[4:4:4-3.0] PASSED [ 18%]
tests/test_api_video_chroma.py::test_chroma_devuelve_mp4_con_el_croma_pedido[4:2:2-2.0] PASSED [ 19%]
tests/test_api_video_chroma.py::test_chroma_devuelve_mp4_con_el_croma_pedido[4:2:0-1.5] PASSED [ 19%]
tests/test_api_video_chroma.py::test_chroma_video_sin_audio PASSED       [ 19%]
tests/test_api_video_chroma.py::test_archivo_que_no_es_video_da_400[texto] PASSED [ 19%]
tests/test_api_video_chroma.py::test_archivo_que_no_es_video_da_400[ceros] PASSED [ 20%]
tests/test_api_video_chroma.py::test_archivo_vacio_da_400 PASSED         [ 20%]
tests/test_api_video_chroma.py::test_modo_invalido_da_422[4:1:1] PASSED  [ 20%]
tests/test_api_video_chroma.py::test_modo_invalido_da_422[420] PASSED    [ 20%]
tests/test_api_video_chroma.py::test_modo_invalido_da_422[yuv420p] PASSED [ 21%]
tests/test_api_video_chroma.py::test_modo_invalido_da_422[] PASSED       [ 21%]
tests/test_api_video_chroma.py::test_falta_el_modo_da_422 PASSED         [ 21%]
tests/test_api_video_chroma.py::test_el_modo_llega_al_service_como_texto PASSED [ 21%]
tests/test_api_video_chroma.py::test_errores_al_cambiar_el_croma_dan_500[error0-ffmpeg fall\xf3 al cambiar el submuestreo] PASSED [ 22%]
tests/test_api_video_chroma.py::test_errores_al_cambiar_el_croma_dan_500[error1-no responde] PASSED [ 22%]
tests/test_api_video_chroma.py::test_errores_al_cambiar_el_croma_dan_500[error2-no est\xe1 instalado] PASSED [ 22%]
tests/test_api_video_chroma.py::test_errores_al_comprobar_el_video[error0-400] PASSED [ 22%]
tests/test_api_video_chroma.py::test_errores_al_comprobar_el_video[error1-500] PASSED [ 23%]
tests/test_api_video_chroma.py::test_errores_al_comprobar_el_video[error2-500] PASSED [ 23%]
tests/test_metrics.py::test_ssim_igual_que_scikit_image SKIPPED (cou...) [ 78%]
tests/test_video_chroma.py::test_comando_igual_en_los_tres_modos_salvo_pix_fmt[4:4:4] PASSED [ 91%]
tests/test_video_chroma.py::test_comando_igual_en_los_tres_modos_salvo_pix_fmt[4:2:2] PASSED [ 91%]
tests/test_video_chroma.py::test_comando_igual_en_los_tres_modos_salvo_pix_fmt[4:2:0] PASSED [ 91%]
tests/test_video_chroma.py::test_devuelve_la_ruta_como_path PASSED       [ 91%]
tests/test_video_chroma.py::test_modo_invalido_da_value_error_sin_llamar_a_ffmpeg[4:1:1] PASSED [ 92%]
tests/test_video_chroma.py::test_modo_invalido_da_value_error_sin_llamar_a_ffmpeg[420] PASSED [ 92%]
tests/test_video_chroma.py::test_modo_invalido_da_value_error_sin_llamar_a_ffmpeg[] PASSED [ 92%]
tests/test_video_chroma.py::test_modo_invalido_da_value_error_sin_llamar_a_ffmpeg[yuv420p] PASSED [ 92%]
tests/test_video_chroma.py::test_lanza_error_si_ffmpeg_falla PASSED      [ 93%]
… (8 líneas más)
```

</details>

**🔧 Bash**

```text
$ cd "/Users/juliocaballerocarrion/Desktop/Uni/Audio Coding/P1 Ship it/P1---Ship-it-" && cat >> PROMPTS.md <<'EOF'

## Ejercicio 3 – Chroma subsampling

### Prompt

<!-- PROMPT_EX3 -->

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

### Qué tuve que arreglar a mano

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
EOF
git add S2_RESULTS.md screenshots/s2/ex3_chroma_444.png screenshots/s2/ex3_chroma_422.png screenshots/s2/ex3_chroma_420.png && git commit -q -m "docs: add ex3 chroma size comparison and frames

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git add PROMPTS.md && git commit -q -m "docs: add S2 ex3 section to PROMPTS.md

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" && git status --short && git log --oneline | head -7; lsof -i :8000 | head -2
```

<details><summary>resultado</summary>

```text
?? .coverage
4ea946c docs: add S2 ex3 section to PROMPTS.md
4548f7d docs: add ex3 chroma size comparison and frames
14c8498 docs: add POST /video/chroma to README
7b71cb2 test: add video chroma service and endpoint tests
4c1e05c feat(api): add POST /video/chroma
8abd13b feat(services): add video chroma subsampling with libx264
0af06f9 docs: add ex2 agent log, screenshot and manual fixes
```

</details>

⏺ ## 1. Qué he hecho

He añadido `POST /video/chroma`. Recibe un vídeo y un `mode` (`4:4:4`, `4:2:2` o `4:2:0`, del enum `ChromaMode`) y devuelve un MP4 con vídeo H.264 en `yuv444p`, `yuv422p` o `yuv420p`, y el audio en AAC si lo hay. El comando es el mismo en los tres modos, salvo `-pix_fmt`.

**Verificación:**
- **En local:** 391 tests pasan y 1 se salta (el de siempre), cobertura 99,34 %. flake8 no da errores.
- **Con `media/bbb_20s.mp4`:** los tres modos dan 200. Los errores salen bien: 422 con un modo no válido, 400 con un archivo que no es vídeo y 413 con BBB entero.
- **En Docker:** los mismos `curl` dan lo mismo y los logs del worker muestran que lo ha hecho él. `docker compose run --rm api pytest` da 358 pasados y 34 saltados (los que llaman a ffmpeg directamente en el contenedor de la API, que no lo tiene). He parado uvicorn y he hecho `docker compose down`.
- **Visual:** he guardado el fotograma de t = 10 s de cada salida en `screenshots/s2/ex3_chroma_{444,422,420}.png` y los he mirado: los tres se ven iguales.

**Commits** (en `Julio-Caballero`, sin push):
- `feat(services): add video chroma subsampling with libx264`: `services/video_chroma.py`. Reutiliza la tabla `PIX_FMTS` de `services/chroma.py`.
- `feat(api): add POST /video/chroma`: además del endpoint, he sacado el flujo que comparte con `/video/resize` (leer, comprobar, procesar, errores) a una función `_procesar_video`. Los tests del ex2 pasan sin cambios.
- `test: add video chroma service and endpoint tests`: 15 tests del service y 19 del endpoint, y un helper `bytes_por_pixel`.
- `docs: add POST /video/chroma to README`
- `docs: add ex3 chroma size comparison and frames`: `S2_RESULTS.md` (nuevo) y las 3 capturas.
- `docs: add S2 ex3 section to PROMPTS.md`: la sección «Qué tuve que arreglar a mano» queda vacía para ti.

**Resultados (local, solo la pista de vídeo):**

| Modo | Crudo, 1 s | MP4 del endpoint | Perfil H.264 |
|---|---|---|---|
| 4:4:4 | 4 147 200 B (3 bytes/píxel) | 169,2 kb/s (757 895 B en total) | High 4:4:4 Predictive |
| 4:2:2 | 2 764 800 B (2 bytes/píxel) | 194,6 kb/s (821 427 B) | High 4:2:2 |
| 4:2:0 | 2 073 600 B (1,5 bytes/píxel) | 175,2 kb/s (772 912 B) | High |

## 2. Lo que queda abierto

- **En H.264 el 4:4:4 ocupa menos que el 4:2:0.** No es un fallo. libx264 sube 6 puntos el QP del croma cuando el vídeo es 4:4:4: el offset del croma pasa a +4, frente a −2 en 4:2:0 y 4:2:2. Lo he leído en las opciones que x264 guarda dentro del archivo. El enunciado pide que solo cambie `-pix_fmt`, así que no lo he corregido en el endpoint. Aparte, fuera de la API, he hecho la prueba igualando el offset y sale 1,21 : 1,11 : 1, el orden de la teoría. Está en `S2_RESULTS.md` y en *Decisiones*. Si prefieres que el endpoint lo iguale, sería añadir `-x264-params chroma-qp-offset=-6` solo en 4:4:4.
- **Vídeos de ancho o alto impar:** en 4:2:0 (y en 4:2:2 con ancho impar) la API da 500, porque libx264 no puede codificarlos. Para dar un 400 habría que saber el tamaño antes, y eso necesita ffprobe, que sigue sin decidir.
- **Tamaños distintos en Docker:** en el contenedor los MP4 pesan unos bytes distintos que en el Mac (otra versión de libx264). La tabla usa los de local y apunta los de Docker.
- **Archivos de prueba en `media/`:** he dejado allí los vídeos y los `.yuv` en crudo que he generado (unos 9 MB). Esa carpeta no se sube.

## 3. EXPLÍCAMELO TODO

**Qué es el submuestreo de croma.** El vídeo no se guarda en RGB sino en YCbCr: un plano Y de luma (el brillo) y dos de croma, U (Cb) y V (Cr), que son diferencias de color. El ojo distingue mucho mejor el detalle de brillo que el de color, así que se guarda menos croma:
- **4:4:4:** U y V a resolución completa.
- **4:2:2:** U y V con la mitad de columnas.
- **4:2:0:** U y V con la mitad de columnas y la mitad de filas; un valor de color por cada bloque de 2x2 píxeles.

Es la misma idea que en JPEG (lo vimos en el S1 y en `/image/chroma` de la P1). En vídeo es el primer paso de compresión, y se pierde información antes incluso de la DCT.

**Cada argumento:**
- `-map 0:v:0 -map 0:a:0?`: el primer vídeo y, si existe, el primer audio. El `?` hace que no falle si no hay audio.
- `-c:v libx264`: el encoder H.264, que es MPEG-4 Part 10.
- `-preset medium`: cuánto busca el encoder (movimiento, modos de predicción). Más lento busca más y comprime más, con la misma calidad.
- `-crf 23`: calidad constante. Mismo CRF significa misma calidad «percibida», y el bitrate sale el que haga falta. Por eso se pueden comparar los tamaños: con un bitrate fijo, los tres MP4 pesarían lo mismo.
- `-pix_fmt yuv4xxp`: ffmpeg convierte cada fotograma decodificado a ese formato con swscale, que para subir de 4:2:0 a 4:4:4 interpola. libx264 elige el perfil a partir de él.
- `-c:a aac`: el audio, igual en los tres modos (128 kb/s).
- `-f rawvideo` (solo para medir): escribe los planos Y, U y V tal cual, sin cabecera ni compresión. Por eso el tamaño es exactamente ancho × alto × (3, 2 o 1,5) × fotogramas.

**Por qué en crudo va 3 : 2 : 1,5 y en H.264 casi no hay diferencia.** En crudo solo se cuentan muestras: 1+1+1, 1+½+½ o 1+¼+¼ bytes por píxel. H.264, en cambio, guarda residuos cuantizados. El flujo es:

1. Predicción intra o inter (vectores de movimiento).
2. Transformada entera (una DCT) de 4x4 u 8x8.
3. Cuantización según el QP.
4. CABAC (codificación entrópica).

El croma es muy suave, así que se predice casi entero y tras la cuantización casi todos sus coeficientes valen 0. El bitrate se va sobre todo en la luma, que es igual en los tres modos. Además, en 4:4:4 x264 cuantiza el croma con un paso el doble de grande (+6 de QP). Lo confirma la PSNR: el 4:4:4 tiene el peor croma de los tres.

**Por qué el 4:4:4 de BBB no recupera color.** El original ya es `yuv420p`: el color que se tiró al codificarlo no está en el archivo. Pasar a 4:4:4 solo interpola el croma de 160x90 a 320x180. Hay más muestras, pero ninguna información nueva.

**Perfiles y navegadores.** El perfil dice qué herramientas tiene que soportar el decodificador. High es lo máximo que hacen los chips de móviles y navegadores, y solo en 4:2:0. High 4:2:2 y High 4:4:4 Predictive son perfiles de producción (edición, chroma key, capturas de pantalla con texto de color): VLC, ffplay o mpv los decodifican por software, pero Chrome o Safari normalmente no.

**Preguntas que te podría hacer el profe:**

1. *«Si en crudo 4:4:4 ocupa el doble que 4:2:0, ¿por qué tu MP4 4:4:4 ocupa menos?»*
   Porque H.264 no guarda muestras sino residuos cuantizados. El croma de BBB ya venía en 4:2:0, así que al subirlo a 4:4:4 queda muy suave y se predice casi perfecto. Y libx264 cuantiza más fuerte el croma en 4:4:4 (offset +4 frente a −2). Con el mismo offset sale 1,21 : 1,11 : 1.

2. *«¿Por qué libx264 no deja codificar en 4:2:0 un vídeo de 321 píxeles de ancho?»*
   Porque en 4:2:0 cada muestra de croma cubre un bloque de 2x2 píxeles: los planos U y V miden la mitad de ancho y de alto. Con un tamaño impar esa mitad no es entera, y el encoder lo rechaza. En 4:2:2 solo el ancho tiene que ser par; en 4:4:4 no hay restricción.

3. *«¿Qué tendrías que cambiar para comparar de verdad la calidad del color de los tres modos?»*
   Partir de una fuente 4:4:4 o RGB (un render, una captura de pantalla o `testsrc` en `yuv444p`), igualar el offset de QP del croma y medir la PSNR o el SSIM de U y V frente a la fuente. Así 4:2:0 perdería color de verdad, y el 4:4:4 tendría algo que conservar.

*Fin del turno · 397 s · 30 pasos · success*

