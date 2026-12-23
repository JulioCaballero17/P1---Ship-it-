# S2 – MPEG-4 Lab

Entrega del S2, un ejercicio por carpeta. Cada `README.md` empieza con el
enunciado y una tabla con lo que se pide entregar y dónde está.

| Ejercicio | Endpoint | Se entrega |
|---|---|---|
| [1 – Dar contexto a la IA](ex1/README.md) | — | AI_CONTEXT.md + the before/after comparison |
| [2 – Resolución](ex2/README.md) | `/video/resize` | endpoint + prompt in PROMPTS.md |
| [3 – Chroma subsampling](ex3/README.md) | `/video/chroma` | endpoint + prompt + size comparison |
| [4 – Información de un vídeo](ex4/README.md) | `/video/info` | endpoint + an example JSON response |
| [5 – El contenedor de BBB (1 vídeo + 3 audios)](ex5/README.md) | `/video/bbb-container` | endpoint + ffprobe output of the final MP4 showing 4 tracks |
| [6 – Contador de pistas](ex6/README.md) | `/video/tracks` | endpoint tested with your MP4 from exercise 5 |
| [7 – Macroblocks y motion vectors](ex7/README.md) | `/video/motion-vectors` | the video + the first command the AI gave you and what was wrong |
| [8 – Histograma YUV](ex8/README.md) | `/video/histogram` | endpoint + a screenshot of the result |
| [9 – Explorador de GOP](ex9/README.md) | `/video/gop`, `/video/gop-encode` | JSON or chart + your own paragraph |
| [10 – Prompt battle](ex10/README.md) | — | comparison table + your verdict |

Lo que es común a todos los ejercicios sigue fuera de esta carpeta:

- [`PROMPTS.md`](../PROMPTS.md#s2--mpeg-4-lab): los prompts, qué hizo la IA, qué hubo que arreglar y cómo se verificó.
- [`agent_logs/`](../agent_logs): los logs completos de los agentes.
- [`CLAUDE.md`](../CLAUDE.md): el contexto que lee el agente.
- [`README.md`](../README.md): cómo arrancar la API.
