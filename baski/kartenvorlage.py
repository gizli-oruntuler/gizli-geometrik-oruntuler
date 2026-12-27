"""Druckvorlage: Kartenvorderseiten mit identischen Symbolen (63 x 88 mm, 9 je A4-Seite, mit Schnittmarken)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch

MM = 1 / 25.4
W, H = 63, 88                 # Kartengröße in mm
PW, PH = 210, 297             # A4
X0, Y0 = (PW - 3 * W) / 2, (PH - 3 * H) / 2
PLAN = [("♣", 4), ("♥", 5), ("♠", 1), ("♦", 1)]   # Seiten je Symbol: 36 ♣, 45 ♥, 9 ♠, 9 ♦
RED = "#b2182b"

with PdfPages("Kart_Sablonu_A4.pdf") as pdf:
    for sym, pages in PLAN:
        col = RED if sym in "♥♦" else "black"
        for _ in range(pages):
            fig = plt.figure(figsize=(PW * MM, PH * MM))
            ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, PW); ax.set_ylim(0, PH); ax.axis("off")
            for r in range(3):
                for k in range(3):
                    x, y = X0 + k * W, Y0 + r * H
                    ax.add_patch(FancyBboxPatch((x + 1.5, y + 1.5), W - 3, H - 3, boxstyle="round,pad=0,rounding_size=3",
                                                fc="white", ec="#bbbbbb", lw=0.4))
                    ax.text(x + W / 2, y + H / 2, sym, ha="center", va="center", fontsize=90, color=col, family="DejaVu Sans")
                    for (dx, dy, rot) in ((7, H - 9, 0), (W - 7, 9, 180)):
                        ax.text(x + dx, y + dy, sym, ha="center", va="center", fontsize=16, color=col, rotation=rot, family="DejaVu Sans")
            # Schnittmarken außerhalb der Kartenfläche
            for xx in [X0 + k * W for k in range(4)]:
                ax.plot([xx, xx], [Y0 - 8, Y0 - 2], color="black", lw=0.4); ax.plot([xx, xx], [Y0 + 3 * H + 2, Y0 + 3 * H + 8], color="black", lw=0.4)
            for yy in [Y0 + r * H for r in range(4)]:
                ax.plot([X0 - 8, X0 - 2], [yy, yy], color="black", lw=0.4); ax.plot([X0 + 3 * W + 2, X0 + 3 * W + 8], [yy, yy], color="black", lw=0.4)
            ax.text(PW / 2, 8, f"Kart ön yüzü {sym} · 63 × 88 mm · %100 ölçekte (gerçek boyut) yazdırın", ha="center", fontsize=8, color="#555555")
            pdf.savefig(fig); plt.close(fig)
    # Zarf şablonu: 2 zarf / sayfa, iç ölçü 72 x 98 mm (kılıflı kart 66 x 91 mm sığar), opak renkli kâğıda basılır
    for _ in range(1):
        fig = plt.figure(figsize=(PW * MM, PH * MM))
        ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, PW); ax.set_ylim(0, PH); ax.axis("off")
        w, h, f = 72, 98, 12
        for k in range(2):
            x0, y0 = 16 + k * 106, 60
            # Vorderseite und Rückseite nebeneinander? -> übereinander: Rückseite (unten), Vorderseite (oben) über Falz
            L = lambda xs, ys, ls="-": ax.plot(xs, ys, color="black", lw=0.6, ls=ls)
            L([x0, x0 + w], [y0, y0])                                  # unten (Schnitt)
            L([x0, x0], [y0 + h, y0 + 2 * h]); L([x0 + w, x0 + w], [y0 + h, y0 + 2 * h])  # Seiten der Rückseite (Schnitt)
            L([x0, x0 + w], [y0 + h, y0 + h], "--")                    # Falz Boden
            L([x0, x0 + w], [y0 + 2 * h, y0 + 2 * h], "--")            # Falz Verschlusslasche
            for side in (-1, 1):
                xs = x0 if side < 0 else x0 + w
                L([xs, xs], [y0, y0 + h], "--")                         # Falz Seitenlaschen
            ax.add_patch(plt.Polygon([(x0, y0 + 2 * h), (x0 + w, y0 + 2 * h), (x0 + w - 8, y0 + 2 * h + 18), (x0 + 8, y0 + 2 * h + 18)], fill=False, lw=0.6))
            for side in (-1, 1):
                xs = x0 if side < 0 else x0 + w
                ax.add_patch(plt.Polygon([(xs, y0), (xs + side * f, y0 + 6), (xs + side * f, y0 + h - 6), (xs, y0 + h)], fill=False, lw=0.6))
            ax.text(x0 + w / 2, y0 + h / 2, "ön", ha="center", va="center", fontsize=9, color="#777777")
            ax.text(x0 + w / 2, y0 + 1.5 * h, "arka", ha="center", va="center", fontsize=9, color="#777777")
        ax.text(PW / 2, 30, "Zarf şablonu: düz çizgilerden kesin, kesikli çizgiden katlayın, yan kanatları yapıştırın.\n"
                "Opak, koyu renkli kâğıda %100 ölçekte basın; bütün zarflar aynı kâğıttan olmalı (12 zarf için 6 sayfa).",
                ha="center", fontsize=8, color="#333333")
        pdf.savefig(fig); plt.close(fig)
print("ok")
