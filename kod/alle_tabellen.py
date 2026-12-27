"""Berechnet alle Ergebnistabellen des Berichts (Tabellen 2, 5-14) und schreibt sie als CSV nach tabellen/.

Aufruf:  python alle_tabellen.py      (Laufzeit wenige Minuten; nur Standardbibliothek)
Alle Zufallsstichproben verwenden feste Startwerte (siehe SEED_*), sodass jeder Lauf dieselben Zahlen liefert.
"""
import csv
import math
import os
import random
import statistics
import time
from itertools import permutations

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zkp.core import (GROUPS, K0, K_A, K_B, U_of, cards_by_type, cell_orbits, clues, count_solutions,
                      is_invariant, line_orbits, pareto_class, pattern_from_mask, random_pattern,
                      rep_balanced, rep_rows_first, S_values, transforms)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tabellen")
os.makedirs(OUT, exist_ok=True)
SEED_A3 = 20261215      # Startwert für Datensatz A3 (Eindeutigkeit)
SEED_S = 777000         # Startwert für die Stichproben zum Mischungsbedarf
N_SAMPLE = 2000
A2_LIMIT = 16           # Datensatz A2: alle invarianten Muster, wenn |Z/G| <= 16


def write(name, header, rows):
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"  {name}: {len(rows)} Zeilen")


def eps(n):
    return n % 2


