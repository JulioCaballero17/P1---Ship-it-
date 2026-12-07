"""Routers de la API: un módulo por grupo de endpoints.

- ``color.py``: ``POST /color/rgb-to-yuv``
- ``image.py``: ``POST /image/resize`` y ``POST /image/chroma``
- ``jpeg.py``:  ``POST /jpeg/encode``

``app/main.py`` los registra con ``app.include_router(...)``. Los routers
solo reciben la petición, validan, llaman a ``services/`` y devuelven la
respuesta: no contienen fórmulas ni comandos de ffmpeg.

Fuente: https://fastapi.tiangolo.com/tutorial/bigger-applications/
"""
