#!/usr/bin/env python3
"""Erdos #530: elementary checks around search530.js (Python standard library only).

1. Upper bounds: {0..16} has no 6-element Sidon subset, {0..24} has no 7-element one.
2. 0, 1, 4, 10, 12, 17 is Sidon, so an 18-term progression has a 6-element Sidon subset.
3. Brute force: lists all integer sets in small windows with no K-element Sidon subset and
   writes them to a file, so that `node search530.js --follow K FILE` can check that the
   cone search does not lose any of them.
Usage: python check530.py OUTDIR
"""
import sys, os

def max_sidon(n):
    """size of a largest Sidon subset of {0..n-1}, by plain backtracking"""
    best = 0
    def go(s, diffs, start):
        nonlocal best
        best = max(best, len(s))
        for x in range(start, n):
            d = {x - y for y in s}
            if not (d & diffs):
                go(s + [x], diffs | d, x + 1)
    go([], frozenset(), 0)
    return best

def is_sidon(s):
    d = [b - a for i, a in enumerate(s) for b in s[i + 1:]]
    return len(d) == len(set(d))

def window_sets(K, L, least):
    """all A with min A = 0, max A <= L, |A| >= least and no K-element Sidon subset"""
    out = []
    def go(A, sidons):                       # sidons: all Sidon subsets of A with < K elements
        if len(A) >= least:
            out.append(A)
        for x in range(A[-1] + 1, L + 1):
            new, ok = [], True
            for s, d in sidons:
                e = {x - y for y in s}
                if not (e & d):
                    if len(s) == K - 1:
                        ok = False
                        break
                    new.append((s + (x,), d | e))
            if ok:
                go(A + (x,), sidons + new)
    go((0,), [((), frozenset()), ((0,), frozenset())])
    return out

def main():
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    a, b, c = max_sidon(17), max_sidon(18), max_sidon(25)
    print("largest Sidon subset of 17, 18, 25 consecutive integers:", a, b, c)
    assert (a, b, c) == (5, 6, 6) and is_sidon([0, 1, 4, 10, 12, 17])
    for K, L, least in ((4, 24, 4), (5, 17, 5), (6, 19, 12)):
        sets = window_sets(K, L, least)
        name = os.path.join(outdir, "window_K%d.txt" % K)
        with open(name, "w") as f:
            for s in sets:
                f.write(" ".join(map(str, s)) + "\n")
        print("K=%d window 0..%d: %d sets of size >= %d, largest size %d"
              % (K, L, len(sets), least, max(map(len, sets))))
    print("PASS")

if __name__ == "__main__":
    main()
