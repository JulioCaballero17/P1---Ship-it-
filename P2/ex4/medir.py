"""Encoding ladder (P2, ex4): mide el VMAF de cada resolución a varios
bitrates y lo guarda en ``vmaf_por_resolucion.json``.

Codifica como ``services/video_ladder.py`` (x264 ``fast``, un I cada 2 s) y
mide como ``P2/ex3/vmaf.py`` (escalado a 1080p y emparejado por número de
fotograma), usando uno de cada dos fotogramas para ir más rápido. Necesita
un ffmpeg con ``libvmaf`` y ``media/bbb_1080p_20s.mp4``::

    python P2/ex4/medir.py
"""

import json
import subprocess
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ORIGINAL = AQUI.parents[1] / "media" / "bbb_1080p_20s.mp4"
PRUEBAS = {360: (250, 400, 800, 1400),
           480: (250, 400, 600, 800, 1000, 1400, 2800),
           720: (600, 800, 1000, 1400, 2000, 2800, 5000),
           1080: (1400, 2000, 2800, 4000, 5000, 8000)}


def medir(alto: int, kbps: int, carpeta: Path) -> float:
    """VMAF medio del original codificado a ``alto`` y ``kbps``."""
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", str(ORIGINAL), "-an",
         "-vf", f"scale=-2:{alto}", "-c:v", "libx264", "-preset", "fast",
         "-b:v", f"{kbps}k", "-maxrate", f"{int(kbps * 1.1)}k",
         "-bufsize", f"{2 * kbps}k",
         "-force_key_frames", "expr:gte(t,n_forced*2)",
         "-sc_threshold", "0", "-pix_fmt", "yuv420p", "v.mp4"],
        check=True, cwd=carpeta)
    preparar = "scale=1920:1080:flags=bicubic,settb=1/24,setpts=N"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-i", "v.mp4", "-i", str(ORIGINAL),
         "-lavfi", f"[0:v]{preparar}[a];[1:v]{preparar}[b];[a][b]libvmaf="
                   "log_fmt=json:log_path=vmaf.json:n_threads=4:"
                   "n_subsample=2", "-f", "null", "-"],
        check=True, cwd=carpeta)
    datos = json.loads((carpeta / "vmaf.json").read_text())
    return round(datos["pooled_metrics"]["vmaf"]["mean"], 1)


def main() -> None:
    with tempfile.TemporaryDirectory() as carpeta:
        notas = {f"{alto}p": {str(k): medir(alto, k, Path(carpeta))
                              for k in bitrates}
                 for alto, bitrates in PRUEBAS.items()}
    (AQUI / "vmaf_por_resolucion.json").write_text(
        json.dumps(notas, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
