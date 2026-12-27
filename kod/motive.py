"""Datensatz B: 40 Anwendungsmuster (5 Klassen x 8) als 0/1-Raster, 7 x 7 bis 15 x 15.

Die Muster sind eigene Rasterentwürfe nach typischen Grundformen:
  S  seldschukische Sterne (Sternpolygone; vgl. Bonner, 2017)
  K  Kelimmotive der Region Erzurum, Şenkaya (Motivnamen nach Ergüder, 2011)
  M  periodische Mosaike (Flächenmuster; vgl. Grünbaum & Shephard, 1987)
  Y  sechsstrahlige Schneeflocken, auf das quadratische Gitter gerastert
  P  mathematisch definierte Pixelbilder
Aufruf: python motive.py  -> tabellen/datensatz_B.csv
"""
import csv
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zkp.core import (GROUPS, K0, K_A, K_B, S_values, clues, count_solutions, is_invariant, rep_balanced,
                      transforms, cell_orbits)

ORD = {"C1": 1, "C2": 2, "D1": 2, "D1'": 2, "D2": 4, "D2'": 4, "C4": 4, "D4": 8}


def grid(n, f):
    c = (n - 1) / 2
    return [[1 if f(i - c, j - c) else 0 for j in range(n)] for i in range(n)]


def polygon_star(n, p, q, rot=0.0, scale=0.97, filled=True, width=0.6):
    """Sternpolygon {p/q}, gerastert (Mittelpunkt der Zelle im Stern)."""
    R = (n - 1) / 2 * scale
    pts = [(R * math.cos(rot + 2 * math.pi * k * q / p), R * math.sin(rot + 2 * math.pi * k * q / p)) for k in range(p)]
    edges = [(pts[k], pts[(k + 1) % p]) for k in range(p)]

    def inside(y, x):  # Gerade-Ungerade-Regel über die Kanten des Sternpolygons (Windungszahl != 0)
        wn = 0
        for (x1, y1), (x2, y2) in edges:
            if y1 <= y < y2 or y2 <= y < y1:
                xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
                if xi > x:
                    wn += 1 if y2 > y1 else -1
        return wn != 0

    def near(y, x):
        for (x1, y1), (x2, y2) in edges:
            dx, dy = x2 - x1, y2 - y1
            t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
            if math.hypot(x - x1 - t * dx, y - y1 - t * dy) < width:
                return True
        return False
    return grid(n, (lambda y, x: inside(y, x)) if filled else (lambda y, x: near(y, x)))


def sym8(base):
    """Ergänzt ein Muster D4-symmetrisch (Vereinigung aller Bilder)."""
    n = len(base)
    out = [[0] * n for _ in range(n)]
    for g in transforms(n, "D4"):
        for i in range(n):
            for j in range(n):
                if base[i][j]:
                    a, b = g(i, j); out[a][b] = 1
    return out


def from_rows(rows):
    return [[1 if ch in "#1" else 0 for ch in r] for r in rows]


