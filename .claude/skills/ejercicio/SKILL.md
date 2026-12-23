---
name: ejercicio
description: Hace un ejercicio de la P2 de principio a fin (plan, código, tests, verificación, documentación y commits).
argument-hint: "[número] [enunciado]"
disable-model-invocation: true
---

Haz el ejercicio de la P2 que se indica: $ARGUMENTS

1. **Sitúate.** Lee `CLAUDE.md` (sobre todo las secciones 3 y 9), el enunciado y los `P2/ex*/README.md` anteriores. `git status` tiene que estar limpio.
2. **Plan corto.** Qué archivos tocas, qué reutilizas y qué se entrega. Si hay una decisión que no se deduce del enunciado (límites, dependencias nuevas), pregunta.
3. **Código y tests.** Commits pequeños con el formato de `CLAUDE.md`, y los `refactor:` aparte.
4. **Verifica** siguiendo `.claude/skills/verificar/SKILL.md`.
5. **Documenta** en `P2/exN/README.md` y `agent_logs/p2_exN_<tema>.md`, con los comandos y su output real. Incluye lo que falló y cuántas veces hubo que repetirlo.
6. **Termina** con un resumen: qué has hecho, qué no has podido comprobar y qué le toca a la persona. Sin push ni merge.
