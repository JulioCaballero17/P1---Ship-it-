"""Codec Wars (P2, ex3), parte 3: la gráfica, a partir de medidas.json.

Necesita matplotlib (no está en los requirements: solo se usa aquí)::

    pip install matplotlib
    python P2/ex3/grafica.py
"""

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

AQUI = Path(__file__).resolve().parent
NOMBRES = {"vp8": "VP8", "vp9": "VP9", "h265": "H.265", "av1": "AV1"}
COLORES = {"vp8": "#257de0", "vp9": "#f47230", "h265": "#00b894",
           "av1": "#f2a600"}
# VP9 y H.265 tienen casi la misma nota: el marcador distinto y el hueco
# de H.265 dejan ver los dos.
MARCAS = {"vp8": "o", "vp9": "s", "h265": "D", "av1": "^"}
TINTA, GRIS, REJILLA = "#191919", "#666666", "#e7e7e7"
OBJETIVO = 300


def main() -> None:
    medidas = json.loads((AQUI / "medidas.json").read_text("utf-8"))
    plt.rcParams.update({"font.size": 11, "text.color": TINTA,
                         "axes.edgecolor": REJILLA, "xtick.color": GRIS,
                         "ytick.color": GRIS, "axes.labelcolor": GRIS})
    fig, (calidad, tiempo) = plt.subplots(
        1, 2, figsize=(12, 5), width_ratios=[3, 2], layout="constrained")

    for codec, nombre in NOMBRES.items():
        puntos = [m for m in medidas if m["codec"] == codec]
        calidad.plot([m["real_kbps"] for m in puntos],
                     [m["vmaf"] for m in puntos], color=COLORES[codec],
                     marker=MARCAS[codec], markersize=9, linewidth=2,
                     linestyle="--" if codec == "h265" else "-",
                     markerfacecolor="white" if codec == "h265"
                     else COLORES[codec], markeredgewidth=2, label=nombre)
    calidad.set_title("Calidad a igual bitrate (más arriba, mejor)",
                      loc="left", fontweight="bold")
    calidad.set_xlabel("Bitrate real del vídeo (kb/s)")
    calidad.set_ylabel("VMAF medio")
    calidad.set_ylim(45, 95)
    calidad.legend(frameon=False, loc="lower right")
    calidad.grid(color=REJILLA, linewidth=0.8)

    filas = [m for m in medidas if m["objetivo_kbps"] == OBJETIVO]
    barras = tiempo.barh([NOMBRES[m["codec"]] for m in filas],
                         [m["tiempo_s"] for m in filas], height=0.5,
                         color=[COLORES[m["codec"]] for m in filas])
    tiempo.bar_label(barras, padding=5, color=TINTA, labels=[
        f"{m['tiempo_s']:.1f} s".replace(".", ",") for m in filas])
    tiempo.invert_yaxis()
    tiempo.set_title(f"Tiempo a {OBJETIVO} kb/s (más corto, mejor)",
                     loc="left", fontweight="bold")
    tiempo.set_xlabel("Segundos por petición (mediana de 3)")
    tiempo.set_xlim(0, 8.5)
    tiempo.grid(axis="x", color=REJILLA, linewidth=0.8)
    tiempo.tick_params(axis="y", colors=TINTA, length=0)

    for ejes in (calidad, tiempo):
        ejes.set_axisbelow(True)
        ejes.spines[["top", "right"]].set_visible(False)
    fig.savefig(AQUI / "codec_wars.png", dpi=130, facecolor="white")


if __name__ == "__main__":
    main()
