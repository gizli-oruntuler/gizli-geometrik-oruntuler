"""Abbildung 4 (Bericht) und Übersicht aller 40 Muster (Ek 3) aus tabellen/datensatz_B.csv."""
import csv
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "tabellen", "datensatz_B.csv"), encoding="utf-8")))
LAB = {"C1": "C₁", "C2": "C₂", "D1": "D₁", "D1'": "D₁′", "D2": "D₂", "D2'": "D₂′", "C4": "C₄", "D4": "D₄"}


def draw(ax, r, title=True, short=False):
    M = [[int(ch) for ch in line] for line in r["matrix"].split("/")]
    n = len(M)
    ax.imshow([[1 - v for v in row] for row in M], cmap="gray", vmin=0, vmax=1, interpolation="nearest")
    ax.set_xticks([x - 0.5 for x in range(n + 1)], minor=True); ax.set_yticks([y - 0.5 for y in range(n + 1)], minor=True)
    ax.grid(which="minor", color="#b0b0b0", lw=0.3); ax.tick_params(which="both", length=0, labelbottom=False, labelleft=False)
    for s in ax.spines.values():
        s.set_visible(True); s.set_color("#555555"); s.set_linewidth(0.6)
    if title:
        t = f"{r['code']} · {LAB[r['G']]}" if short else f"{r['code']} · {n}×{n} · {LAB[r['G']]}"
        ax.set_title(t, fontsize=7 if short else 8, loc="center", pad=2)


def main(apply_style=lambda **k: None):
    apply_style(sizes=(9, 8, 7))
    pick = ["S02", "S04", "K02", "K06", "M05", "M03", "Y03", "Y08", "P01", "P02"]
    sel = [next(r for r in rows if r["code"] == c) for c in pick]
    fig, axs = plt.subplots(2, 5, figsize=(6.3, 3.05))
    for ax, r in zip(axs.flat, sel):
        draw(ax, r)
    fig.subplots_adjust(wspace=0.25, hspace=0.35, left=0.02, right=0.98, top=0.93, bottom=0.02)
    fig.savefig(os.path.join(HERE, "Abbildung_4_Anwendungsmuster.png"), dpi=400)
    plt.close(fig)
    fig, axs = plt.subplots(5, 8, figsize=(6.3, 4.6))
    for ax, r in zip(axs.flat, rows):
        draw(ax, r, short=True)
    fig.subplots_adjust(wspace=0.25, hspace=0.45, left=0.01, right=0.99, top=0.96, bottom=0.01)
    fig.savefig(os.path.join(HERE, "Ek3_alle_Muster.png"), dpi=400)
    plt.close(fig)


if __name__ == "__main__":
    main()
