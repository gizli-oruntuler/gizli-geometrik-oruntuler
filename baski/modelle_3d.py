"""3D-Druckmodelle für das Verifikationsset (STL). Alle Maße in mm; Parameter oben anpassen.

Teile:
  1. tahta_modulu.stl   Spielbrett-Modul: Fächer für ein Kartenpaar (zwei Karten in Hüllen nebeneinander),
                       Griffmulden, vertiefte Leiste für die Bahnnummer, Steckverbindung zu Nachbarmodulen.
  2. doner_tabla.stl    Drehteller für das stapelverschiebende Mischen: SCHLITZE radiale Schlitze, in denen die
                       Stapel in gleichen Umschlägen aufrecht stehen.
  3. taban.stl         Sockel mit Achse, auf dem sich der Drehteller dreht.
  4. kapak.stl         Haube, die über den Drehteller gestülpt wird, solange gedreht wird.
Benötigt: pip install trimesh manifold3d
"""
import math
import trimesh
from trimesh.creation import box, cylinder

# ---------------- Parameter ----------------
KARTE_B, KARTE_H = 66.0, 91.0      # Karte in Hülle (63 x 88 mm + Hülle)
RAND, STEG, LEISTE = 5.0, 6.0, 12.0
BODEN, TIEFE = 2.0, 2.0            # Bodendicke, Tiefe der Kartenfächer
SPIEL = 0.3                        # Spiel der Steckverbindung
SCHLITZE = 12                      # Plätze auf dem Drehteller (Stapel)
STAPEL_BREITE = 8.0                # lichte Schlitzbreite (Umschlag mit Stapel)
UMSCHLAG_B, UMSCHLAG_H = 75.0, 100.0  # Umschlag mit Stapel; steht auf der kurzen Seite, Breite radial


def union(*m):
    out = m[0]
    for x in m[1:]:
        out = out.union(x)
    return out


def boxat(sx, sy, sz, x, y, z):
    b = box(extents=[sx, sy, sz]); b.apply_translation([x + sx / 2, y + sy / 2, z + sz / 2]); return b


def brett_modul():
    W = 2 * RAND + 2 * KARTE_B + STEG
    D = 2 * RAND + KARTE_H + LEISTE
    Hh = BODEN + TIEFE
    m = boxat(W, D, Hh, 0, 0, 0)
    cuts = []
    for k in range(2):
        x = RAND + k * (KARTE_B + STEG)
        cuts.append(boxat(KARTE_B, KARTE_H, TIEFE + 1, x, RAND, BODEN))
        g = cylinder(radius=11, height=TIEFE + 1, sections=48); g.apply_translation([x + KARTE_B / 2, RAND, BODEN + (TIEFE + 1) / 2])
        cuts.append(g)  # Griffmulde an der Unterkante
    cuts.append(boxat(60, 8, 1.0, (W - 60) / 2, D - RAND - 8 - 1, Hh - 1.0))  # Beschriftungsleiste (Aufkleber)
    # Steckverbindung: Zapfen rechts, Aussparung links (Schwalbenschwanz vereinfacht als T)
    tz = 3.0
    zapfen = union(boxat(6, 8, Hh, W, D / 2 - 4, 0), boxat(4, 16, Hh, W + 6, D / 2 - 8, 0))
    loch = union(boxat(6 + SPIEL, 8 + 2 * SPIEL, Hh + 1, -0.01, D / 2 - 4 - SPIEL, -0.5),
                 boxat(4 + 2 * SPIEL, 16 + 2 * SPIEL, Hh + 1, 6, D / 2 - 8 - SPIEL, -0.5))
    m = union(m, zapfen)
    for c in cuts + [loch]:
        m = m.difference(c)
    return m


R_INNEN, R_AUSSEN = 22.0, 22.0 + UMSCHLAG_B + 4.0
H_TELLER, H_RIPPE = 3.0, 40.0


def drehteller():
    m = cylinder(radius=R_AUSSEN, height=H_TELLER, sections=180); m.apply_translation([0, 0, H_TELLER / 2])
    nabe = cylinder(radius=R_INNEN, height=H_RIPPE, sections=96); nabe.apply_translation([0, 0, H_RIPPE / 2])
    rand = cylinder(radius=R_AUSSEN, height=8, sections=180).difference(cylinder(radius=R_AUSSEN - 2.5, height=20, sections=180))
    rand.apply_translation([0, 0, 4])
    m = union(m, nabe, rand)
    # Rippen zwischen den Schlitzen
    for k in range(SCHLITZE):
        a = 2 * math.pi * (k + 0.5) / SCHLITZE
        rip = box(extents=[R_AUSSEN - R_INNEN - 1, 2.0, H_RIPPE])
        rip.apply_translation([(R_INNEN + R_AUSSEN) / 2 - 0.5, 0, H_RIPPE / 2])
        rip.apply_transform(trimesh.transformations.rotation_matrix(a, [0, 0, 1]))
        m = m.union(rip)
    # Platznummern als Kerben am Rand (k Kerben am Platz k wäre zu klein; eine Kerbe markiert Platz 1)
    kerbe = box(extents=[4, 3, 10]); kerbe.apply_translation([R_AUSSEN - 1, 0, 4])
    m = m.difference(kerbe)
    achse = cylinder(radius=6.4, height=200, sections=64)
    return m.difference(achse)


def sockel():
    m = cylinder(radius=45, height=4, sections=120); m.apply_translation([0, 0, 2])
    pin = cylinder(radius=6.0, height=10, sections=64); pin.apply_translation([0, 0, 4 + 5])
    marke = box(extents=[8, 3, 2]); marke.apply_translation([45 - 4, 0, 4 + 1])  # Bezugsmarke
    return union(m, pin, marke)


def haube():
    ri, ro, h = R_AUSSEN + 1.5, R_AUSSEN + 3.5, UMSCHLAG_H + 12
    m = cylinder(radius=ro, height=h, sections=180).difference(cylinder(radius=ri, height=h, sections=180).apply_translation([0, 0, -2]))
    m.apply_translation([0, 0, h / 2])
    return m  # mit der geschlossenen Seite nach unten drucken (keine Stützen nötig)


if __name__ == "__main__":
    for name, f in (("tahta_modulu", brett_modul), ("doner_tabla", drehteller), ("taban", sockel), ("kapak", haube)):
        mesh = f()
        mesh.export(f"{name}.stl")
        ext = mesh.bounding_box.extents
        print(f"{name}.stl  {ext[0]:.0f} x {ext[1]:.0f} x {ext[2]:.0f} mm  wasserdicht={mesh.is_watertight}  Volumen={mesh.volume / 1000:.0f} cm3")
