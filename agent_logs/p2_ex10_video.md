# P2 – Ejercicio 10: vídeo

- **Agente**: Claude Opus 5.6, en la app de Claude.
- **Encargo de Alex**: hacer el vídeo entero, sin usar música suya. Lo subió él a YouTube.

## Cómo se hizo

1. La API en local, con ffmpeg 8.1 (no en Docker), y la web en Chrome manejada por un script. Se grabó la pantalla en tres tomas: conversión a AV1, ladder y reproductor.
2. Los clips de códecs, vectores, histograma y volumen salen de llamadas a la propia API.
3. Los rótulos son una página HTML, y el montaje se hizo con ffmpeg. El fondo sonoro está generado por código.

| Tramo | Velocidad |
|---|---|
| Conversión a AV1 | x9 |
| Creación de la ladder | x13 |
| Espera a que suba la calidad | x2 |

## Qué falló

- En las primeras tomas salían la barra del navegador y el aviso de traducir.
- Los trozos tenían el color etiquetado de formas distintas, y se unificó a BT.709.
- Al normalizar Big Buck Bunny entero, el pico pasó de −1 dBTP. Era un fallo de la API, y se arregló (ver `P2/ex7/README.md`).
