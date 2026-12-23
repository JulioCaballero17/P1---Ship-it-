# P2 · Ejercicio 5 – Stream it

> **Stream it.** Package your ladder as HLS or DASH (master playlist / MPD). Play it in a web player and show the quality switching between renditions.
>
> **Deliver:** a video or GIF of the player switching quality

| Qué se entrega | Dónde está |
|---|---|
| GIF del reproductor cambiando de calidad | [abajo](#el-reproductor) |
| Empaquetado en HLS | `POST /video/hls` · [`services/video_hls.py`](../../services/video_hls.py) |
| Servir el stream y el reproductor | `GET /streams/{id}/…` y `GET /player` · [`app/routers/stream.py`](../../app/routers/stream.py) · [`player.html`](../../app/static/player.html) |
| Tests | [`test_video_hls.py`](../../tests/test_video_hls.py) · [`test_api_stream.py`](../../tests/test_api_stream.py) |
| Log del agente | [`agent_logs/p2_ex5_hls.md`](../../agent_logs/p2_ex5_hls.md) |

## El reproductor

![El reproductor cambiando de calidad](player.gif)

Al doble de velocidad. La calidad está en **Automática** todo el rato: solo se toca la conexión, y el reproductor decide.

| Segundo del vídeo | Qué pasa |
|---:|---|
| 0,0 | Empieza en 720p, sin saber aún cómo es la conexión |
| 2,1 | Sube a 1080p |
| 6,7 | Conexión limitada a 0,8 Mb/s |
| 14,1 | Baja a 360p, sin pararse |
| 20,6 | Conexión a 3 Mb/s |
| 32,6 | Conexión sin límite |
| 36,1 | Sube a 480p |
| 44,1 | Sube a 720p, y ya está bajando trozos de 1080p |

Entre que cambia la conexión y cambia la imagen pasan unos segundos porque primero se ve lo que ya estaba descargado (el búfer, de unos 6 s).

## Cómo funciona

1. `POST /video/hls` crea la ladder del ex4 y corta cada versión en trozos de 2 segundos.
2. `master.m3u8` dice qué versiones hay y cuánta conexión pide cada una. Cada versión tiene su `index.m3u8` con la lista de trozos.
3. El reproductor ([hls.js](https://github.com/video-dev/hls.js)) mide cuánto tarda en bajar cada trozo y elige de qué versión pide el siguiente.

El cambio no se nota como un corte porque todas las versiones tienen un fotograma I en los mismos instantes, y cada trozo empieza en uno. Es el motivo de alinearlos en el ex4.

- **Por qué HLS y no DASH:** Safari y los iPhone reproducen HLS sin ayuda, y en el resto basta con hls.js.
- **Por qué trozos de 2 s:** Apple recomienda 6. Con 2 se reacciona antes, a cambio de más peticiones, y el cambio se ve en un vídeo corto.
- **No se recodifica al empaquetar:** es `-c copy`. Todo el tiempo se va en la ladder.
- **La conexión simulada** la hace el servidor: con `?kbps=800` envía el trozo a 800 kb/s de verdad.

## Cómo probarlo

```text
curl.exe -F "file=@media/bbb_1080p_60s.mp4" http://localhost:8000/video/hls
```

Un minuto en 1080p tarda unos 2 minutos. Después, abrir <http://localhost:8000/player>: sin `id`, enseña el último stream. Se guardan los 5 últimos.

En el Docker de Alex (Windows, Chrome), con 60 s de Big Buck Bunny:

![El reproductor en Docker](ex5_docker.png)

## Qué falló y cómo se arregló

| Qué falló | Cómo se vio | Arreglo |
|---|---|---|
| Con la conexión mala, **el vídeo se paraba** en vez de bajar de calidad | Probando el reproductor en Chrome: el búfer llegó a 0 | El agente simulaba la lentitud en el navegador y hls.js no se enteraba hasta el final. Ahora la hace el servidor |
| Quedaba un hueco grande debajo del vídeo | En la misma captura | Se reordenó la página |
| En el mapa faltaban por pintar dos trozos que sí se habían visto (el 8 y el 17 de la captura de Docker) | Al mirar la captura de Alex | Se pintan al descargarse (`FRAG_LOADED`) y no al entrar en el búfer. En el entorno del agente no se llegó a reproducir |

## Límites

- hls.js se carga de un CDN, así que el reproductor necesita internet. Va con versión fija y `integrity`: si el archivo cambia, el navegador no lo ejecuta.
- El GIF se grabó en el entorno del agente, con el mismo código y el `worker.sh` de verdad.
- En un iPhone se vería el vídeo, pero no el mapa de trozos ni los botones de calidad. No se ha probado.
