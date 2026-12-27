"""Kernfunktionen: Gruppen, Bahnen, Kostenformeln, Lösungszähler.

Konventionen (wie im Bericht):
  Zelle (i, j): Zeile i, Spalte j, 0-basiert, n x n-Gitter.
  D1  = Spiegelung an der senkrechten Mittelachse (j -> n-1-j); bildet jede Zeile auf sich ab.
  D1' = Spiegelung an der Hauptdiagonale (i, j) -> (j, i).
  D2  = D1 + waagrechte Spiegelung + Drehung 180 Grad;  D2' = beide Diagonalen + Drehung 180 Grad.
"""
from functools import lru_cache
from math import log2

GROUPS = ["C1", "C2", "D1", "D1'", "D2", "D2'", "C4", "D4"]


def transforms(n, G):
    I = lambda i, j: (i, j)
    R90 = lambda i, j: (j, n - 1 - i)
    R180 = lambda i, j: (n - 1 - i, n - 1 - j)
    R270 = lambda i, j: (n - 1 - j, i)
    V = lambda i, j: (i, n - 1 - j)
    H = lambda i, j: (n - 1 - i, j)
    T = lambda i, j: (j, i)
    A = lambda i, j: (n - 1 - j, n - 1 - i)
    return {"C1": [I], "C2": [I, R180], "D1": [I, V], "D1'": [I, T],
            "D2": [I, R180, V, H], "D2'": [I, R180, T, A],
            "C4": [I, R90, R180, R270], "D4": [I, R90, R180, R270, V, H, T, A]}[G]


def cell_orbits(n, G):
    gs = transforms(n, G)
    seen, orbs = set(), []
    for i in range(n):
        for j in range(n):
            if (i, j) in seen:
                continue
            o = sorted({g(i, j) for g in gs})
            orbs.append(o)
            seen.update(o)
    return orbs


def line_orbits(n, G):
    """Bahnen der 2n Linien; Linie = ('r', i) oder ('c', j)."""
    gs = transforms(n, G)
    lines = [("r", i) for i in range(n)] + [("c", j) for j in range(n)]
    cells = lambda l: frozenset(((l[1], k) if l[0] == "r" else (k, l[1])) for k in range(n))
    idx = {cells(l): l for l in lines}
    seen, orbs = set(), []
    for l in lines:
        if l in seen:
            continue
        o = sorted({idx[frozenset(g(*c) for c in cells(l))] for g in gs})
        orbs.append(o)
        seen.update(o)
    return orbs


def rep_rows_first(n, G):
    """Vertretersystem R nach der Regel 'Zeilen zuerst' (kleinste Zeile, sonst kleinste Spalte)."""
    return [sorted(o, key=lambda l: (l[0] != "r", l[1]))[0] for o in line_orbits(n, G)]


def rep_balanced(n, G):
    """Vertretersystem mit möglichst ausgewogener Zahl von Zeilen und Spalten (minimiert U)."""
    orbs = line_orbits(n, G)
    rows_only = [o for o in orbs if all(l[0] == "r" for l in o)]
    cols_only = [o for o in orbs if all(l[0] == "c" for l in o)]
    mixed = [o for o in orbs if o not in rows_only and o not in cols_only]
    r = len(orbs)
    best = None
    for x in range(len(mixed) + 1):  # x gemischte Bahnen durch eine Zeile vertreten
        rz, rs = len(rows_only) + x, len(cols_only) + len(mixed) - x
        if best is None or rz * rs > best[0]:
            best = (rz * rs, x)
    x = best[1]
    R = [sorted(o, key=lambda l: (l[0] != "r", l[1]))[0] for o in rows_only + cols_only]
    for k, o in enumerate(mixed):
        want = "r" if k < x else "c"
        R.append(sorted([l for l in o if l[0] == want], key=lambda l: l[1])[0])
    return R


def U_of(n, R):
    rz = sum(1 for l in R if l[0] == "r")
    rs = len(R) - rz
    return n * len(R) - rz * rs


def K0(n):
    return 2 * n * n + 2 * n + 6


def S0(n, w):
    return n * n + 4 * n + 2 * w


def K_A(n, G):
    return 2 * len(cell_orbits(n, G)) + 4 * n + 8


def K_B(n, G, R=None):
    R = R if R is not None else rep_rows_first(n, G)
    return 2 * U_of(n, R) + 2 * n + 8


def cards_by_type(n, G, R=None):
    b = len(cell_orbits(n, G))
    U = U_of(n, R if R is not None else rep_rows_first(n, G))
    A = {"♣": b + n + 2, "♥": b + 2 * n + 5, "♠": n, "♦": 1}
    B = {"♣": U + 3, "♥": U + n + 4, "♠": n, "♦": 1}
    return A, B


def white_on_line(M, l):
    n = len(M)
    return sum(1 - (M[l[1]][k] if l[0] == "r" else M[k][l[1]]) for k in range(n))


