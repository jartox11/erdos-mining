#!/usr/bin/env python3
"""Adversarial check for the write-up on Erdos #1157. Standard library only. Do not use -O.

Part 1: ex_r(n, F(k, s)) computed from the definition ("every k-subset of [n] contains at most
s-1 edges") by branch and bound over actual r-subsets of [n], with one counter per k-subset.
No components, no mu, no vertex types. Compared with the formula of the statement.

Symmetry breaking: edges are added in lexicographic order, and an edge may only bring in new
vertices that are the smallest unused ones. This loses nothing: take the labelling whose sorted
edge list is lexicographically least. If its i-th edge contained a new vertex v while a smaller
u was unused and outside that edge, exchanging u and v would fix the first i-1 edges and
decrease the i-th, giving a smaller list.

Part 2: least number of parts of a partition of e whose q largest parts add up to at most s-1
(the optimum among disjoint loose trees), by brute force over partitions, against (1).

A case that needs more than NODE_LIMIT nodes is dropped and listed, never counted as passed;
values of n with more than 12000 k-subsets are not attempted (each row shows the n covered).
"""
import time
from itertools import combinations
from math import comb

NODE_LIMIT = 60_000

class TooBig(Exception):
    pass

def formula(r, k, s, n):
    if k <= r:
        return comb(n, r)
    if k >= r * s:
        return s - 1
    q = k - (r - 1) * s
    assert 1 <= q <= s - 1
    c = (s - 1) // q
    m, D = n - k + r - 1, (r - 1) * c + 1
    a, b = divmod(m, D)
    return s - 1 + c * a + max(0, (b - 1) // (r - 1))

def brute_ex(r, k, s, n):
    edges = list(combinations(range(n), r))              # lexicographic
    number = {K: i for i, K in enumerate(combinations(range(n), k))}
    inside = []
    for f in edges:
        rest = [v for v in range(n) if v not in f]
        inside.append([number[tuple(sorted(f + x))] for x in combinations(rest, k - r)] if k >= r else [])
    top = [f[-1] for f in edges]
    count = [0] * len(number)
    best, best_set, nodes = 0, [], 0
    chosen = []

    def rec(cand, used):
        """cand: later edges that can individually be added; used: vertices 0..used-1 are used."""
        nonlocal best, best_set, nodes
        nodes += 1
        if nodes > NODE_LIMIT:
            raise TooBig
        if len(chosen) > best:
            best, best_set = len(chosen), chosen[:]
        for pos, i in enumerate(cand):
            if len(chosen) + len(cand) - pos <= best:
                return
            f = edges[i]
            new = [v for v in f if v >= used]
            if new != list(range(used, used + len(new))):
                continue
            for K in inside[i]:
                count[K] += 1
            chosen.append(i)
            rest = [j for j in cand[pos + 1:] if all(count[K] < s - 1 for K in inside[j])]
            rec(rest, max(used, top[i] + 1))
            chosen.pop()
            for K in inside[i]:
                count[K] -= 1

    rec(list(range(len(edges))), 0)
    E = [set(edges[i]) for i in best_set]                 # recheck the witness from scratch
    assert len(E) == best
    for K in combinations(range(n), k):
        assert sum(f <= set(K) for f in E) <= s - 1
    return best

def part_1():
    done, dropped, above, t0 = 0, [], 0, time.time()
    plan = [(2, 7, 13), (3, 6, 16), (4, 5, 17), (5, 3, 16)]
    for r, smax, nmax in plan:
        for s in range(2, smax + 1):
            ks = [k for k in range(2, r + 1)] + list(range((r - 1) * s + 1, r * s + 2))
            for k in ks:
                row = []
                for n in range(max(k, r), nmax + 1):
                    if k <= r and n > r + 3:
                        break
                    if comb(n, k) > 12000:
                        break
                    try:
                        v = brute_ex(r, k, s, n)
                    except TooBig:
                        dropped.append((r, k, s, n))
                        break
                    assert v == formula(r, k, s, n), ("MISMATCH", r, k, s, n, v, formula(r, k, s, n))
                    row.append((n, v)); done += 1
                    above += (r < k < r * s and v > s - 1)
                if row:
                    print(f"  r={r} k={k} s={s}: (n, ex) =", *row, flush=True)
    print(f"1. {done} exact values from the definition agree with the statement "
          f"({above} of them in the main range with ex > s-1)")
    print("   dropped, not checked (node limit), with all larger n:", dropped)
    assert done > 100 and above > 40

def part_2():
    def partitions(e, largest):
        if e == 0:
            yield ()
            return
        for a in range(min(e, largest), 0, -1):
            for rest in partitions(e - a, a):
                yield (a,) + rest
    cnt = 0
    for e in range(2, 27):
        least = {}
        for p in partitions(e, e):
            acc = 0
            for q, a in enumerate(p, 1):                  # q largest parts
                acc += a
                if (q, acc) not in least or least[q, acc] > len(p):
                    least[q, acc] = len(p)
        for s in range(2, e + 1):
            for q in range(1, s):
                c = (s - 1) // q
                t = min(v for (qq, acc), v in least.items() if qq == q and acc <= s - 1)
                assert t == q + -(-(e - s + 1) // c), (e, s, q, t)
                cnt += 1
    print(f"2. optimal tree sizes: {cnt} triples (e, s, q) with e <= 26 agree with (1)")

if __name__ == "__main__":
    part_1()
    part_2()
    print("ALL ADVERSARIAL CHECKS PASSED")
