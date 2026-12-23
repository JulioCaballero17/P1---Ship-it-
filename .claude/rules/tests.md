---
paths:
  - "tests/**"
---

# Tests

- Un test nuevo tiene que fallar sin el cambio que prueba. Compruébalo.
- Vídeos sintéticos y cortos (`tests/helpers.py`), nunca BBB. Mira si el helper ya existe antes de escribir otro.
- Nada que dependa de la versión de ffmpeg o del sistema operativo. Si no hay más remedio, `skipif` con el motivo.
- No bajes un `assert` para que pase: arregla el código o explica por qué el test estaba mal.