def S_values(M, G, R=None):
    """(S0, S_A, S_B) für ein Muster M (Liste von Listen, 1 = schwarz)."""
    n = len(M)
    R = R if R is not None else rep_rows_first(n, G)
    b = len(cell_orbits(n, G))
    w = sum(1 - M[i][j] for i in range(n) for j in range(n))
    wR = sum(white_on_line(M, l) for l in R)
    return S0(n, w), n * len(R) + 3 * len(R) + wR, b + 2 * len(R) + wR


def pareto_class(n, G, R):
    """'B' = Variante B dominiert, 'ZK' = Zielkonflikt, 'A' = A dominiert (tritt nicht auf)."""
    b = len(cell_orbits(n, G))
    dK = (2 * b + 4 * n + 8) - (2 * U_of(n, R) + 2 * n + 8)  # K_A - K_B
    dS = (n + 1) * len(R) - b                                 # S_A - S_B (musterunabhängig)
    if dK >= 0 and dS >= 0 and (dK > 0 or dS > 0):
        return "B"
    if dK <= 0 and dS <= 0 and (dK < 0 or dS < 0):
        return "A"
    return "ZK" if (dK, dS) != (0, 0) else "="


# ---------------- Beschreibungen und Lösungszähler ----------------
def clue_of(bits):
    out, run = [], 0
    for b in bits:
        if b:
            run += 1
        elif run:
            out.append(run); run = 0
    if run:
        out.append(run)
    return tuple(out)


def clues(M):
    n = len(M)
    return ([clue_of(M[i]) for i in range(n)],
            [clue_of([M[i][j] for i in range(n)]) for j in range(n)])


@lru_cache(None)
def _cands(n):
    d = {}
    for r in range(1 << n):
        d.setdefault(clue_of([(r >> (n - 1 - k)) & 1 for k in range(n)]), []).append(r)
    return d


@lru_cache(None)
def _prefsets(n):
    return {cl: [set(r >> (n - k) for r in rows) for k in range(n + 1)] for cl, rows in _cands(n).items()}


def count_solutions(rowcl, colcl, n, G=None, cap=None, seconds=None, info=None):
    """Zahl der Lösungen von (rowcl, colcl); mit G nur die G-invarianten.
    cap: Abbruch ab cap Lösungen; seconds: Zeitgrenze. info (dict) erhält 'complete' = True/False."""
    import time as _t
    t0 = _t.time(); nodes = [0]; stop = [False]
    C, PS = _cands(n), _prefsets(n)
    rc = [C.get(tuple(c), []) for c in rowcl]
    cps = [PS[tuple(c)] for c in colcl]
    cons = None
    if G and G != "C1":
        gs = transforms(n, G)
        cons = [[(j, a, b) for j in range(n) for g in gs for (a, b) in [g(i, j)]
                 if a <= i and (a, b) != (i, j)] for i in range(n)]
    rows, cnt = [], [0]
    bit = lambda r, j: (r >> (n - 1 - j)) & 1

    def rec(i, cols):
        if stop[0] or (cap is not None and cnt[0] >= cap):
            return
        nodes[0] += 1
        if seconds is not None and nodes[0] % 5000 == 0 and _t.time() - t0 > seconds:
            stop[0] = True
            return
        if i == n:
            cnt[0] += 1
            return
        for r in rc[i]:
            if any(((cols[j] << 1) | bit(r, j)) not in cps[j][i + 1] for j in range(n)):
                continue
            if cons and any(bit(r, j) != (bit(r, b) if a == i else bit(rows[a], b)) for (j, a, b) in cons[i]):
                continue
            rows.append(r)
            rec(i + 1, [(cols[j] << 1) | bit(r, j) for j in range(n)])
            rows.pop()

    rec(0, [0] * n)
    if info is not None:
        info["complete"] = not stop[0] and not (cap is not None and cnt[0] >= cap)
    return cnt[0]


def is_invariant(M, G):
    n = len(M)
    return all(M[a][b] == M[i][j] for g in transforms(n, G) for i in range(n) for j in range(n) for (a, b) in [g(i, j)])


def stabilizer_classes(M):
    """Alle Gruppen aus GROUPS, unter denen M invariant ist."""
    return [G for G in GROUPS if is_invariant(M, G)]


def I_G(M, G):
    rl, cl = clues(M)
    n = len(M)
    return log2(count_solutions(rl, cl, n) / count_solutions(rl, cl, n, G))


def pattern_from_mask(n, G, mask):
    M = [[0] * n for _ in range(n)]
    for k, o in enumerate(cell_orbits(n, G)):
        if (mask >> k) & 1:
            for (i, j) in o:
                M[i][j] = 1
    return M


def random_pattern(n, G, rng):
    return pattern_from_mask(n, G, rng.getrandbits(len(cell_orbits(n, G))))
