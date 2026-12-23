---
name: revisar
description: Revisa los cambios de la rama o de una Pull Request como un revisor externo, sin modificar nada.
argument-hint: "[número de PR o rama]"
disable-model-invocation: true
---

Revisa $ARGUMENTS (si está vacío, `git diff origin/main...HEAD`). No edites archivos.

Lee el diff entero y también el código que lo rodea. Busca, por este orden:

1. **Fallos**: casos que dan un resultado mal o un 500. Di la entrada concreta que lo provoca.
2. **Reglas de `CLAUDE.md`**: `subprocess` fuera de `ffmpeg_runner.py`, rutas que no salen de `ffmpeg_work_dir()`, códigos HTTP, código duplicado.
3. **Tests**: ¿fallarían sin el cambio? ¿Qué caso falta?
4. **Afirmaciones sin prueba** en la documentación.

Por cada hallazgo: archivo y línea, qué pasa, cómo reproducirlo y gravedad (alta, media o baja). Si no encuentras nada, dilo; no inventes para rellenar. Termina con **mergear**, **mergear con cambios** o **no mergear**, y el motivo en una frase.
