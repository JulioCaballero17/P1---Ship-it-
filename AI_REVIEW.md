# AI_REVIEW — Exercise 10: AI code review

**Tool:** Claude (Opus 5.5), Claude app, with read access to the repo folder.
**Scope:** `first_seminar.py` (the only source module, ex2–ex9).
**Output of the AI:** 22 review suggestions (R1–R22) + 135 pytest tests (T1–T71, several parametrized) in `tests/`.

---

## 1. Prompts used

### Prompt 1 — review + tests

```text
You are reviewing a university Python project: "S1 – Build your own JPEG"
(JPEG / JPEG2000 / FFmpeg exercises, course Sistemes de Codificació, UPF).
The full repository is attached. Do two things.

PART A — CODE REVIEW
Review every module, class and function. For each issue, give:
  - ID (R1, R2, …)
  - File + function/class + line(s)
  - Category: bug | correctness of the algorithm (DCT, quantization,
    zigzag, RLE, Huffman, color conversion…) | edge cases | readability |
    performance | Python style (PEP 8, naming, docstrings) | structure
  - Severity: high / medium / low
  - The problem, explained in 1–3 sentences
  - A concrete suggested fix (code snippet if useful)
Rules:
  - Do NOT rewrite the whole project; suggest targeted changes.
  - If you are not sure something is a bug, say so explicitly and explain
    what you would need to verify it.
  - Do not suggest changes that would break the exercise statements
    (function names/signatures the exercises require).

PART B — UNIT TESTS (pytest)
Write unit tests for EVERY class and EVERY public method/function.
  - One test file per source module: tests/test_<module>.py
  - Use plain pytest (fixtures, parametrize); numpy.testing for arrays.
    No extra dependencies beyond what the repo already uses.
  - For each function, cover: a normal case, at least one edge case
    (empty input, 1×1 / non-multiple-of-8 sizes, all-zeros block, extreme
    values 0/255, etc.), and invalid input if the function should handle it.
  - Prefer properties you can check without trusting the implementation:
    round-trips (encode→decode returns the original, DCT→IDCT ≈ identity
    within tolerance), known values from the standard (e.g. JPEG zigzag
    order, YCbCr formulas), shape/dtype checks.
  - Tests that call FFmpeg must be skipped automatically if ffmpeg is not
    installed (pytest.mark.skipif with shutil.which).
  - Give each test an ID (T1, T2, …) and a one-line comment saying WHAT
    it checks and WHERE the expected value comes from.
  - Do NOT modify the source code to make tests pass.

OUTPUT FORMAT
1. A table of review suggestions: ID | file | category | severity | summary
2. The detailed explanation of each suggestion
3. The test files, complete and ready to run with `pytest -v`
4. A list of any test whose expected value you are unsure of, and why
```

Design choices in the prompt: we asked for IDs and severities so every suggestion can be traced in the table below; we forbade rewriting the project and changing required signatures; we asked the AI to say when it is *not sure*; and we asked for tests based on **independent references** (standard zigzag order, T.81 table K.1, JFIF formulas, round-trips) instead of values copied from our own implementation — otherwise the tests would only prove that the code agrees with itself.

### Prompt 2 — this document

```text
Deliver directly the AI_REVIEW document (that was the final goal),
following the exercise statement: prompts used, table
suggestion → accepted / rejected → why.
```

---

## 2. Review suggestions: decision table

