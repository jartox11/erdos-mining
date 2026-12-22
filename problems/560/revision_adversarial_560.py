#!/usr/bin/env python3
"""Adversarial recomputation for Erdos #560 (independent of verify_560.py).

Standard library only. Graphs are handled through their matchings, not through
common neighbourhoods; thresholds are found by exact integer arithmetic, and
real closed forms are compared by rational bounds for e and pi.
"""
import random
from fractions import Fraction as Q
from itertools import combinations
from math import factorial, perm

# e from its series, with a rigorous tail bound; pi from published digits
_s = sum(Q(1, factorial(k)) for k in range(30))
E_LO, E_HI = _s, _s + Q(2, factorial(30))
PI_LO = Q(314159265358979323846, 10**20)
PI_HI = PI_LO + Q(1, 10**20)


def matchings(edges, n, start=0, used=frozenset()):
    if n == 0:
        yield ()
        return
    for i in range(start, len(edges)):
        u, v = edges[i]
        if u not in used and v not in used:
            for rest in matchings(edges, n - 1, i + 1, used | {u, v}):
                yield ((u, v),) + rest


def analyse(nv, edges, n):
    """Check Lemma 1 (a), (b), its two exact identities and the dependency degree."""
    E = set(edges) | {(v, u) for u, v in edges}
    m = len(edges)
    pairs, through, seen = 0, dict.fromkeys(edges, 0), {}
    for M in matchings(edges, n):
        for bits in range(1 << (n - 1)):
            A, B = [M[0][0]], [M[0][1]]
            for i in range(1, n):
                a, b = M[i] if bits >> (i - 1) & 1 else M[i][::-1]
                A.append(a)
                B.append(b)
            if all((a, b) in E for a in A for b in B):
                pairs += 1
                key = frozenset((frozenset(A), frozenset(B)))
                seen[key] = seen.get(key, 0) + 1
                for f in M:
                    through[f] += 1
    # brute-force count from the definition
    brute = 0
    for W in combinations(range(nv), 2 * n):
        for rest in combinations(W[1:], n - 1):
            A = (W[0],) + rest
            brute += all((a, b) in E for a in A for b in W if b not in A)
    assert brute == len(seen)
    assert all(c == factorial(n) for c in seen.values())
    # (a):  copies * n! <= C(m,n) 2^(n-1);  C(m,n) = perm(m,n)/n!
    assert brute * factorial(n) ** 2 <= perm(m, n) * 2 ** (n - 1)
    edge_sets = [frozenset(frozenset((a, b)) for a in A for b in B)
                 for A, B in map(tuple, seen)]
    D = 0
    for f in edges:
        c = sum(frozenset(f) in s for s in edge_sets)
        D = max(D, c)
        assert through[f] == c * factorial(n - 1)
        assert c * factorial(n - 1) ** 2 <= perm(m - 1, n - 1) * 2 ** (n - 1)
    for s in edge_sets[:40]:
        assert sum(1 for t in edge_sets if t is not s and s & t) <= n * n * (D - 1)
    return brute


def table(n):
    """Largest m with expected number of monochromatic copies < 1 (Lemma 1(a))."""
    limit = factorial(n) ** 2 * 2 ** (n * n - n)
    m = 1 << n                      # climb by decreasing powers of two
    while perm(m, n) < limit:
        m *= 2
    step, x = m, 0
    while step:
        if perm(x + step, n) < limit:
            x += step
        step //= 2
    assert perm(x, n) < limit <= perm(x + 1, n)
    return x


def closed_form_beats(n, c):
    """Decide (1/e^2)(2 pi/(e^3 n))^(1/(n-1)) > 1/c, i.e. 2 pi c^(n-1) > n e^(2n+1)."""
    if 2 * PI_LO * c ** (n - 1) > n * E_HI ** (2 * n + 1):
        return True
    assert 2 * PI_HI * c ** (n - 1) < n * E_LO ** (2 * n + 1), "undecided"
    return False


