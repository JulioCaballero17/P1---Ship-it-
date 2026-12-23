# Evaluación de la IA – P2

> **Deliver:** `AI_EVALUATION.md` with real cases: iterations, bugs introduced, when it lied or got lost, where it shined and where it failed.

El agente principal fue **Claude Opus 5.6**. **CodeRabbit** revisó el ejercicio 7 y **Gemini** participó en el S2. Alex hizo las pruebas en Docker, los PR y las decisiones.

> **Ojo:** este texto lo ha redactado la propia IA que se evalúa, a partir de los commits, los logs y las capturas del repo. Por eso cada caso enlaza a su prueba.

## Resumen

La IA programa rápido y bien cuando el resultado se puede comprobar con un test. Falla cuando **da algo por hecho sin comprobarlo**. Casi todos los errores graves pasaban los tests, y se vieron al medir, al probar con vídeos raros o cuando miró otro.

## Iteraciones

| Ejercicio | Intentos | Qué hizo falta repetir |
|---|---|---|
| [1 – Agente](P2/ex1/README.md) | 1 | Nada |
| [2 – Conversor](P2/ex2/README.md) | 1 en el código, 3 en Docker | Enlace roto y contenedores viejos |
| [3 – Codec Wars](P2/ex3/README.md) | 2 | La medida de VMAF |
| [4 – Ladder](P2/ex4/README.md) | 2 | Los bitrates |
| [5 – Streaming](P2/ex5/README.md) | 3 | Dos veces el reproductor |
| [6 – GUI](P2/ex6/README.md) | 2 | Detalles de la web |
| [7 – Volumen](P2/ex7/README.md) | 2 | Lo que encontró CodeRabbit |
| [8 – Refactor](P2/ex8/README.md) | 2 | Una función que seguía siendo compleja |

## Cuando mintió o se perdió

**Dio un enlace que no existía.** Para descargar Big Buck Bunny pasó una dirección con toda seguridad, y era un error 404. Se guardó una página web con nombre de vídeo y las cuatro conversiones fallaron. Lo encontró Alex al probar. ([ex2](P2/ex2/README.md))

**Dio un ganador equivocado.** En Codec Wars, su primera medida decía que ganaba H.265. Comparaba fotogramas distintos, porque WebM y MP4 no guardan igual los tiempos. Bien medido, gana AV1:

| VMAF en el ensayo | VP8 | VP9 | H.265 | AV1 |
|---|---:|---:|---:|---:|
| Mal medido | 65,5 | 70,9 | **83,9** | 72,7 |
| Corregido | 76,4 | 82,5 | 83,9 | **84,6** |

Lo encontró la propia IA, al ver que tres códecs tenían un fotograma con un 0. Un número creíble habría pasado. ([ex3](P2/ex3/README.md))

**Se inventó el número de un issue.** Supuso que sería el #22 y lo puso en el PR. El #22 era el propio PR. ([ex7](agent_logs/p2_ex7_loudness.md))

**Arregló algo sin poder reproducirlo.** Alex vio dos trozos sin pintar en el reproductor. A la IA no le pasaba, así que el arreglo (`750ad66`) sale de una suposición. Lo dejó escrito, pero no está demostrado. ([ex5](P2/ex5/README.md))

## Bugs que introdujo

| Bug | Commit | Quién lo encontró |
|---|---|---|
| La ladder daba a 480p y 360p bitrates mal repartidos | `fa057f1` → `1640f03` | La IA, al medir con VMAF |
| El vídeo se paraba con mala conexión en vez de bajar de calidad | Antes de `a2e6cd8` | La IA, al probarlo en Chrome |
| Dos trozos del mapa sin pintar | `a2e6cd8` → `750ad66` | Alex, en una captura |
| Pedías −14 LUFS y podía salir a −29,7 | `a28744f` → `a370154` | CodeRabbit |
| Medía una pista de audio y normalizaba otra | `a28744f` → `a370154` | CodeRabbit |
| No contaba los picos del final | `a28744f` → `a370154` | CodeRabbit |
| El pico podía pasarse de −1 dBTP con vídeos largos (salió −0,7) | `a370154` → el commit que añade esta fila | La IA, al preparar el vídeo del ex10 |

Los tres de CodeRabbit son los más interesantes: había 37 tests del volumen y pasaban todos. Los había escrito la misma IA que el código, así que no probaban lo que ella no había pensado.

![Resumen de CodeRabbit](P2/ex7/coderabbit.png)

## Dónde brilló

- **Medir antes de decidir.** Probó 24 combinaciones de resolución y bitrate para la ladder y corrigió su primera propuesta, que gastaba más. La final baja un 30 % el total. ([ex4](P2/ex4/README.md))
- **Refactorizar con red.** Quitó un 22 % del código del router de vídeo y comprobó con 55 llamadas que la API contestaba igual. ([ex8](P2/ex8/README.md))
- **Buscar casos raros cuando se lo propone.** Un vídeo de 65x49 y un audio 5.1 rompían el conversor, y los encontró antes de entregarlo. ([ex2](P2/ex2/README.md))
- **No obedecer a otra IA sin comprobar.** CodeRabbit acertó con el fallo del volumen, pero su solución empeoraba algunos audios. ([ex7](P2/ex7/README.md))
- **Gemini, avisando.** En el S2 encontró un fallo de tildes en Windows que nadie le había pedido buscar. Se arregló en `77109a9`. ([S2, ex10](S2/ex10/README.md))

## Dónde falló

- **Lo que está fuera del código:** enlaces, números de issue, permisos de GitHub. Ahí no hay test que le avise.
- **Su entorno no es el nuestro.** En Docker, VP8 salió peor que en su ensayo y no se sabe por qué. Los contenedores viejos tampoco los podía ver.
- **Es optimista con sus propios tests.** Muchos y en verde no quiere decir que cubran lo importante.

## Qué haríamos distinto

1. Pedirle que **mida** antes de creer un número.
2. Que **otra IA** revise el código. Encontró en minutos lo que 37 tests no vieron.
3. Probar siempre en Docker con un vídeo de verdad, no solo con los sintéticos.
4. Abrir a mano cada enlace que dé.
