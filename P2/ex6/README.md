# P2 · Ejercicio 6 – GUI

> **GUI.** Build a frontend for your monster API, with AI: any language, tool or framework. Upload a video, choose codec or ladder, see the progress, play the result. A cool website is also accepted: be creative!
>
> **Deliver:** a working demo

| Qué se entrega | Dónde está |
|---|---|
| La web | <http://localhost:8000> con Docker en marcha · [`app/static/`](../../app/static) |
| Trabajos y progreso | `POST /video/jobs`, `GET /video/jobs/{id}` y `GET /video/jobs/{id}/file` · [`app/routers/jobs.py`](../../app/routers/jobs.py) · [`services/jobs.py`](../../services/jobs.py) |
| Tests | [`test_jobs.py`](../../tests/test_jobs.py) · [`test_api_jobs.py`](../../tests/test_api_jobs.py) |
| Log del agente | [`agent_logs/p2_ex6_gui.md`](../../agent_logs/p2_ex6_gui.md) |

## Cómo probarla

1. `docker compose up --build -d`
2. Abrir <http://localhost:8000>
3. Soltar un vídeo (hasta 100 MB), elegir la salida y pulsar **Convertir**.

## La web

Es un rack de estudio con tres módulos, en el orden de la señal: entrada, proceso y salida.

![La ladder lista para ver](web_ladder.png)

- **Entrada:** se arrastra el vídeo o se elige, y enseña su miniatura, tamaño y duración.
- **Proceso:** una tecla por códec y otra para la ladder. El fader del bitrate es logarítmico y empieza en el valor de nuestra ladder (ex4) para la resolución del vídeo.
- **Salida:** el progreso, el resultado listo para ver y descargar, y cuánto ocupa comparado con el original. Con la ladder sale el reproductor adaptativo del ex5.

El porcentaje es de verdad: son los segundos de vídeo que ffmpeg dice que lleva codificados.

![Progreso](web_progreso.png)

También se adapta al móvil: [captura](web_movil.png).

## Cómo funciona

1. La web sube el vídeo a `POST /video/jobs`, que contesta al momento con un id.
2. Un hilo de la API hace los trabajos de uno en uno, con los mismos services de los ejercicios 2 y 5.
3. ffmpeg escribe por dónde va con `-progress` en el volumen que comparten los dos contenedores, y la API lo lee.
4. La web pregunta cada medio segundo hasta que acaba.

HTML, CSS y JavaScript sin framework ni compilación: la sirve la propia API y no hace falta otro contenedor. El reproductor del ex5 pasó a [`player.js`](../../app/static/player.js) para usarlo en las dos páginas sin copiarlo.

## Qué falló y cómo se arregló

| Qué falló | Cómo se vio | Arreglo |
|---|---|---|
| El fader ponía 3900 y 490 kb/s en vez de 4000 y 500 | En la captura de la prueba | Diez veces más posiciones |
| El vídeo convertido salía en negro hasta darle al play | En la misma captura | Empieza solo y sin sonido |
| La prueba automática de la ladder no acababa nunca | Pasados los 90 s de espera | El fallo era de la prueba: pulsaba la palabra «ladder» del texto y no la tecla |

## Límites

- Los trabajos están en memoria: si la API se reinicia, se pierden. Como mucho hay 3 pendientes, y se guardan los 5 últimos vídeos.
- H.265 no se ve en todos los navegadores. En ese caso la web lo dice y ofrece la descarga.
- El reproductor de la ladder necesita internet, porque hls.js viene de un CDN.
- Las tipografías son [Saira Semi Condensed](https://fontsource.org/fonts/saira-semi-condensed) y [DSEG](https://github.com/keshikan/DSEG), las dos con licencia OFL.
