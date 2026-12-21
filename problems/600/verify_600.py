"""Comprobaciones finitas para problems/600/PROOF.md (Erdos #600).

(i)   Lema 1 (gemelo) por fuerza bruta: todo grafo etiquetado con <= NMAX vertices.
(ii)  F_r(n) exacto para n <= NMAX y comparacion con la tabla publicada (e = F + 1).
(iii) Corolario 2 contra la tabla publicada, n <= 10.
(iv)  Construccion elemental del apartado 4.
Uso: python verify_600.py
"""
from itertools import combinations
from math import ceil

NMAX = 6

# Tabla e(n, r) de erdosproblemaday.com/report/600 (exhaustiva hasta n = 10), r = 2..9.
TABLE = {
    3: [4, 4, 4, 4, 4, 4, 4, 4],
    4: [4, 7, 7, 7, 7, 7, 7, 7],
    5: [7, 9, 11, 11, 11, 11, 11, 11],
    6: [7, 13, 13, 16, 16, 16, 16, 16],
    7: [10, 16, 17, 19, 22, 22, 22, 22],
    8: [13, 19, 22, 25, 25, 29, 29, 29],
    9: [19, 22, 28, 29, 31, 33, 37, 37],
    10: [19, 27, 32, 34, 37, 41, 41, 46],
}


def e_tab(n, r):
    return TABLE[n][r - 2]


def book_range(adj, n):
    """(min, max) de |N(u) & N(v)| sobre las aristas; None si no hay aristas."""
    lo, hi = None, None
    for u in range(n):
        au = adj[u]
        for v in range(u + 1, n):
            if au >> v & 1:
                b = bin(au & adj[v]).count("1")
                lo = b if lo is None else min(lo, b)
                hi = b if hi is None else max(hi, b)
    return lo, hi


def all_graphs(n):
    pairs = list(combinations(range(n), 2))
    for mask in range(1 << len(pairs)):
        adj = [0] * n
        m = 0
        for i, (u, v) in enumerate(pairs):
            if mask >> i & 1:
                adj[u] |= 1 << v
                adj[v] |= 1 << u
                m += 1
        yield adj, m


def main():
    F = {}  # F[(r, n)]
    twin_checks = 0
    for n in range(1, NMAX + 1):
        best = {r: 0 for r in range(2, 10)}
        for adj, m in all_graphs(n):
            lo, hi = book_range(adj, n)
            if m == 0:
                continue
            if lo < 1:
                continue
            for r in range(2, 10):
                if hi <= r - 1:
                    best[r] = max(best[r], m)
            # Lema 1: para cada r con G en G_r, y cada vertice v, el gemelo esta en G_{r+1}.
            for v in range(n):
                adj2 = [a | ((1 << n) if (adj[v] >> w & 1) else 0) for w, a in enumerate(adj)]
                adj2.append(adj[v])
                lo2, hi2 = book_range(adj2, n + 1)
                m2 = sum(bin(a).count("1") for a in adj2) // 2
                deg = bin(adj[v]).count("1")
                assert m2 == m + deg
                if deg == 0:
                    assert (lo2, hi2) == (lo, hi)
                else:
                    assert lo2 >= 1, (n, adj, v)
                    assert hi2 <= hi + 1, (n, adj, v)
                twin_checks += 1
        for r in range(2, 10):
            F[(r, n)] = best[r]
    print(f"(i) Lema 1: {twin_checks} pares (grafo, vertice) comprobados, n <= {NMAX}: OK")

    for n in range(3, NMAX + 1):
        for r in range(2, 10):
            assert F[(r, n)] + 1 == e_tab(n, r), (n, r, F[(r, n)], e_tab(n, r))
    print(f"(ii) F_r(n) + 1 coincide con la tabla publicada para 3 <= n <= {NMAX}, r = 2..9: OK")

    slack_min = None
    for n in range(4, 11):
        for r in range(2, 9):
            f_prev = e_tab(n - 1, r) - 1
            lhs = e_tab(n, r + 1) - 1
            rhs = f_prev + ceil(2 * f_prev / (n - 1))
            assert lhs >= rhs, (n, r, lhs, rhs)
            slack_min = lhs - rhs if slack_min is None else min(slack_min, lhs - rhs)
    print(f"(iii) Corolario 2 frente a la tabla, 4 <= n <= 10, r = 2..8: OK (holgura minima {slack_min})")

    for m in (8, 16, 33, 64, 100, 257):
        A = []
        p = 1
        while p < m / 4:
            A.append(p)
            p *= 2
        N = 3 * m
        adj = [0] * N

        def add(u, v):
            adj[u] |= 1 << v
            adj[v] |= 1 << u

        for x in range(m):
            for a in A:
                add(x, m + (x + a) % m)                 # X - Y
                add(m + x, 2 * m + (x + a) % m)         # Y - Z
                add(x, 2 * m + (x + 2 * a) % m)         # X - Z
        edges = sum(bin(a).count("1") for a in adj) // 2
        lo, hi = book_range(adj, N)
        assert edges == 3 * m * len(A), (m, edges)
        assert (lo, hi) == (1, 1), (m, lo, hi)
    print("(iv) construccion del apartado 4: cada arista en exactamente un triangulo: OK")
    print("TODO CORRECTO")


if __name__ == "__main__":
    main()
