"""Encoding ladder (P2, ex4): VMAF de cada resolución según el bitrate.

Dibuja ``vmaf_por_resolucion.json`` y marca los escalones elegidos.
Necesita matplotlib (no está en los requirements)::

    python P2/ex4/grafica.py
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

AQUI = Path(__file__).resolve().parent
COLORES = {"360p": "#257de0", "480p": "#f47230", "720p": "#00b894",
           "1080p": "#f2a600"}
MARCAS = {"360p": "o", "480p": "s", "720p": "D", "1080p": "^"}
# Escalón -> (kb/s, VMAF medido en el vídeo que devuelve Docker)
LADDER = {"360p": (350, 61.5), "480p": (800, 78.3), "720p": (1800, 89.2),
          "1080p": (4000, 95.5)}
TINTA, GRIS, REJILLA = "#191919", "#666666", "#e7e7e7"


def main() -> None:
    datos = json.loads((AQUI / "vmaf_por_resolucion.json").read_text("utf-8"))
    plt.rcParams.update({"font.size": 11, "text.color": TINTA,
                         "axes.edgecolor": REJILLA, "xtick.color": GRIS,
                         "ytick.color": GRIS, "axes.labelcolor": GRIS})
    fig, ejes = plt.subplots(figsize=(10, 5.6), layout="constrained")
    for nombre, puntos in datos.items():
        ejes.plot([int(k) for k in puntos], list(puntos.values()),
                  color=COLORES[nombre], marker=MARCAS[nombre],
                  markersize=7, linewidth=2, label=nombre)
    for nombre, (kbps, nota) in LADDER.items():
        ejes.plot(kbps, nota, "o", markersize=17, markerfacecolor="none",
                  markeredgecolor=TINTA, markeredgewidth=1.8,
                  label="escalón elegido" if nombre == "1080p" else None)
        ejes.annotate(f"{nombre} · {kbps} kb/s", (kbps, nota),
                      xytext=(-12, 14), textcoords="offset points",
                      ha="right", fontweight="bold")
    ejes.set_xscale("log")
    marcas = [250, 500, 1000, 2000, 4000, 8000]
    ejes.set_xticks(marcas, [str(m) for m in marcas])
    ejes.minorticks_off()
    ejes.set_xlim(170, 9500)
    ejes.set_ylim(45, 105)
    ejes.set_xlabel("Bitrate del vídeo (kb/s, escala logarítmica)")
    ejes.set_ylabel("VMAF medio, escalado a 1080p")
    ejes.set_title("Qué resolución se ve mejor con cada bitrate",
                   loc="left", fontweight="bold")
    ejes.grid(color=REJILLA, linewidth=0.8)
    ejes.spines[["top", "right"]].set_visible(False)
    ejes.legend(frameon=False, loc="lower right")
    fig.savefig(AQUI / "ladder.png", dpi=130, facecolor="white")


if __name__ == "__main__":
    main()