| ID | Sev. | Suggestion (short) | Decision | Why |
|---|---|---|---|---|
| R1 | high | Script code runs on import → wrap it in `main()` + `if __name__ == "__main__":`, imports at the top | ✅ Accepted | Real problem: importing the module reads `foto.jpeg`, runs ffmpeg and writes 8 files. It is also the reason the AI needed an AST loader in `conftest.py` to test us. |
| R2 | high | `resize` is accidentally inside `ColorTranslator` (indentation) | ✅ Accepted | Verified: `"resize" in vars(ColorTranslator)` → `True`. Comments at column 0 don't close a block. Clear bug, one-line fix. |
| R3 | med | `rgb_to_yuv`/`yuv_to_rgb` lack `@staticmethod` | ✅ Accepted | `ColorTranslator().rgb_to_yuv(0,0,0)` raises `TypeError`. A class whose methods can't be called on an instance is a trap. |
| R4 | low | Test code inside the class body leaves `r,g,b,y,u,v` as class attributes | ✅ Accepted | Done together with R1 (the demo moves to `main()`). |
| R5 | low | Clip/round inside `rgb_to_yuv`; rename "YUV" → YCbCr | ❌ Rejected | The ex2 question is precisely *"do you get exactly the same values? why not?"*. Clipping inside the function would hide the `Cr = 255.5` that is part of the answer. The names `rgb_to_yuv`/`yuv_to_rgb` come from the statement, so renaming would break it. We keep the formulas pure and explain the 8-bit issue in the comment (see R20). |
| R6 | med | Validate quality `q` ∈ 1..100 | ✅ Accepted | `q=0` → `ZeroDivisionError`; `q=101` silently behaves like 100; negative `q` gives negative scale. A `ValueError` with a clear message is better. |
| R7 | med | `DCT.dct` breaks on `uint8` input (`b - 128` wraps around) | ✅ Accepted | Verified: on the Wikipedia block the DC is **+1526 instead of −415**. Our pipeline casts to float so results are unaffected, but the public method is unsafe. Fix: `np.asarray(b, dtype=float) - 128`. |
| R8 | low | (a) Use integer `5000 // q` like libjpeg; (b) clamp table to 255 | ⚠️ Partially | (a) Accepted: cheap, matches libjpeg, and our reported results (q = 10, 50, 90) don't change because those scales are already integers. (b) Rejected: the 255 limit exists because baseline JPEG stores the table in 8 bits inside the file. Our mini-JPEG never writes a file, and clamping would hide what really happens at very low quality, which is what ex6 asks us to observe. |
| R9 | low | Replace `np.round` (half-to-even) with half-away-from-zero | ❌ Rejected | It only changes the result when `f/t` is *exactly* `x.5`. DCT coefficients are real numbers, so this practically never happens (the only exact ties are artificial flat blocks, T51 checks that the error stays ≤ 1 level anyway). The extra code adds complexity with no visible effect on PSNR or size. |
| R10 | low | Duplicated table-scaling code → helper; rename `tabla` → `TABLA_LUMA` | ⚠️ Partially | Helper accepted (it is where the R6/R8a fixes go, so they can't diverge). Rename rejected: the tests and the report already refer to `tabla`; renaming is cosmetic and risks breaking references. |
| R11 | low | Rewrite `zigzag` with a precomputed order (`sorted` + lambda key); validate size | ⚠️ Partially | Size validation accepted. Rewrite rejected: our two loops show the diagonal traversal (up on even diagonals, down on odd ones), which is what ex5 asks us to implement and explain. The one-liner with a lambda key is shorter but much harder to read and to explain. Correctness is already proven against the standard order (T12, T16). |
| R12 | low | `lista = lista + …` is O(n²) → use `extend` | ❌ Rejected | Per block n ≤ 64, so the cost is negligible: the whole test suite, including encoding real images, runs in ~9 s. Not worth touching for an exercise. (We would accept it in production code.) |
| R13 | low | `rle_jpeg_decode` should raise if the output exceeds `n` | ✅ Accepted | `[(70, 1), EOB]` returns 71 coefficients silently. Corrupted data should fail loudly. One-line check. |
| R14 | low | Our "JPEG RLE" lacks ZRL (runs > 15) and differential DC | 📝 Documentation only | Implementing the real T.81 entropy coding is out of the scope of ex7. Instead we name the simplification in the ex8 analysis, where we already explain why ffmpeg is 3–4× smaller (Huffman + differential DC; ZRL added to the list). |
| R15 | med | `psnr`: check shapes; return `inf` explicitly when MSE = 0 | ✅ Accepted | Different shapes broadcast silently and give a wrong number. Identical images currently produce a divide-by-zero warning. |
| R16 | med | `subprocess.run` without `check=True` in `resize` / `ffmpeg_jpeg` | ✅ Accepted | If ffmpeg fails, `ffmpeg_jpeg` still returns the file name and the error appears later in `os.path.getsize`, which is confusing. Signatures unchanged. |
| R17 | low | `show_subbands` divides 0/0 when a band is all zeros | ✅ Accepted | Verified: a flat image gives NaN → garbage pixels and 6 RuntimeWarnings. |
| R18 | low | `DWT.decode(…, shape=None)` to crop odd sizes inside | ❌ Rejected | `decode` is intentionally a thin wrapper around `pywt.idwt2`, which returns the padded size itself. Cropping in the caller (as we do in ex9) is the standard pywt pattern and keeps the class simple. |
| R19 | low | `MiniJPEG`: (a) clear error for RGB input; (b) store `q` with the encoded data | ⚠️ Partially | (a) Accepted: `ndim != 2` → `ValueError("grayscale image expected")`. (b) Rejected: it changes what `encode` returns, which the ex8 loop uses, and `q` is a known parameter of our experiment, not data we would lose. |
| R20 | low | Fix wrong/stale comments (ex2 explanation, L125 missing `/`, L267 "6" → 7 non-zeros, L363 wrong sizes, duplicated print L414-415) | ✅ Accepted | All verified. The most important one is ex2: the round-trip error does **not** come from "YUV can't represent all RGB colours". It comes from coefficients rounded to 6 decimals (~1e-5) and, in a real codec, from rounding to 8-bit integers and clipping (Cr = 255.5 for pure red). Our original answer was imprecise. |
| R21 | low | PEP 8: imports at the top, docstrings, consistent language for names | ⚠️ Partially | Imports at the top and short docstrings accepted. Renaming the Spanish identifiers (`tabla`, `bloques`, `escala`…) rejected: pure style, high risk of breaking something, zero functional value. |
| R22 | low | `.gitignore`, `requirements.txt` | ✅ Accepted | Generated images show as untracked, and nobody can run the tests without knowing the dependencies (`numpy scipy pillow PyWavelets pytest`). |

**Totals:** 12 accepted · 5 partially accepted · 4 rejected · 1 documentation only.

---

## 3. Unit tests: what the AI produced and what we kept

- **Files:** `tests/conftest.py` (fixtures + module loader) and `tests/test_first_seminar.py` (one file, because we have one source module).
- **Coverage:** every class and public function: `ColorTranslator` (incl. `resize`), `zigzag`, `inverse_zigzag`, `DCT` (4 methods), `rle_encode/decode`, `rle_jpeg_encode/decode`, `MiniJPEG`, `psnr`, `ffmpeg_jpeg`, `DWT` (3 methods), plus a smoke test of the whole script (T71).
- **References used for expected values** (not our own code): standard zigzag (libjpeg `jpeg_natural_order` = T.81 Fig. A.6), T.81 Table K.1, JFIF YCbCr formulas computed by hand, the worked 8×8 example from Wikipedia's *JPEG* article, the IJG quality-scaling formula computed by hand, Parseval's theorem, and round-trip properties.
- **FFmpeg tests** (`TestResize`, `TestFfmpegJpeg`, T71) are skipped automatically with `skipif(shutil.which("ffmpeg") is None)`.

### Decisions on the tests

| Item | Decision | Why |
|---|---|---|
| `conftest.py` loads only definitions via `ast` | ✅ Kept for now | Needed because of R1: a normal `import` would run the whole script. Once R1 is applied it can be replaced by a plain `import first_seminar`. |
| `xfail(strict=True)` tests tied to bugs (T7, T8, T26, T34, T48, T60, T70) | ✅ Kept | Each one is linked to an **accepted** suggestion. `strict=True` means that when we fix the bug the test turns red (XPASS), which forces us to remove the marker and turn it into a normal regression test. We checked that **no xfail depends on a rejected suggestion** (R5, R9, R12, R18). |
| T5 (colour functions work on whole numpy arrays) | ✅ Kept | Not required by the statement, but it is how you would convert a real image plane, so it is a useful property. |
| T62 (higher `-q:v` → smaller file, lower PSNR) | ⚠️ Kept, flagged | It depends on encoder behaviour, not on the standard. It passes with ffmpeg 4.4.2 and is the expected behaviour, but it could become flaky on another ffmpeg version. |
| T66 (Haar 2×2 values) | ⚠️ Kept, weakened | Only magnitudes are checked, because the sign convention, and which band textbooks call "LH" or "HL", depend on pywt's convention. |
| T71 (end-to-end smoke test) | ✅ Kept | Slow (a few seconds) but it is the only test that proves the script still runs as a whole after the refactor of R1. |

---

## 4. Test run: if a test fails, whose fault is it?

Environment: Python 3.10.12 · numpy 2.2.6 · scipy 1.15.3 · Pillow 12.3.0 · PyWavelets 1.8.0 · pytest 9.2.0 · ffmpeg 4.4.2.

```text
$ pytest -v
127 passed, 8 xfailed in 8.56s
```

No test failed unexpectedly. The 8 expected failures (xfail) are **our fault, not the AI's**: in each case we reproduced the bug by hand before accepting it.

| Test | Fails because | Fault | Evidence |
|---|---|---|---|
| T7 | `ColorTranslator().rgb_to_yuv(…)` → TypeError | Ours (R3) | Missing `@staticmethod` |
| T8 | no module-level `resize` | Ours (R2) | `resize` is in `vars(ColorTranslator)` |
| T26 | `dct(uint8 block)` ≠ `dct(float block)` | Ours (R7) | DC = +1526 vs −415.38 |
| T34 ×2 | `q = 101` and `q = −5` accepted | Ours (R6) | No validation of `q` |
| T48 | decode returns 71 > 64 values | Ours (R13) | No length check |
| T60 | `psnr` on (4,4) vs (1,4) returns a number | Ours (R15) | NumPy broadcasting |
| T70 | 0/0 in `show_subbands` on a flat image | Ours (R17) | 6 RuntimeWarnings, NaN pixels |

**Where the AI could be wrong:** the tests whose expected value is *not* from a standard or a mathematical property:
- **T62** and the **0.01 / 45 dB tolerances in T21 / T52** are judgment calls. If T62 failed on another machine, we would first suspect the test (AI's fault), not our `ffmpeg_jpeg`.
- **T21** uses the Wikipedia example values (DC −415.38, quantized matrix). The AI said explicitly that it wrote them from memory; they match our output exactly, but we should check them against the article before trusting them as an independent reference.
- **T66**: the band naming depends on convention (see above).

In general, the rule we followed: if a test fails and its expected value comes from **the standard or a property** (round-trip, Parseval, zigzag order, table K.1), the bug is in our code; if it comes from **an assumption of the AI** (encoder behaviour, a tolerance, a sign convention), we check the test first.

---

## 5. Takeaways

- The AI found two real bugs we had not seen (R2: `resize` hidden inside a class by indentation; R7: `uint8` overflow in the DCT) and one wrong explanation in our report (ex2, R20).
- Not every "improvement" is worth it: we rejected suggestions that would hide what the exercise wants us to observe (R5, R8b), that only matter in production code (R9, R12), or that would break the API the exercises use (R18, R19b).
- Tests built on external references are worth more than tests that copy our output: T12 (standard zigzag) and T21 (Wikipedia worked example) confirm that our zigzag and DCT + quantization match JPEG, which we could not prove by just "looking at the printed matrix".


---
---

# AI_REVIEW — P1, ejercicio 9: revisión de la infraestructura con IA

Todo lo de arriba es la revisión del código del **S1** (ejercicio 10 del
seminario). Esta sección es la de la **P1**: le dimos a una IA los
Dockerfiles y el docker-compose y le pedimos una revisión. Aquí está cada
sugerencia, si la aceptamos o no y por qué, y el tamaño de las imágenes
antes y después.

**Herramienta:** Claude (Opus 5.5) en la app de Claude, con acceso a la
carpeta del repo, en la rama `Carrascal`.
**Revisado:** `Dockerfile` (API), `ffmpeg/Dockerfile`, `docker-compose.yml`,
`.dockerignore`, `requirements*.txt` y `ffmpeg/worker.sh`.

## 1. Prompts

Mis mensajes fueron *"seguimos"* (empezar el ejercicio 9), *"vale, me
parece guay"* (aceptar las decisiones propuestas) y *"a"* (elegir la
opción A en la duda de R3, ver abajo). El encargo que siguió la IA, con la
misma estructura que en los ejercicios anteriores:

```text
Ejercicio 9 de la P1: AI review de la infraestructura.

Enunciado: Give your Dockerfiles and compose file to an AI and ask for a
review: image size, running as root, layer caching, secrets… Measure your
image size before and after (docker images). AI_REVIEW.md: suggestion ->
accepted / rejected -> why. Rejecting a bad suggestion with a good reason
scores more than accepting everything.

1. ANTES de cambiar nada, medir: docker image ls de practice1-api y
   practice1-ffmpeg, y docker history de las dos para ver qué capa pesa.
2. Revisar Dockerfile, ffmpeg/Dockerfile, docker-compose.yml y
   .dockerignore: tamaño de imagen, usuario root, caché de capas,
   secretos, seguridad del contenedor, reproducibilidad. Basar las
   sugerencias de tamaño en lo que pesa de verdad (qué hay dentro de la
   capa de pip install).
3. Para cada sugerencia: ID, qué propone, y una decisión propuesta
   (aceptar / rechazar / parcial / aplazar) con un motivo CONCRETO de este
   proyecto. Ojo con lo que choca con ejercicios anteriores: el ex7 pide
   "docker compose run api pytest" sobre la imagen de la API.
4. Enseñarme la tabla y no tocar nada hasta que yo decida.
5. Aplicar las aceptadas, una por commit. Lo que pueda cambiar resultados
   se valida con los tests; si algo no pasa, se revierte y se apunta como
   rechazado con el motivo medido.
6. Después medir otra vez y lanzar los tests dentro de Docker.
```

## 2. Tamaño de las imágenes

Medido con `docker image ls` en mi PC con Windows (Docker Desktop). "Disk
usage" es lo que ocupa la imagen descomprimida en disco; "content size",
lo que se descarga (comprimido).

| Imagen | Antes (disk / content) | Después (disk / content) | Diferencia (disk) |
|---|---|---|---|
| `practice1-api` | 548 MB / 131 MB | **359 MB / 86.3 MB** | **−189 MB (−34 %)** |
| `practice1-ffmpeg` | 759 MB / 203 MB | **201 MB / 55.7 MB** | **−558 MB (−73 %)** |
| **Total** | **1307 MB** | **560 MB** | **−747 MB (−57 %)** |

De dónde venía el peso (`docker history`, antes):

- API: la capa `pip install` ocupaba **284 MB**. Dentro, **scipy + sus
  librerías ~113 MB** (y solo la usábamos para dos funciones), numpy +
  libs ~57 MB, y las carpetas `tests/` que traen numpy, scipy y pywt, 51 MB.
- FFmpeg: `apt-get install ffmpeg` en Debian, **471 MB**. Después, con
  `apk add ffmpeg` en Alpine, **136 MB**.

Capturas: `screenshots/p1/ex9_antes.png` y `screenshots/p1/ex9_despues.png`.

## 3. Sugerencias: decisión

| ID | Sugerencia de la IA | Decisión | Por qué |
|---|---|---|---|
| R1 | **Multi-stage** para sacar pytest y los tests de la imagen final | ❌ Rechazada | El ejercicio 7 pide `docker compose run api pytest` **sobre esa imagen**, y el bonus premia la imagen más pequeña *que pase todos los tests*. Además pytest + coverage + httpx2 son ~15 MB, poco al lado de los 113 MB de scipy. Sería romper un entregable por casi nada. |
| R2 | API sobre **`python:3.13-alpine`** | ❌ Rechazada | El peso de la API está en los paquetes (284 MB), no en la base (~90 MB). Con Alpine, numpy y scipy usan otras wheels (musl) o hay que compilarlas: más riesgo de que cambien resultados o falle el build, por poco ahorro. |
| R3 | **Quitar scipy**: DCT 8x8 y filtro gaussiano del SSIM con numpy | ✅ Aceptada (con un descubrimiento, ver 4) | La mayor mejora de la API. La DCT 8x8 es `C · B · Cᵀ` con la matriz de la DCT (la teoría de clase) y el filtro gaussiano son unas líneas de numpy. Coinciden con scipy en 1e-13 y los tests de referencia siguen pasando (DCT contra el ejemplo de Wikipedia y la definición con bucles, SSIM contra scikit-image). |
| R4 | Borrar las carpetas `tests/` de numpy/scipy/pywt tras el `pip install` | ❌ Rechazada | Es tocar a mano dentro de paquetes de terceros: si una versión nueva importa algo de ahí, falla cuando la API ya está en marcha, no al construir. Un apaño frágil por ~23 MB (sin scipy). |
| R5 | No correr como **root** | ✔ Ya estaba | Las dos imágenes corren como 1000:1000 desde el ex5. Sin cambios. |
| R6 | **Caché de capas**: `RUN --mount=type=cache` para pip | ❌ Rechazada | El orden de capas ya es el correcto (requirements antes que el código, así cambiar código no reinstala nada). Los requirements casi no cambian y usamos `--no-cache-dir`: no aporta nada. |
| R7 | **Secretos**: mover las `FFMPEG_*` a un `.env` | ❌ Rechazada | No son secretos, son configuración, y están documentadas en el README. No hay contraseñas, tokens ni claves en ningún archivo. Esconderlas en un `.env` solo haría el compose más difícil de leer. |
| R8 | Compose: **`read_only: true`** + `tmpfs: /tmp`, **`cap_drop: [ALL]`** y **`no-new-privileges`** | ✅ Aceptada | Seguridad casi gratis: ningún contenedor necesita escribir fuera de `/data` y `/tmp` ni ninguna capability. Si alguien rompe la API (ex10), no puede modificar el código ni ganar permisos. Comprobado: los tests pasan dentro de Docker con todo esto activado. |
| R9 | **Healthcheck** de la API (`/health`) | ✅ Aceptada | `docker compose ps` enseña *(healthy)*. Se hace con Python (`urllib`), porque la imagen no tiene curl y no vale la pena meterlo solo para esto. |
| R10 | **Límites de memoria y CPU** | ⏸ Aplazada al ex10 | Sirve contra archivos enormes y ráfagas de peticiones, que es justo lo que atacaremos en el ex10, donde se podrá medir qué límite tiene sentido. |
| R11 | **Fijar la base**: por digest (`@sha256`) o por versión de Debian | ⚠️ Parcial | Versión de Debian: sí. Al medir vimos que `python:3.13-slim` **ya había pasado de bookworm a trixie** sin que tocáramos nada; ahora es `python:3.13-slim-trixie`. Digest: no, congelaría la imagen y dejaríamos de recibir parches de seguridad. |
| R12 | FFmpeg: descargar un **binario estático** de una web | ❌ Rechazada | Meteríamos en la imagen un binario de una web que no es la oficial, sin poder verificarlo (riesgo de cadena de suministro). |
| R13 | FFmpeg sobre **Alpine** (`apk add ffmpeg`) | ✅ Aceptada (tras probarla) | La propusimos "a prueba": Alpine trae ffmpeg 8.1 en vez del 5.1 de Debian y podía cambiar los píxeles. Los tests de chroma (4:4:4 casi idéntico, 4:2:0 pierde color de verdad) y de resize pasan con el worker real, y `docker run --rm practice1-ffmpeg -version` (entregable del ex2) sigue funcionando. −558 MB. |

Resumen: **4 aceptadas** (R3, R8, R9, R13), **1 parcial** (R11), **6
rechazadas** (R1, R2, R4, R6, R7, R12), 1 aplazada (R10) y 1 que ya
cumplíamos (R5).

## 4. Lo que destapó R3: los números del S1 dependían del ruido del float

Al quitar scipy, los PSNR del test de regresión del S1 salían iguales
(58.95, 46.83 y 36.59 dB), pero **el número de pares RLE cambiaba un
poco** (con q=50, 76597 en vez de 76594; con q=10, 47943 en vez de 47986).

Lo investigamos y todas las diferencias eran **empates exactos**:
coeficientes que, en aritmética exacta, caen justo en x.5 pasos de la
tabla de cuantización (en la foto del S1 hay miles, sobre todo en bloques
planos). Scipy y numpy los calculan con un ruido de ~1e-13 en direcciones
distintas (…4999 o …5000001) y `np.round` los manda a lados distintos. O
sea, los números del S1 dependían de hacia dónde caía el ruido en scipy.

Me dio a elegir entre tres opciones y elegí la **A**: aceptar R3 y hacer
el redondeo determinista (quitar el ruido redondeando a 9 decimales antes
de `np.round`). Con eso, numpy y scipy dan **exactamente lo mismo**
(98971, 76519 y 47885 pares, mismos PSNR), así que el resultado ya no
depende de la librería. Actualizamos el test de regresión, el ejemplo del
README y los ejemplos de `/docs`, y añadimos dos tests: uno de que un
empate x.5 se redondea igual con ruido por arriba o por abajo, y otro que
compara nuestra DCT con la definición calculada con bucles.

Las otras opciones eran B (aceptar R3 sin tocar el redondeo: los números
dependerían ahora del ruido de numpy, igual de frágil) y C (rechazar R3 y
seguir con scipy para no tocar los números del S1, pero sin bajar de
tamaño).

## 5. Verificación

En el entorno de la IA:

```text
venv sin scipy (solo requirements-test.txt):
  306 passed, 1 skipped (el de scikit-image), cobertura 99.67 %
  "scipy" in sys.modules -> False
venv con scipy y scikit-image:
  307 passed
max |DCT numpy - scipy|      = 4.6e-13
max |gauss numpy - scipy|    = 8.5e-14
docker compose config -q     -> válido
worker.sh con dash (sh POSIX estricto) + tests de imagen en modo volume
  -> 22 passed, 8 trabajos "código=0", se para con SIGTERM
```

En mi PC con Windows, después de los cambios:

```text
docker image ls        api 359 MB, ffmpeg 201 MB (antes 548 y 759)
docker compose ps      practice1-api-1  Up 2 minutes (healthy)
docker compose run --rm api pytest -q
                       288 passed, 19 skipped in 6.83s, cobertura 99.67 %
docker run --rm practice1-ffmpeg -version
                       ffmpeg version 8.1.4 ... built with gcc 15.2.0 (Alpine 15.2.0)
docker compose logs ffmpeg
                       worker arrancado en Alpine, 8 trabajos "termina código=0"
```

Captura de los tests y del ffmpeg de Alpine: `screenshots/p1/ex9_tests_alpine.png`.

## 6. Conclusiones

- **Medir antes de optimizar.** El `docker history` dejó claro dónde
  estaba el peso (la capa de pip y la de apt); sin eso habríamos aceptado
  R2 (Alpine para la API) pensando que era lo importante, y no lo era.
- **Las mejores rechazadas chocaban con otros entregables** (R1 con el
  ex7 y el bonus) o eran apaños frágiles (R4) o inseguros (R12).
- **Una sugerencia de "infraestructura" destapó un fallo de los tests**:
  el test de regresión del S1 dependía del ruido del float de scipy. Ahora
  el mini-JPEG da lo mismo con cualquier librería.
