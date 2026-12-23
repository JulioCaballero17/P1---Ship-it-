# S2 · Ejercicio 7 – Macroblocks y motion vectors

> **Macroblocks & motion vectors.** Create an endpoint that outputs a video showing the macroblocks and the motion vectors. Warning: the AI will probably get this one wrong. Verify everything.
>
> **Deliver:** the video + the first command the AI gave you and what was wrong

| Qué se entrega | Dónde está |
|---|---|
| Endpoint | `POST /video/motion-vectors` · [`app/routers/video.py`](../../app/routers/video.py) · [`services/video_motion.py`](../../services/video_motion.py) |
| Tests | [`test_video_motion.py`](../../tests/test_video_motion.py) · [`test_api_video_motion.py`](../../tests/test_api_video_motion.py) |
| Vídeo | no se sube (el enunciado prohíbe subir vídeos a GitHub); se genera con el endpoint. Fotogramas: [conejo](ex7_mv_bunny.png) · [paneo](ex7_mv_pan.png) · [sintético](ex7_mv_synthetic.png) |
| Primer comando de la IA | [el comando](#primer-comando-de-la-ia) y [qué estaba mal](#qué-estaba-mal) |
| Prompt, revisión y verificación | [PROMPTS.md, ejercicio 7 del S2](../../PROMPTS.md#ejercicio-7--macroblocks-y-motion-vectors) |
| Log del agente | [`ex7_motion_vectors.md`](../../agent_logs/ex7_motion_vectors.md) |

## Primer comando de la IA

Escrito antes de probar nada ni de mirar la ayuda de ffmpeg (se deja tal
cual; lo que estaba mal se explica en *Qué estaba mal*):

```bash
ffmpeg -flags2 +export_mvs -debug vis_mb_type -i media/bbb_20s.mp4 \
  -vf codecview=mv=pf+bf+bb -c:v libx264 -an media/bbb_mv.mp4
```

## Qué estaba mal

Versiones: **ffmpeg 9.1** en el Mac y **ffmpeg 8.1.4** en el contenedor
(Alpine 3.24). Las dos tienen lo mismo para este ejercicio
(`codecview` con `block`, `-flags2 +export_mvs`,
`-export_side_data +venc_params`).

1. **`-debug vis_mb_type` ya no existe.** El primer comando no llega a
   arrancar:

   ```text
   [h264] [Eval] Undefined constant or missing '(' in 'vis_mb_type'
   [h264] Unable to parse "debug" option value "vis_mb_type"
   [h264] Error setting option debug to value vis_mb_type.
   Error applying decoder options: Invalid argument
   Exiting with exit code -22
   ```

   Era la forma antigua de pintar el tipo de macroblock (y `vis_qp`, `mv`
   dentro de `-debug`). FFmpeg la quitó del decoder (hace años; no he
   comprobado en qué versión exacta) y la visualización quedó en el
   filtro `codecview`. La IA (yo) se la sabía de tutoriales viejos.
2. **Quitando el `-debug`, salen vectores pero ningún bloque**:
   `codecview=mv=pf+bf+bb` solo pinta flechas. Para los macroblocks hay que
   pedirle `block=1` **y** que el decoder exporte los parámetros de cada
   bloque con `-export_side_data +venc_params`. Sin esa opción `block=1`
   no hace nada y ffmpeg no avisa (probado).
3. **Las opciones del decoder tienen que ir antes de `-i`.** Si
   `-flags2 +export_mvs` va detrás, es una opción de salida (del encoder),
   ffmpeg no da ningún error y simplemente no sale ninguna flecha
   (probado con el vídeo sintético).
4. **`bf+bb` no sirve con BBB**: es H.264 Constrained Baseline, sin
   fotogramas B (en `bbb_20s.mp4`: 40 I y 440 P). Solo hay vectores `pf`.
   Se deja `pf+bf+bb` para que funcione con vídeos que sí tengan B.
5. **Puntos fantasma por recodificar con CRF 23** (no lo vi hasta mirar
   fotogramas I). En un fotograma I del original no hay vectores, pero
   en el MP4 de salida salían puntos tenues en el cielo: libx264 codifica
   ese fotograma como B (fotograma 432 de la salida: `B`), copia los
   bloques del cielo de los vecinos (que sí llevan puntos) y, con CRF 23,
   no gasta bits en borrarlos. Con `-crf 18` casi desaparecen (y el MP4
   pasa de 0,82 a 1,45 MB). Comparación (CRF 23 / CRF 18 / sin
   recodificar), fotograma 432 (I en el original):

   ![](ex7_mv_ghost_crf.png)

6. **Lo que se ve no es "el movimiento"**: son los vectores que eligió el
   encoder para comprimir. En zonas lisas (el cielo del paneo inicial)
   hay flechas largas que no corresponden a nada que se mueva: el encoder
   escoge el bloque de referencia más barato, y en un cielo liso casi
   cualquiera vale.

## Comando final

```bash
ffmpeg -y -flags2 +export_mvs -export_side_data +venc_params \
  -i media/bbb_20s.mp4 -map 0:v:0 \
  -vf codecview=mv=pf+bf+bb:block=1 \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -an media/bbb_20s_mv.mp4
```

| Argumento | Qué hace |
|---|---|
| `-y` | Sobrescribe la salida si existe. |
| `-flags2 +export_mvs` | Opción del **decoder** (va antes de `-i`): guarda los vectores de movimiento de cada fotograma como *side data* (`AVMotionVector`: bloque, origen, destino). |
| `-export_side_data +venc_params` | Opción del decoder: exporta también los parámetros de codificación de cada bloque (posición, tamaño y QP). En H.264 FFmpeg da uno por **macroblock de 16x16**. |
| `-i …` | La entrada. |
| `-map 0:v:0` | Solo el primer vídeo (es una visualización: sin audio). |
| `-vf codecview=…` | Filtro que lee ese *side data* y lo dibuja. |
| `mv=pf+bf+bb` | Vectores hacia delante de los P (`pf`), hacia delante de los B (`bf`) y hacia atrás de los B (`bb`). Con BBB solo hay `pf`. |
| `block=1` | Dibuja el borde de cada bloque que viene en `venc_params`: la rejilla de macroblocks. |
| `-c:v libx264 -crf 18` | Hay que recodificar (los filtros trabajan con fotogramas decodificados). CRF 18 en vez de 23 para que las líneas de 1 px no se emborronen ni dejen puntos fantasma. |
| `-pix_fmt yuv420p` | 4:2:0 de 8 bits, el que reproduce cualquier navegador. |
| `-an` | Sin audio. |

**Macroblocks: qué es y qué no es la rejilla.** Es la de los macroblocks
que exporta el decoder (1 bloque de `venc_params` = 1 macroblock de
16x16), no una rejilla fija dibujada con `drawgrid`. Pero NO muestra la
partición interna de cada macroblock (16x8, 8x16, 8x8, 4x4): FFmpeg no la
exporta. En BBB la partición tampoco aporta mucho: hay unos 239 vectores
por fotograma P (9 560 bytes de *side data* / 40 bytes por vector) para
20 x 12 = 240 macroblocks, o sea, un vector por macroblock (el encoder
usó casi siempre 16x16).

Cómo leerlo: cada flecha sale del sitio del bloque en el fotograma de
referencia y la punta está en el bloque actual (apunta hacia donde se
mueve; comprobado con un cuadrado que va hacia la derecha). Un vector
cero (bloque quieto, típico de los *skip*) es un **punto** en el centro
del bloque. En los fotogramas I no hay ni flechas ni puntos.

## Resultado

Endpoint: `POST /video/motion-vectors` (`services/video_motion.py`).

| Entrada | Dónde | Respuesta |
|---|---|---|
| `media/bbb_20s.mp4` | local | 200, `video/mp4`, 1 445 550 B, 0,3 s |
| `media/bbb_20s.mp4` | Docker | 200, `video/mp4`, 1 445 542 B, 2,7 s |
| `media/bbb_60s_10s.mp4` (`-ss 60 -t 10` de BBB) | Docker | 200, 667 436 B, 1,9 s |
| `media/bbb.mp4` (BBB entero, 10 min) | Docker | 500 timeout a los 30 s |
| texto | los dos | 400 `El archivo no es un vídeo válido o está corrupto.` |
| archivo vacío | los dos | 400 `El archivo está vacío.` |
| sin `file` | local | 422 |

Salidas: `media/bbb_20s_mv_docker.mp4` y `media/bbb_60s_mv_docker.mp4` (no
se suben). `ffprobe`: `h264`, `High`, 320x180, 480 / 240 fotogramas, solo
una pista de vídeo.

Fotogramas (ampliados x2 sin suavizar para ver las líneas de 1 px):

- `ex7_mv_bunny.png`: recorte del minuto 60, fotograma 178.
  El conejo se mueve y tiene flechas largas casi verticales; las flores del
  primer plano y el cielo, quietos, solo tienen puntos.

  ![](ex7_mv_bunny.png)
- `ex7_mv_pan.png`: `bbb_20s`, fotograma 41 (paneo del
  principio). Flechas largas en el cielo liso: vectores del encoder, no
  movimiento real (ver punto 6 de arriba).

  ![](ex7_mv_pan.png)
- `ex7_mv_synthetic.png`: vídeo sintético (fondo gris
  quieto + cuadrado `testsrc` a 5 px/fotograma hacia la derecha), sin
  `block`, ampliado x4. Flechas hacia la derecha en el cuadrado, puntos
  en el fondo.

  ![](ex7_mv_synthetic.png)

Los fotogramas con más movimiento se buscaron automáticamente: se pinta
solo `codecview=mv=pf` (sin recodificar) y se cuentan los píxeles que
cambian respecto al original en cada fotograma (mediana 231 en
`bbb_20s`, máximo 2 992 en el fotograma 41).
