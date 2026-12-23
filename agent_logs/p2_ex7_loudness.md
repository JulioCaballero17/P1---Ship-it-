# P2 – Ejercicio 7: volumen (LUFS)

- **Agente que escribe**: Claude Opus 5.6, en la app de Claude, con una copia del repo en Linux (Python 3.13, ffmpeg 8.1).
- **Agente que revisa**: CodeRabbit, en el PR del fork de Alex.
- **Papel de Alex**: instalar CodeRabbit, abrir los PR, pedir la revisión y decidir.

## 1. Primera versión

```text
a28744f, 057ed4b, 2d05387
704 passed, 1 skipped · cobertura 99.62 %
Big Buck Bunny: de -30.8 a -14.3 LUFS, pico -1.4 dBTP
```

Un fallo encontrado antes del PR: con un 5.1, mezclar a estéreo después de normalizar subía el pico a +1,4 dBTP. Se mezcla antes.

## 2. Conseguir la revisión

1. PR #22 en el repo de Julio: CodeRabbit no contesta, porque no está instalado.
2. Copilot no aparece entre los revisores.
3. Fork de Alex con CodeRabbit y el mismo commit (2d05387). Dice que no revisa solo por tener menos de 10 estrellas.
4. Alex pulsa «Trigger review»: cinco comentarios.

Otro error del agente: dio por hecho que el issue sería el #22, y ese número era el del propio PR. El issue es el #24, y se publicó después.

## 3. Reproducir cada aviso

```text
objetivo -14, tono flojo con golpe   -29.7 LUFS
segundo audio predeterminado         -41.8 LUFS (el primero: -21.8)
golpe en los últimos 40 ms           -20.0 dBTP (el real: -0.9)
```

## 4. Arreglo

```text
a370154
708 passed, 1 skipped · cobertura 99.62 %
flake8 sin errores
```

El limitador no se eligió a la primera: antes se midió la solución de CodeRabbit (dos pasadas) con seis audios. La tabla está en `P2/ex7/README.md`.
