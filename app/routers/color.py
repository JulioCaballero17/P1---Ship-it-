"""Router de color: ``POST /color/rgb-to-yuv``.

Recibe un JSON ``{"r": .., "g": .., "b": ..}`` y devuelve
``{"y": .., "u": .., "v": ..}``. La fórmula NO está aquí: está en
``services/color.py`` (``ColorTranslator.rgb_to_yuv``), el código del S1.

Fuentes:
    - Bigger Applications (``APIRouter``, ``prefix``, ``tags``):
      https://fastapi.tiangolo.com/tutorial/bigger-applications/
    - Request Body: https://fastapi.tiangolo.com/tutorial/body/
    - Response Model: https://fastapi.tiangolo.com/tutorial/response-model/
"""

from fastapi import APIRouter

from app.schemas import RGBIn, YUVOut
from services.color import ColorTranslator

# APIRouter es como una "mini app": agrupa endpoints que luego se añaden a
# la app principal con app.include_router(router) en app/main.py.
#   prefix="/color" -> se antepone a todas las rutas de este router, así
#                      que "/rgb-to-yuv" acaba siendo "/color/rgb-to-yuv".
#   tags=["color"]  -> en /docs salen agrupados bajo el título "color".
router = APIRouter(prefix="/color", tags=["color"])


# response_model=YUVOut: FastAPI valida y documenta la salida con ese
# modelo (en /docs se ve el esquema de la respuesta 200).
@router.post("/rgb-to-yuv", response_model=YUVOut)
def rgb_to_yuv(color: RGBIn) -> YUVOut:
    """Convierte un color RGB (0..255) a YUV (YCbCr de JPEG/JFIF).

    Como el parámetro ``color`` es un ``BaseModel``, FastAPI sabe que viene
    en el cuerpo de la petición como JSON y lo valida antes de llamar a la
    función (si ``r`` no está entre 0 y 255 responde 422 él solo).

    Args:
        color: El color RGB ya validado.

    Returns:
        YUVOut: ``y``, ``u``, ``v`` en float, sin redondear ni recortar
        (decisión R5: el rojo puro da ``v = 255.5``).
    """
    # Toda la "lógica" es una llamada a services/: el router no sabe la
    # fórmula, solo traduce JSON -> argumentos y resultado -> JSON.
    y, u, v = ColorTranslator.rgb_to_yuv(color.r, color.g, color.b)
    return YUVOut(y=y, u=u, v=v)
