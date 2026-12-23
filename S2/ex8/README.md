# S2 · Ejercicio 8 – Histograma YUV

> **YUV histogram.** Create an endpoint that outputs a video showing the YUV histogram. Hint: FFmpeg histogram filter.
>
> **Deliver:** endpoint + a screenshot of the result

| Qué se entrega | Dónde está |
|---|---|
| Endpoint | `POST /video/histogram` · [`app/routers/video.py`](../../app/routers/video.py) · [`services/video_histogram.py`](../../services/video_histogram.py) |
| Tests | [`test_video_histogram.py`](../../tests/test_video_histogram.py) · [`test_api_video_histogram.py`](../../tests/test_api_video_histogram.py) |
| Captura | [`ex8_histogram.png`](ex8_histogram.png) |
| Prompt, revisión y verificación | [PROMPTS.md, ejercicio 8 del S2](../../PROMPTS.md#ejercicio-8--histograma-yuv) |
| Log del agente | [`ex8_histogram.md`](../../agent_logs/ex8_histogram.md) |

`POST /video/histogram` (`app/routers/video.py`, service
`services/video_histogram.py`). Entrada: un vídeo. Salida: MP4 de
**896x360** (H.264 High, `yuv420p`, sin audio). A la izquierda está el
vídeo (640x360) y a la derecha, para **cada fotograma**, su histograma
**Y, U, V** (256x360).

## Captura

`ex8_histogram.png`: segundo 6 de `media/bbb_20s.mp4`
(nubes rosas y árboles), sacado de la salida de **Docker**.

![](ex8_histogram.png)

## Comando

```bash
curl -F "file=@media/bbb_20s.mp4" -o media/ex8_hist_docker.mp4 \
  http://localhost:8000/video/histogram
```

Lo que ejecuta el worker (`FILTRO_HISTOGRAMA`, aquí en varias líneas):

```bash
ffmpeg -y -i entrada -filter_complex "
  [0:v:0]format=yuv420p|yuv422p|yuv444p,split=2[v][h];
  [v]scale=640:360:force_original_aspect_ratio=decrease:force_divisible_by=2,
     pad=640:360:(ow-iw)/2:(oh-ih)/2,setsar=1[izq];
  [h]histogram=display_mode=stack:level_height=108:scale_height=12:components=7[der];
  [izq][der]hstack=inputs=2,format=yuv420p[out]" \
  -map "[out]" -c:v libx264 -crf 18 -pix_fmt yuv420p -an salida.mp4
```

| Pieza | Qué hace |
|---|---|
| `format=yuv420p\|yuv422p\|yuv444p` | Hace que `histogram` reciba YUV de 8 bits. Si la entrada ya es uno de esos tres formatos (BBB es `yuv420p`), no se toca y U/V se cuentan con las muestras de croma reales. Si no, se convierte (ver abajo). |
| `split=2[v][h]` | Duplica el vídeo: una copia para mostrarlo y otra para medirlo. El histograma se mide **antes** de escalar, así cuenta los píxeles originales y no los interpolados. |
| `scale=...:force_original_aspect_ratio=decrease:force_divisible_by=2` | Hace que el vídeo quepa en 640x360 sin deformarlo, con un tamaño par. |
| `pad=640:360:(ow-iw)/2:(oh-ih)/2` | Lo centra y rellena con negro si no es 16:9. |
| `setsar=1` | Deja los píxeles cuadrados en la salida. |
| `histogram=display_mode=stack` | Pone las 3 gráficas una **debajo** de otra (`parade` las pondría en fila, y `overlay` las pintaría una encima de otra). |
| `level_height=108:scale_height=12` | Cada gráfica mide 108 px de alto, más una barra de 12 px. En total, 3 x (108 + 12) = **360**, el mismo alto que el vídeo. `hstack` lo necesita. |
| `components=7` | Máscara de bits: 1 (Y) + 2 (U) + 4 (V) = 7. El 8 sería el alfa. |
| `hstack=inputs=2` | Pone el vídeo y el histograma uno al lado del otro: 640 + 256 = 896. |
| `format=yuv420p` (al final) | `histogram` saca `yuv444p` (comprobado con ffprobe), y se pasa a 4:2:0 para que lo reproduzca cualquier navegador. |
| `-map "[out]"`, `-an` | La salida es solo lo que sale del grafo, sin audio (como en el ex7). |
| `-c:v libx264 -crf 18` | Las barras son líneas de 1 px: con más calidad se emborronan menos (el mismo motivo que en el ex7). |

## Por qué lo que se dibuja es Y, U, V y no R, G, B

`histogram` **no convierte nada**: dibuja los planos del formato de píxel
que le llega. Prueba con un vídeo rojo puro guardado en RGB (FFV1 `gbrp`),
leyendo en qué columna está el pico de cada gráfica:

| Filtro | Picos de las 3 gráficas |
|---|---|
| `histogram` (sin `format` delante) | 254, 0, 0 → son los planos RGB |
| `format=yuv420p\|yuv422p\|yuv444p,histogram` | **81, 90, 240** → Y, Cb y Cr del rojo en BT.601 (rango limitado) |

Con BBB (H.264 `yuv420p`) daría igual, porque ya es YUV. Pero con el
`format` delante el endpoint dibuja YUV con cualquier entrada. Lo
comprueban `test_real_entrada_rgb_tambien_dibuja_yuv` y
`test_real_rojo_dibuja_y_u_v`.

Las barras de escala bajo cada gráfica también lo dicen:

- la de Y va de negro a blanco;
- la de U va de verde-amarillo a azul-violeta (Cb = diferencia de azul);
- la de V va de verde a rojo-rosa (Cr = diferencia de rojo).

Si fueran R, G y B, las barras serían rojo, verde y azul.

## Cómo se lee el histograma

- **Eje X** (256 columnas): el valor de la componente, de 0 a 255, de
  izquierda a derecha.
- **Altura de cada columna**: cuántos píxeles del fotograma tienen ese
  valor. Es una escala lineal, normalizada al pico más alto de esa
  gráfica, así que solo se comparan formas, no alturas entre gráficas.
- El histograma cambia en **cada fotograma**: en el vídeo se ve moverse al
  cambiar el plano.

Medidas reales de `bbb_20s.mp4` (fotograma decodificado en `yuv420p` y
contado con numpy; p5–p95 es el rango donde cae el 90 % central):

| t | Escena | Y: media / moda / p5–p95 | U: p5–p95 (en 128 ± 16) | V: p5–p95 (en 128 ± 16) |
|---|---|---|---|---|
| 1 s | título, casi negro | 59 / 60 / 47–65 | 125–129 (100 %) | 125–131 (100 %) |
| 6 s | nubes rosas + árboles (captura) | 171 / 203 / 85–229 | 102–137 (88 %) | 102–149 (57 %) |
| 17 s | pájaro, cielo azul | 150 / 157 / 77–214 | 98–155 (46 %) | 111–148 (87 %) |

**Forma de Y (luma = brillo).** En la captura (6 s), Y está muy cargada
a la **derecha**, con un pico alto hacia 200–230: es el cielo y las nubes,
casi blancos, que ocupan media imagen. Hay una cola larga y baja hacia la
izquierda, que son los árboles, más oscuros y con mucha textura (muchos
valores distintos, pocos píxeles en cada uno). La forma de Y es la
exposición de la imagen:

- cargada a la izquierda = imagen oscura. En el título (1 s), todo Y cae
  en 47–65 y es un pico estrecho;
- cargada a la derecha = imagen clara;
- estrecha = poco contraste;
- ancha = mucho contraste.

Y nunca baja de 16 ni sube de 235 (mín. 15, máx. 237 por el redondeo del
encoder): es **rango limitado** (`tv`), donde 16 es el negro y 235 el
blanco.

**Por qué U y V se concentran alrededor de 128.** U = Cb (azul menos luma)
y V = Cr (rojo menos luma) son **diferencias de color**, con un offset de
128. Un gris (R = G = B) da U = V = 128 exactos (lo comprueba
`test_real_gris_tiene_u_y_v_en_128`). Cuanto más lejos de 128, más
saturado está el color:

- U > 128 tira a azul y U < 128 a amarillo;
- V > 128 tira a rojo y V < 128 a verde.

BBB es poco saturado (cielo claro, nubes pastel, sombras grises), así que
la mayoría de píxeles tiene poco color. En la captura, el 88 % de U está
a menos de 16 de 128 y U solo usa 102–137 de su rango (16–240), mientras
que Y usa 85–229. Aun así se ven detalles:

- V tiene un pico en **146** (> 128): son las **nubes rosas** (algo de
  rojo).
- U tiene la moda en 119 (< 128): los árboles verde-amarillos.
- A los 17 s, U se va hacia **154**: es el **cielo azul** detrás del
  pájaro.

**Relación con la compresión.** Esto explica por qué el submuestreo de
croma del ex3 apenas se nota. U y V tienen mucha menos información que Y
(un histograma estrecho quiere decir poca varianza): guardarlas a 1/4
de resolución (4:2:0) pierde poco. Y Y, que es la que tiene el detalle y
el rango, se queda entera.

## Límite de duración (Docker, worker con 1 CPU)

Hay que recodificar 896x360 a 24 fps, y el worker espera como mucho 30 s
(`FFMPEG_TIMEOUT`):

| Entrada (320x180) | Resultado | Tiempo total de la petición |
|---|---|---|
| `bbb_20s.mp4` (20 s) | 200 | 10,7 s |
| primeros 40 s de `bbb.mp4` | 200 | 21,3 s |
| primeros 60 s de `bbb.mp4` | **500** (timeout) | 30,5 s |

En local (Mac, todos los núcleos) los 20 s tardan 0,7 s.

## Errores

| Caso | Dónde | Respuesta |
|---|---|---|
| `media/no_video.txt` | local y Docker | 400 `El archivo no es un vídeo válido o está corrupto.` |
| archivo vacío | local y Docker | 400 `El archivo está vacío.` |
| sin `file` | local | 422 |
| vídeo demasiado largo (60 s) | Docker | 500 (timeout del worker) |