def burnside_formula(n, G):
    e = eps(n)
    return {"C1": n * n, "C2": (n * n + e) // 2, "D1": n * math.ceil(n / 2), "D1'": (n * n + n) // 2,
            "D2": (n * n + e + 2 * n * e) // 4, "D2'": (n * n + e + 2 * n) // 4, "C4": (n * n + 3 * e) // 4,
            "D4": (n * n + 3 * e + 2 * n * e + 2 * n) // 8}[G]


def line_formula(n, G):
    h = math.ceil(n / 2)
    return {"C1": 2 * n, "C2": 2 * h, "D1": n + h, "D1'": n, "D2": 2 * h, "D2'": h, "C4": h, "D4": h}[G]


t0 = time.time()
print("Tabelle 2 (Bahnenzahlen, Formel gegen Abzählung, n = 2..15)")
rows = []
for n in range(2, 16):
    for G in GROUPS:
        b, l = len(cell_orbits(n, G)), len(line_orbits(n, G))
        assert b == burnside_formula(n, G) and l == line_formula(n, G), (n, G)
        rows.append([n, G, b, l])
write("tabelle02_bahnenzahlen.csv", ["n", "Gruppe", "Zellbahnen", "Linienbahnen"], rows)

print("Tabellen 5 und 6 (Kartenbedarf)")
rows, rows6 = [], []
for n in (8, 10, 15):
    for G in GROUPS:
        ka, kb, kbb = K_A(n, G), K_B(n, G), K_B(n, G, rep_balanced(n, G))
        rows.append([n, G, K0(n), ka, round(ka / K0(n), 3), kb, round(kb / K0(n), 3), kbb])
write("tabelle05_kartenbedarf.csv", ["n", "Gruppe", "K0", "K_A", "K_A/K0", "K_B_zeilen_zuerst", "K_B/K0", "K_B_ausgewogen"], rows)
for G in GROUPS:
    A, B = cards_by_type(8, G)
    _, Bb = cards_by_type(8, G, rep_balanced(8, G))
    for s in "♣♥♠♦":
        rows6.append([8, G, s, A[s], B[s], Bb[s]])
write("tabelle06_kartentypen_n8.csv", ["n", "Gruppe", "Kartentyp", "Variante_A", "Variante_B_zeilen_zuerst", "Variante_B_ausgewogen"], rows6)

print("Tabelle 7 (Mischungsbedarf, je 2000 Zufallsmuster)")
rows = []
for n in (8, 10, 15):
    for G in GROUPS:
        rng = random.Random(SEED_S + 100 * n + GROUPS.index(G))
        ra, rb = [], []
        for _ in range(N_SAMPLE):
            s0, sa, sb = S_values(random_pattern(n, G, rng), G)
            ra.append(sa / s0); rb.append(sb / s0)
        rows.append([n, G, round(statistics.mean(ra), 3), round(statistics.mean(rb), 3)])
write("tabelle07_mischungsbedarf.csv", ["n", "Gruppe", "S_A/S0_Mittel", "S_B/S0_Mittel"], rows)

print("Tabellen 8 und 9 (Pareto-Einordnung, n = 2..15)")
for name, rep in (("tabelle08_pareto_zeilen_zuerst.csv", rep_rows_first), ("tabelle09_pareto_ausgewogen.csv", rep_balanced)):
    rows = []
    for G in GROUPS:
        rows.append([G] + [pareto_class(n, G, rep(n, G)) for n in range(2, 16)])
    write(name, ["Gruppe"] + [f"n={n}" for n in range(2, 16)], rows)

print("Tabelle 10 (alle 4x4-Muster)")
from math import log2
n = 4
allsol, uniq_all = {}, 0
for mask in range(1 << 16):
    M = [[(mask >> (4 * i + j)) & 1 for j in range(4)] for i in range(4)]
    rl, cl = clues(M)
    s = count_solutions(rl, cl, 4)
    uniq_all += s == 1
rows = []
for G in GROUPS[1:]:
    inv = 0; u0 = uG = 0; IGs = []
    for mask in range(1 << len(cell_orbits(4, G))):
        M = pattern_from_mask(4, G, mask)
        rl, cl = clues(M)
        a, b = count_solutions(rl, cl, 4), count_solutions(rl, cl, 4, G)
        inv += 1; u0 += a == 1; uG += b == 1; IGs.append(log2(a / b))
    rows.append([G, inv, round(100 * u0 / inv, 1), round(100 * uG / inv, 1), round(statistics.mean(IGs), 3), round(max(IGs), 3)])
write("tabelle10_4x4_eindeutigkeit.csv", ["Gruppe", "invariante_Muster", "eindeutig_ohne_G_%", "eindeutig_mit_G_%", "mittleres_I_G_bit", "groesstes_I_G_bit"], rows)
print(f"  Anteil eindeutiger 4x4-Muster insgesamt: {100 * uniq_all / 65536:.1f} %")

print("Tabelle 11 (Datensätze A2 und A3, n = 5..8)")
rows = []
for n in (5, 6, 7, 8):
    for G in GROUPS:
        b = len(cell_orbits(n, G))
        if b <= A2_LIMIT:
            ds, pats = "A2", (pattern_from_mask(n, G, m) for m in range(1 << b)); N = 1 << b
        else:
            rng = random.Random(SEED_A3 + 100 * n + GROUPS.index(G))
            ds, pats, N = "A3", [random_pattern(n, G, rng) for _ in range(N_SAMPLE)], N_SAMPLE
        u0 = uG = made = 0
        for M in pats:
            rl, cl = clues(M)
            a = count_solutions(rl, cl, n, cap=2)
            g = a if G == "C1" else count_solutions(rl, cl, n, G, cap=2)
            u0 += a == 1; uG += g == 1; made += (a > 1 and g == 1)
        rows.append([n, G, ds, N, u0, uG, made, round(100 * u0 / N, 2), round(100 * uG / N, 2), round(100 * made / N, 2)])
write("tabelle11_A2_A3_eindeutigkeit.csv", ["n", "Gruppe", "Datensatz", "Muster", "eindeutig_ohne_G", "eindeutig_mit_G", "erst_durch_G_eindeutig",
                                            "eindeutig_ohne_G_%", "eindeutig_mit_G_%", "erst_durch_G_%"], rows)

print("Tabelle 12 (Beispiel A)")
MA = [[0, 0, 1, 0, 0], [0, 0, 0, 0, 0], [1, 0, 0, 0, 1], [0, 0, 0, 0, 0], [0, 0, 1, 0, 0]]
rl, cl = clues(MA)
s_all = count_solutions(rl, cl, 5)
rows = []
for G in GROUPS:
    if not is_invariant(MA, G):
        continue
    s0, sa, sb = S_values(MA, G)
    sg = count_solutions(rl, cl, 5, G)
    rows.append([G, len(transforms(5, G)), len(cell_orbits(5, G)), K_A(5, G), K_B(5, G), sa, sb, sg, round(log2(s_all / sg), 3)])
write("tabelle12_beispiel_A.csv", ["Gruppe", "|G|", "|Z/G|", "K_A", "K_B", "S_A", "S_B", "|S(lambda,G)|", "I_G_bit"], rows)
print(f"  Vergleich Pi0: K0 = {K0(5)}, S0 = {S_values(MA, 'C1')[0]}")

print("Tabelle 13 (Permutationsmuster, n = 2..8)")
rows = []
for n in range(2, 9):
    row = [n]
    for G in GROUPS:
        gs = transforms(n, G)
        c = 0
        for p in permutations(range(n)):
            cells = {(i, p[i]) for i in range(n)}
            if all(g(i, j) in cells for (i, j) in cells for g in gs):
                c += 1
        row.append(c)
    rows.append(row)
write("tabelle13_permutationsmuster.csv", ["n"] + GROUPS, rows)

print("Tabelle 14 (Kette C1 <= D1 <= D2 <= D4)")
chain = ["C1", "D1", "D2", "D4"]
# 7x7-Muster: erstes D4-invariantes Muster (Maske aufsteigend) mit 44 Lösungen und 4 / 2 / 2 Lösungen entlang der Kette
M7 = None
for m in range(1 << len(cell_orbits(7, "D4"))):
    M = pattern_from_mask(7, "D4", m)
    rl, cl = clues(M)
    if count_solutions(rl, cl, 7) == 44 and [count_solutions(rl, cl, 7, G) for G in chain[1:]] == [4, 2, 2]:
        M7 = M; mask7 = m; break
rows = []
for label, M in (("Beispiel A (5x5)", MA), (f"7x7-Muster (D4-Maske {mask7})", M7)):
    n = len(M); rl, cl = clues(M)
    cnt = [count_solutions(rl, cl, n, None if G == "C1" else G) for G in chain]
    for k in range(3):
        rows.append([label, f"{chain[k]}->{chain[k + 1]}", cnt[k], cnt[k + 1], round(log2(cnt[k] / cnt[k + 1]), 3),
                     K_A(n, chain[k]), K_A(n, chain[k + 1]), K_A(n, chain[k]) - K_A(n, chain[k + 1])])
write("tabelle14_kette.csv", ["Muster", "Schritt", "S_vorher", "S_nachher", "Delta_I_bit", "K_A_vorher", "K_A_nachher", "Delta_K_A"], rows)
rl, cl = clues(M7)
print("  7x7-Muster:", ["".join(map(str, r)) for r in M7])
print("  I_G des 7x7-Musters:", {G: round(log2(44 / count_solutions(rl, cl, 7, G)), 3) for G in GROUPS[1:] if is_invariant(M7, G)})
print(f"Fertig in {time.time() - t0:.0f} s")
