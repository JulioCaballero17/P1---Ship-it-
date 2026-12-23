# P2 · Ejercicio 10 – The final video

> **The final video.** A 3-minute video showing off your monster API. Plus one page, written by you, without AI: across the 4 practices, what would you use AI for in a real job, and what not?
>
> **Deliver:** the video + the reflection

| Qué se entrega | Dónde está |
|---|---|
| Vídeo, 2:55 | [YouTube](https://www.youtube.com/watch?v=dEUlh2iG_zI) |
| Reflexión | [Más abajo](#reflexión) |
| Log del agente | [`agent_logs/p2_ex10_video.md`](../../agent_logs/p2_ex10_video.md) |

El vídeo lo grabó y montó la IA (Claude) por encargo de Alex. La web que se ve es la nuestra, funcionando de verdad, y las esperas aceleradas están marcadas.

Imágenes y sonido de prueba: *Big Buck Bunny*, (c) 2008 Blender Foundation, [peach.blender.org](https://peach.blender.org), licencia [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).

## Reflexión

*Texto de Alex.*

### Qué nos ahorró más tiempo

En lo que más nos ayudó diría que fue en la web y los tests, además del refactor y los README. También nos hizo ahorrarnos muchas líneas de código para montar todo el repositorio y reorganizar la entrega para que quede más limpia. No fue solo copiar, pegar y entregar: al revisar el refactor y los README nos leimos todo lo que había salido y procuramos entender cómo encajaba. Todos los pull requests fueron hechos con la PowerShell de Windows usando comandos proporcionados con la IA, ya que yo (alex) no estoy del todo familiarizado con github y me era mucho más cómodo hacerlo así.

### Qué error nos hizo perder más tiempo

Lo que más nos hizo perder el tiempo fueron los contenedores de hace 13 días (aunque también tuvimos el enlace roto de Big Buck Bunny, buscar dónde contestar a CodeRabbit y el número del issue mal puesto). Estabamos intentando levantar el entorno de forma limpia y reproducible para que el flujo completo nos fuera bien, y nos fiamos de algo que en principio ya estaba bien de hace tiempo. Lo primero que probamos fue reiniciar y ajustar lo “evidente” sin mirar a fondo el estado real. La próxima vez haría un repaso rápido antes de tocar código, y anotaría bien referencias como el issue o el hilo desde el minuto uno.

### Qué no dejaríamos hacer sola a la IA

No le dejaría hacer sola ni la interpretación de resultados ni la validación final. En Codec Wars, si la primera medida daba ganador a H.265 y, bien medida, ganaba AV1, lo cual no tiene sentido.Los tests en verde de Claude solo demuestran que no se rompía el código, pero realmente no validaba si tenia sentido o no, no piensa. Siempre revisaría a mano la salida visual real, las métricas clave y los comentarios de revisión antes de dar algo por bueno.

### Que entendemos peor

Defender con soltura cosas como VMAF o cómo se comporta de verdad la cola de trabajos bajo carga, más allá de lo superficial (y, si me apuras, afinar los bordes de HLS, Docker o git cuando se tuercen). Llego bien hasta explicar el qué y el para qué a alto nivel, pero me no sabría con certeza por qué una métrica sube o baja o cómo se recupera una cola ante fallos raros.
