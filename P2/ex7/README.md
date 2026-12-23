# P2 · Ejercicio 7 – AI writes, AI reviews

> **Deliver:** link to the PR with the AI review + your justified decision

| Qué se entrega | Dónde está |
|---|---|
| Issue | [#24](https://github.com/JulioCaballero17/P1---Ship-it-/issues/24) |
| PR con la revisión de la IA | [PR en el fork](https://github.com/alexcarrascal99/P1---Ship-it-/pull/1) |
| El mismo PR en este repo | [#22](https://github.com/JulioCaballero17/P1---Ship-it-/pull/22) |
| Decisión | [Más abajo](#decisión) |
| Endpoints | `POST /video/loudness` y `POST /video/normalize` · [`services/video_loudness.py`](../../services/video_loudness.py) |
| Log del agente | [`agent_logs/p2_ex7_loudness.md`](../../agent_logs/p2_ex7_loudness.md) |

La función mide el volumen de un vídeo (LUFS, rango y pico real) y lo lleva al de las plataformas de streaming, −14 LUFS, sin recodificar la imagen. La escribió Claude y la revisó CodeRabbit.

La revisión está en un fork porque CodeRabbit solo lo puede instalar el dueño del repo, que es Julio. Tampoco saltó sola: en repos con menos de 10 estrellas hay que pedirla a mano.

El orden no fue el ideal: el encargo se le dio al agente en el chat, y el issue se publicó después de abrir el PR.

## Decisión

**No mergear la primera versión. Arreglar lo que encontró y mergear después.**

- CodeRabbit le puso un riesgo de 3 sobre 5, y tenía razón: con algunos vídeos el resultado era incorrecto y la API no avisaba.
- Los tests pasaban todos. Los fallos estaban en casos que nadie había probado, así que se añadió un test para cada uno.
- Se comprobó cada aviso antes de tocar nada, y uno no se arregló como proponía.

![Resumen de CodeRabbit](coderabbit.png)

| Qué dijo CodeRabbit | ¿Tenía razón? | Qué se hizo |
|---|---|---|
| **Importante.** `loudnorm` en una pasada puede quedarse lejos del objetivo | Sí: pidiendo −14, un audio salía a −29,7 LUFS | Arreglado, pero de otra forma: ver abajo |
| Se mide el audio marcado como predeterminado y se normaliza el primero | Sí: daba −41,8 LUFS en vez de −21,8 | Se elige siempre el primero |
| No cuentan los picos de los últimos milisegundos | Sí: daba −20 dBTP en vez de −0,9 | Se añaden 0,1 s de silencio al medir |
| Un test no funciona en Windows, que no admite `:` en una carpeta | Sí, por las normas de Windows. No se ejecutó allí | Ese caso se salta en Windows |
| `/loudness` mide los canales originales y `/normalize` la mezcla a estéreo | Es así a propósito | Explicado en la documentación del endpoint |

## Por qué no se usó su solución

Para el primer fallo proponía `loudnorm` en dos pasadas. Se comparó con un limitador que mide el resultado y corrige. Volumen final pidiendo −14 LUFS:

| Audio | `loudnorm`, 1 pasada | `loudnorm`, 2 pasadas | Limitador |
|---|---:|---:|---:|
| Big Buck Bunny, 20 s | −14,3 | −14,1 | −14,2 |
| Tono flojo con un golpe al principio | −29,7 | −15,7 (pico −0,5) | **−14,0** |
| Silencio y un tono corto | −12,7 | −14,0 | −14,0 |
| Tono fuerte solo al final | −10,9 | −16,8 | **−13,9** |
| Un minuto con golpes cada 7 s | −15,3 | −15,1 | **−14,0** |
| Casi silencio con un golpe de 10 ms | −18,3 | −28,1 | −18,1 |

Dos pasadas arreglan unos casos y estropean otros, y en uno el pico pasa del límite de −1 dBTP.

## Un fallo más, después

Al normalizar Big Buck Bunny entero, el pico salió a −0,7 dBTP: AAC lo sube más de lo previsto. Ahora, si el resultado se pasa de −1, se repite con más margen. No lo vio ninguna de las dos IA en la revisión.

## Límites

- En el último caso de la tabla no se llega a −14 sin pasarse de pico. La API devuelve lo más cercano y dice cuánto mide en las cabeceras `X-Loudness-LUFS` y `X-True-Peak-dBTP`.
- Los audios de la tabla, salvo Big Buck Bunny, son sintéticos y buscan el fallo.
- Los arreglos se probaron con ffmpeg 8.1 en local, no en Docker.
