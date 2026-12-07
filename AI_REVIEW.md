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
