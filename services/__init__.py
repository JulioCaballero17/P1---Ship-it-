"""Paquete ``services``: la lógica del seminario S1 ("Build your own JPEG").

Aquí viven las clases y funciones del S1, separadas por tema (color,
resize, zigzag, DCT, RLE, métricas, mini-JPEG y DWT). La API (``app/``)
las importará en el ejercicio 4, por ejemplo::

    from services.dct import DCT

Este archivo no importa nada a propósito: así ``import services`` es
instantáneo y no tiene efectos secundarios, y cada endpoint importa solo
el módulo que necesita.

Fuente: https://docs.python.org/3/tutorial/modules.html#packages
"""
