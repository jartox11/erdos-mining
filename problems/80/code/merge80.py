#!/usr/bin/env python3
"""Erdos #80 -- merge the per-part outputs of mk_geng / mk_check for one order (geng res/mod parts).
Sums graphs, admissible classes and labelled counts per exact booksize b; takes the max of maxedges
and adds the numbers of classes attaining it; keeps one witness when present.  Fails if a part is
truncated or of a different order, or if the total number of graphs is not the number of graphs of
that order (OEIS A000088), which catches a part cut short by a dead generator.  Then prints M_k(n) = max over b <= k."""
import sys, re
tot = 0; order = None; B = {}
for f in sys.argv[1:]:
    n = None; last = -1
    for l in open(f):
        m = re.match(r'n=(\d+) graphs=(\d+)', l)
        if m: n = int(m.group(1)); tot += int(m.group(2)); continue
        m = re.match(r'b=(\d+) admissible_classes=(\d+)(?: labelled=(\d+))? maxedges=(-?\d+) classes=(\d+)(?: witness=(\S*))?', l)
        if m:
            b, ac, lab, me, c, w = int(m.group(1)), int(m.group(2)), int(m.group(3) or 0), int(m.group(4)), int(m.group(5)), m.group(6) or ''
            last = b
            d = B.setdefault(b, dict(ac=0, lab=0, me=-1, c=0, w=''))
            d['ac'] += ac; d['lab'] += lab
            if me > d['me']: d['me'] = me; d['c'] = c; d['w'] = w
            elif me == d['me'] and me >= 0: d['c'] += c; d['w'] = d['w'] or w
    assert n is not None and last == n - 2, (f, "truncated part")
    assert order in (None, n); order = n
A000088 = {3: 4, 4: 11, 5: 34, 6: 156, 7: 1044, 8: 12346, 9: 274668, 10: 12005168, 11: 1018997864}
assert tot == A000088.get(order, tot), ("total number of graphs differs from OEIS A000088", tot)
print(f"n={order} graphs={tot} parts={len(sys.argv) - 1} admissible_classes_total={sum(d['ac'] for d in B.values())}")
run = -1
for b in range(order - 1):
    d = B[b]; run = max(run, d['me'])
    print(f"b={b} admissible_classes={d['ac']} labelled={d['lab']} maxedges={d['me']} classes={d['c']} witness={d['w']} M_k={run}")
