#!/usr/bin/env python3
"""Merge the outputs of qfast / qtab_geng over the res/mod parts of one order.

Prints the total number of graphs, the sum of the labelled totals when present, and for every m the
maximum q over the parts that actually contain a graph attaining their value (classes > 0), the
number of classes attaining it and one witness.  A part reporting a value with classes=0 (a qfast
seed that no graph of that part reached) is ignored for that m.  Fails if the parts are of
different orders, if a part is truncated (last m missing), or if for some m no part has a graph.
With --double the class counts are multiplied by 2 (order 11 run restricted to <= 27 edges: the
complement classes are the other half, see run11.sh).
"""
import sys, re
args = [a for a in sys.argv[1:] if a != '--double']; mult = 2 if '--double' in sys.argv else 1
tot = 0; lab = 0; best = {}; order = None
for f in args:
    n = None; ms = []
    for l in open(f):
        m = re.match(r'n=(\d+) graphs=(\d+)', l)
        if m:
            n = int(m.group(1)); tot += int(m.group(2))
            t = re.search(r'labelled_total_hi=(\d+) labelled_total_lo=(\d+)', l)
            if t: lab += (int(t.group(1)) << 64) + int(t.group(2))
            continue
        m = re.match(r'm=(\d+) q=(-?\d+) classes=(\d+) witness=(\S*)', l)
        if m:
            k, q, c, w = int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4)
            ms.append(k)
            if c == 0: continue
            assert w, (f, k, "classes > 0 but no witness")
            if k not in best or q > best[k][0]: best[k] = [q, c, w]
            elif q == best[k][0]: best[k][1] += c
    assert n is not None and ms and ms[-1] == n, (f, "truncated or empty part")
    assert order in (None, n), "parts of different orders"; order = n
print(f"n={order} graphs={tot} labelled_total={lab} parts={len(args)} class_multiplier={mult}")
for k in range(3, order + 1):
    assert k in best, (k, "no part contains a graph attaining its reported value")
    print(f"m={k} q={best[k][0]} classes={best[k][1] * mult} witness={best[k][2]}")