def local_real(n, q=2):
    """floor of (q^(n+1)/2) ((n-1)!^2/(e n^2))^(1/(n-1)) by exact comparison."""
    rhs = q ** (n * n - 1) * factorial(n - 1) ** 2 * E_HI.denominator

    def ok(m):
        return (2 * m) ** (n - 1) * E_HI.numerator * n * n <= rhs
    step = 1
    while ok(step):
        step *= 2
    x = 0
    while step:
        if ok(x + step):
            x += step
        step //= 2
    return x


def main():
    rng = random.Random(20261222)
    for n, sizes, reps in ((1, range(2, 7), 20), (2, range(4, 10), 60),
                           (3, range(6, 10), 12), (4, (8,), 3)):
        g = t = 0
        for nv in sizes:
            full = list(combinations(range(nv), 2))
            hosts = [full, [e for e in full if e[0] < nv // 2 <= e[1]]]
            if n < 4:
                hosts += [[e for e in full if rng.random() < rng.choice((.5, .7, .9))]
                          for _ in range(reps)]
            else:
                hosts += [rng.sample(full, 20) for _ in range(reps)]
            for h in hosts:
                h = [e if rng.random() < .5 else e[::-1] for e in h]
                t += analyse(nv, h, n)
                g += 1
        print(f"Lemma 1, n={n}: {g} graphs, {t} copies, (a), (b), identities, degree: OK", flush=True)

    T = {n: table(n) for n in range(2, 14)}
    print("m:", " ".join(f"{n}:{m}" for n, m in T.items()))
    assert list(T.values()) == [4, 14, 40, 110, 289, 734, 1817, 4406, 10505, 24684, 57292, 131580]
    assert all(11 * (m + 1) > n * n * 2 ** n for n, m in T.items())
    worst = min(T, key=lambda n: Q(T[n] + 1, n * n * 2 ** n))
    print(f"worst n<=13 with Theorem 1 alone: n={worst}, n^2 2^n/(m+1) = "
          f"{worst**2 * 2**worst / (T[worst] + 1):.4f}")

    for c in (10, 8):
        yes = [n for n in range(2, 400) if closed_form_beats(n, c)]
        assert yes == list(range(yes[0], 400))
        print(f"Theorem 2 closed form > n^2 2^n/{c} exactly from n = {yes[0]} (tested to 399)")

    for q in (2, 3, 5):
        for n in range(2, 80):
            m = local_real(n, q)
            # rebuild the local lemma condition step by step
            Dmax = Q(perm(max(m - 1, 0), n - 1) * 2 ** (n - 1), factorial(n - 1) ** 2)
            assert E_HI * Q(q, q ** (n * n)) * n * n * Dmax <= 1
            # closed form: m+1 > (q^n q n^2/(2 e^2)) (2 pi/(e^3 n))^(1/(n-1))
            assert (Q(2 * (m + 1), q ** (n + 1) * n * n) ** (n - 1)
                    * E_HI ** (2 * n + 1) * n > 2 * PI_LO)
    print("Theorem 2 and the q-colour remark: LLL condition and closed form OK, q=2,3,5, n<80")
    print("floor of Theorem 2 bound:", " ".join(f"{n}:{local_real(n)}" for n in (2, 3, 4, 12, 13, 14, 69)))
    best = min(range(2, 121), key=lambda n: Q(max(table(n), local_real(n)) + 1, n * n * 2 ** n))
    b = max(table(best), local_real(best)) + 1
    print(f"smallest best/(n^2 2^n), 2<=n<=120: n={best}, constant 1/{best**2 * 2**best / b:.4f}")
    # Sun and Li (2007), Theorem 1 with m = 2: constant 1/(4 e^2)
    assert 4 * E_HI ** 2 < 60
    print(f"1/(4e^2) = 1/{float(4 * E_LO ** 2):.3f} > 1/60;  1/(2e^2) = 1/{float(2 * E_LO ** 2):.3f};"
          f"  1/e^2 = 1/{float(E_LO ** 2):.3f}")
    print("ALL ADVERSARIAL CHECKS PASSED")


if __name__ == "__main__":
    main()