def motifs():
    M = {}
    # ---- S: seldschukische Sterne ----
    M["S01"] = ("Achtstrahliger Stern {8/3}", polygon_star(9, 8, 3, rot=math.pi / 8))
    M["S02"] = ("Achtstrahliger Stern {8/3}", polygon_star(13, 8, 3, rot=math.pi / 8))
    M["S03"] = ("Achtstrahliger Stern, Umriss", polygon_star(15, 8, 3, rot=math.pi / 8, filled=False, width=0.55))
    M["S04"] = ("Stern aus zwei Quadraten {8/2}", polygon_star(11, 8, 2, rot=math.pi / 8))
    M["S05"] = ("Zwölfstrahliger Stern {12/5}", polygon_star(15, 12, 5, rot=0))
    M["S06"] = ("Sechzehnstrahliger Stern {16/7}", polygon_star(15, 16, 7, rot=math.pi / 16))
    s7 = polygon_star(11, 8, 3, rot=math.pi / 8)
    M["S07"] = ("Stern mit Mittelachteck (ausgespart)", [[s7[i][j] if abs(i - 5) + abs(j - 5) > 2 else 0 for j in range(11)] for i in range(11)])
    M["S08"] = ("Stern-Kreuz-Ausschnitt", sym8(from_rows([
        "#....#....#", "##..###..##", ".#.##.##.#.", "..##...##..", ".##.....##.", "##.......##",
        ".##.....##.", "..##...##..", ".#.##.##.#.", "##..###..##", "#....#....#"])))
    # ---- K: Kelimmotive der Region Erzurum, Şenkaya (Motivnamen nach Ergüder, 2011) ----
    M["K01"] = ("Çengelli baklava (Raute mit Haken)", from_rows([
        "##.........", "#....#.....", "....#.#....", "...#...#...", "..#.....#..", ".#...#...#.", "..#.....#..", "...#...#...", "....#.#....", ".....#....#", ".........##"]))
    M["K02"] = ("Pıtrak (Klette)", sym8(from_rows([
        "...#.#...", "....#....", "#..###..#", ".#.#.#.#.", "..##.##..", ".#.#.#.#.", "#..###..#", "....#....", "...#.#..."])))
    M["K03"] = ("Göz (Auge)", grid(9, lambda y, x: abs(x) + abs(y) == 4 or abs(x) + abs(y) <= 1))
    M["K04"] = ("Çakmak (Feuerstahl)", from_rows([
        "#######..", "#.....#..", "#..#..#..", "...#.....", "...###...", ".....#...", "..#..#..#", "..#.....#", "..#######"]))
    M["K05"] = ("Bereket (Fruchtbarkeit)", sym8(from_rows([
        ".....#.....", "....###....", ".....#.....", ".....#.....", ".....#.....", "###.###.###", ".....#.....", ".....#.....", ".....#.....", "....###....", ".....#....."])))
    M["K06"] = ("Muska (Amulett)", from_rows([
        "#########", ".#.....#.", "..#...#..", "...#.#...", "....#....", "...###...", "..#.#.#..", "....#....", "....#...."]))
    M["K07"] = ("Çengel (Haken)", from_rows([
        "##.......", "#........", "#..###...", "#...#....", "##..#..##", "....#...#", "...###..#", "........#", ".......##"]))
    M["K08"] = ("Suyolu (Zickzack)", [[1 if (i % 4) == abs((j % 6) - 3) else 0 for j in range(12)] for i in range(12)])
    # ---- M: periodische Mosaike ----
    M["M01"] = ("Schachbrett", grid(8, lambda y, x: (int(y + 3.5) + int(x + 3.5)) % 2 == 0))
    M["M02"] = ("Quadrate im Quadrat", grid(11, lambda y, x: max(abs(y), abs(x)) % 2 == 0))
    M["M03"] = ("Ziegelverband", [[1 if (i % 3 == 2) or (j % 6 == (0 if (i // 3) % 2 == 0 else 3) and i % 3 != 2) else 0 for j in range(12)] for i in range(12)])
    M["M04"] = ("Fischgrät", [[1 if ((i + j) // 2) % 2 == (0 if j < 6 else 1) and False else (1 if (j - i) % 4 in (0, 1) and j < 6 or (i + j) % 4 in (0, 1) and j >= 6 else 0) for j in range(12)] for i in range(12)])
    M["M05"] = ("Windmühle (Pinwheel)", (lambda n: [[1 if ((i < n // 2 and j < n // 2 and j >= i) or (i < n // 2 and j > n // 2 and i + j <= n - 1 and False)) else 0 for j in range(n)] for i in range(n)])(10))
    M["M06"] = ("Kreuzfliese", grid(13, lambda y, x: (abs(y) % 6 <= 1 or abs(x) % 6 <= 1) and not (abs(y) % 6 <= 1 and abs(x) % 6 <= 1 and (abs(x) + abs(y)) % 6 == 0)))
    M["M07"] = ("Rautengitter", grid(13, lambda y, x: (abs(x) + abs(y)) % 4 == 0 or abs(abs(x) - abs(y)) % 4 == 0))
    M["M08"] = ("Achteck-Quadrat-Parkett", sym8(from_rows([
        "..####..####..", ".#....##....#.", "#......#.....#", "#.....#......#", "#............#", ".#..........#.", "..##......##..",
        "..##......##..", ".#..........#.", "#............#", "#......#.....#", "#.....#......#", ".#....##....#.", "..####..####.."])))
    # Windmühle mit echter C4-Symmetrie
    n = 10; P = [[0] * n for _ in range(n)]
    for i in range(n // 2):
        for j in range(i, n // 2):
            P[i][j] = 1
    W = [[0] * n for _ in range(n)]
    for g in transforms(n, "C4"):
        for i in range(n):
            for j in range(n):
                if P[i][j]:
                    a, b = g(i, j); W[a][b] = 1
    M["M05"] = ("Windmühle (Pinwheel)", W)
    # ---- Y: sechsstrahlige Schneeflocken, gerastert ----
    def flake(n, arms=6, branch=True, rot=0.0, w=0.55, plate=0):
        R = (n - 1) / 2
        segs = []
        for k in range(arms):
            a = rot + 2 * math.pi * k / arms
            segs.append(((0, 0), (R * math.cos(a), R * math.sin(a))))
            if branch:
                for t, L in ((0.45, 0.35), (0.72, 0.22)):
                    bx, by = t * R * math.cos(a), t * R * math.sin(a)
                    for s in (-1, 1):
                        b = a + s * math.pi / 3
                        segs.append(((bx, by), (bx + L * R * math.cos(b), by + L * R * math.sin(b))))

        def on(y, x):
            if plate and math.hypot(x, y) <= plate:
                return True
            for (x1, y1), (x2, y2) in segs:
                dx, dy = x2 - x1, y2 - y1
                t = max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy)))
                if math.hypot(x - x1 - t * dx, y - y1 - t * dy) < w:
                    return True
            return False
        return grid(n, on)
    M["Y01"] = ("Sternplättchen", flake(9, branch=False, w=0.6))
    M["Y02"] = ("Sternplättchen, gedreht", flake(9, branch=False, rot=math.pi / 2, w=0.6))
    M["Y03"] = ("Dendrit", flake(13))
    M["Y04"] = ("Dendrit, gedreht", flake(13, rot=math.pi / 2))
    M["Y05"] = ("Dendrit mit Platte", flake(15, plate=1.6))
    M["Y06"] = ("Sektorplatte", flake(11, branch=False, w=0.9, plate=2.2))
    M["Y07"] = ("Dendrit, schmal", flake(15, w=0.45))
    M["Y08"] = ("Nadelstern", flake(11, branch=False, w=0.5, rot=math.pi / 12))
    # ---- P: mathematisch definierte Pixelbilder ----
    def carpet(n):
        def f(i, j):
            while i or j:
                if i % 3 == 1 and j % 3 == 1:
                    return 0
                i //= 3; j //= 3
            return 1
        return [[f(i, j) for j in range(n)] for i in range(n)]
    M["P01"] = ("Sierpiński-Teppich", carpet(9))
    M["P02"] = ("Pascal-Dreieck modulo 2", [[math.comb(i + j, i) % 2 for j in range(8)] for i in range(8)])
    M["P03"] = ("Kreisscheibe", grid(11, lambda y, x: x * x + y * y <= 25))
    M["P04"] = ("Kreisring", grid(13, lambda y, x: 16 <= x * x + y * y <= 36))
    M["P05"] = ("Rautenring |x| + |y| = 4 oder 6", grid(13, lambda y, x: abs(x) + abs(y) in (4, 6)))
    M["P06"] = ("x² + y² ≡ 0 (mod 5)", grid(13, lambda y, x: (x * x + y * y) % 5 == 0))
    M["P07"] = ("i AND j = 0 (Sierpiński-Dreieck)", [[1 if (i & j) == 0 else 0 for j in range(8)] for i in range(8)])
    M["P08"] = ("Rechteckspirale", (lambda n: [[1 if ((min(i, j, n - 1 - i, n - 1 - j) % 2 == 0) ^ (i == j + 1 and j < n // 2 and j % 2 == 0)) else 0 for j in range(n)] for i in range(n)])(11))
    return M


def analyse(code, name, M, cap=100_000):
    n = len(M)
    inv = [G for G in GROUPS if is_invariant(M, G)]
    top = max(inv, key=lambda G: (ORD[G], len(transforms(n, G)), -len(cell_orbits(n, G))))
    rl, cl = clues(M)
    t = time.time()
    inf = {}
    s_all = count_solutions(rl, cl, n, cap=cap, seconds=20, info=inf)
    complete = inf["complete"]
    per, perc = {}, {}
    for G in inv:
        ig = {}
        sg = s_all if G == "C1" else count_solutions(rl, cl, n, G, cap=cap, seconds=20, info=ig)
        per[G] = sg; perc[G] = complete if G == "C1" else ig["complete"]
    s0, sa, sb = S_values(M, top)
    ig = math.log2(s_all / per[top]) if complete and perc[top] and per[top] > 0 else None
    return dict(code=code, name=name, n=n, black=sum(map(sum, M)), groups=" ".join(inv), G=top, b=len(cell_orbits(n, top)),
                K0=K0(n), KA=K_A(n, top), KB=K_B(n, top, rep_balanced(n, top)), S0=s0, SA=sa, SB=sb,
                S=s_all if complete else f">={s_all}", SG=per[top] if perc[top] else f">={per[top]}", IG=None if ig is None else round(ig, 3), complete=complete,
                chain=";".join(f"{G}:{K_A(n, G)}:{per[G] if perc[G] else chr(62) + str(per[G])}" for G in inv), secs=round(time.time() - t, 2),
                matrix="/".join("".join(map(str, r)) for r in M))


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tabellen", "datensatz_B.csv")
    rows = []
    for code, (name, M) in motifs().items():
        assert len(M) == len(M[0]) and 7 <= len(M) <= 15, (code, len(M))
        r = analyse(code, name, M)
        rows.append(r)
        print(code, r["n"], r["G"], r["groups"], "S=", r["S"], "SG=", r["SG"], "KA", r["KA"], "/", r["K0"], r["secs"], "s", flush=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
