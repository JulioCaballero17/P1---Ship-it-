# P2 · Ejercicio 1 – Subir de nivel al agente

> **Level up your agent.** Start from your agent setup in S2. Improve it: a better AI_CONTEXT.md, project rules, reusable prompts or commands… Give it a first real task and let it complete it.
>
> **Deliver:** the improved setup + the log of its first task

| Qué se entrega | Dónde está |
|---|---|
| Contexto mejorado | [`CLAUDE.md`](../../CLAUDE.md) |
| Contexto para otros agentes | [`AGENTS.md`](../../AGENTS.md) |
| Reglas por tipo de archivo | [`.claude/rules/video.md`](../../.claude/rules/video.md) · [`.claude/rules/tests.md`](../../.claude/rules/tests.md) |
| Prompts reutilizables | [`/ejercicio`](../../.claude/skills/ejercicio/SKILL.md) · [`/verificar`](../../.claude/skills/verificar/SKILL.md) · [`/revisar`](../../.claude/skills/revisar/SKILL.md) |
| Log de la primera tarea | [`agent_logs/p2_ex1_utf8.md`](../../agent_logs/p2_ex1_utf8.md) |

## Qué ha cambiado respecto al S2

En el S2 el agente tenía un solo archivo, `CLAUDE.md`, y los prompts estaban en el ordenador de Julio, fuera del repo. Cada cambio sale de algo que falló o faltó:

| Qué pasó en el S2 | Qué hay ahora |
|---|---|
| `CLAUDE.md` seguía diciendo "S2 en curso" y no conocía `video.py` ni los 8 services de vídeo | Arquitectura al día y normas de la P2 |
| Los mismos errores podían repetirse: solo estaban contados en `PROMPTS.md` (más de 4 000 líneas) | Sección 9 de `CLAUDE.md`, *Lo que ya nos ha pasado* |
| Los prompts comunes se copiaban enteros en cada ejercicio | Skills en `.claude/skills/`, que se lanzan con `/nombre` y se comparten con git |
| En el ex10, a Gemini hubo que decirle en el prompt que leyera `CLAUDE.md` | `AGENTS.md`, que manda a cualquier agente a ese archivo |
| Dos de las tres IAs del ex10 duplicaron código del router | Regla en `video.md`: reutilizar los flujos comunes del router |
| `.coverage` aparecía siempre como archivo sin seguir | Está en `.gitignore` |

Las reglas de `.claude/rules/` llevan `paths`: Claude Code solo las carga cuando trabaja con esos archivos, así no ocupan contexto el resto del tiempo.

Fuentes: [skills](https://code.claude.com/docs/en/slash-commands) y [CLAUDE.md, AGENTS.md y reglas](https://code.claude.com/docs/en/memory) en la documentación de Claude Code.

## La primera tarea

**Encargo:** arreglar un fallo real que encontró Gemini en el ex10 del S2. En Windows, los títulos de las pistas con tildes o ñ salían mal (`Español` → `EspaÃ±ol`).

**Causa:** `_run_local` llamaba a `subprocess.run(..., text=True)` sin `encoding`. ffprobe escribe en UTF-8, pero Python leía con la codificación del sistema, que en Windows es cp1252. En Docker no pasaba, porque ese camino ya leía en UTF-8.

**Arreglo:** `encoding="utf-8", errors="replace"` en [`services/ffmpeg_runner.py`](../../services/ffmpeg_runner.py) (commit `77109a9`).

| Comprobación | Antes | Después |
|---|---|---|
| Título `Español`, con Python en cp1252 | `'Espa\xc3\xb1ol'` | `'Espa\xf1ol'` (`Español`) |
| Metadatos con un byte que no es UTF-8 | `UnicodeDecodeError` | Sale `\ufffd` y la petición sigue |
| Tests | 3 fallan (los 2 adaptados y el nuevo) | 576 passed, 1 skipped |
| flake8 | — | Limpio |

## Qué falló

- Nada en el arreglo: salió a la primera. Dos tests antiguos comprobaban los argumentos exactos de `subprocess.run` y hubo que adaptarlos. Es justo lo que avisó Gemini.
- El fallo de cp1252 lo tapaban todos los entornos en los que se había probado (Mac, Linux y Docker). Al hacer el test nuevo se vio que un byte que no es UTF-8 también rompía la petición en Linux.

## No comprobado

- **En Windows de verdad.** El cp1252 se ha simulado en Linux con un locale `es_ES.CP1252`.
- **En Docker.** El cambio solo toca el modo `local`, que Docker no usa.
