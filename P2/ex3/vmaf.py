"""Codec Wars (P2, ex3), parte 2: calidad con VMAF.

Lee ``medidas.json`` y los vídeos de ``media/ex3/`` (parte 1), mide el
VMAF de cada uno contra ``media/bbb_20s.mp4`` y lo añade a
``medidas.json``. Necesita un ffmpeg con ``libvmaf``; el de Alpine (el del
contenedor) no lo trae, así que se lanza fuera de Docker::

    python P2/ex3/vmaf.py

Dos detalles que cambian el resultado:

- **Emparejar por número de fotograma** (``settb=1/24,setpts=N``). WebM
  redondea los tiempos a milisegundos y MP4 no; sin esto, libvmaf compara
  fotogramas que no se corresponden y VP8, VP9 y AV1 salen hundidos.
- **Escalar los dos a 1080p.** El modelo ``vmaf_v0.6.1`` está entrenado
  para ver 1080p en una tele. Medido a 320x180, todo sale por encima de 90.
  Se guarda también ese valor (``vmaf_180p``).

Fuentes:
    - Filtro ``libvmaf``: https://ffmpeg.org/ffmpeg-filters.html#libvmaf
    - Modelos y resolución: https://github.com/Netflix/vmaf
"""

import json
import subprocess
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
MEDIA = AQUI.parents[1] / "media"
MEDIDAS = AQUI / "medidas.json"


def vmaf(video: Path, escalar: bool) -> dict:
    """VMAF de ``video`` contra el original: media y peor fotograma."""
    escala = "scale=1920:1080:flags=bicubic," if escalar else ""
    preparar = f"{escala}settb=1/24,setpts=N"
    with tempfile.TemporaryDirectory() as carpeta:
        # Ruta relativa: en Windows, los ":" de "C:\" rompen el filtro.
        filtro = (f"[0:v]{preparar}[a];[1:v]{preparar}[b];"
                  "[a][b]libvmaf=log_fmt=json:log_path=vmaf.json:"
                  "n_threads=4")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(video),
             "-i", str(MEDIA / "bbb_20s.mp4"), "-lavfi", filtro,
             "-f", "null", "-"], check=True, cwd=carpeta)
        datos = json.loads((Path(carpeta) / "vmaf.json").read_text())
    assert len(datos["frames"]) == 480, "tienen que ser 480 fotogramas"
    resumen = datos["pooled_metrics"]["vmaf"]
    return {"media": round(resumen["mean"], 1),
            "peor": round(resumen["min"], 1)}


def main() -> None:
    medidas = json.loads(MEDIDAS.read_text(encoding="utf-8"))
    for m in medidas:
        video = MEDIA / "ex3" / m["archivo"]
        grande = vmaf(video, escalar=True)
        m["vmaf"], m["vmaf_peor"] = grande["media"], grande["peor"]
        m["vmaf_180p"] = vmaf(video, escalar=False)["media"]
        print(f"{m['archivo']:14} VMAF {m['vmaf']} (peor {m['vmaf_peor']}, "
              f"a 180p {m['vmaf_180p']})", flush=True)
    MEDIDAS.write_text(json.dumps(medidas, indent=1) + "\n",
                       encoding="utf-8")


if __name__ == "__main__":
    main()
