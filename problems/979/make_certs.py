#!/usr/bin/env python3
"""Write results/multi4.txt: every integer with at least 4 representations found by the
census (enum4.py output), with all its representations recomputed by reps4.py.

Usage: python make_certs.py results/census_*.jsonl [extra n ...] > results/multi4.txt
"""
import sys
from aggregate import aggregate
from reps4 import PairTable, iroot4

files = [a for a in sys.argv[1:] if not a.isdigit()]
extra = [int(a) for a in sys.argv[1:] if a.isdigit()]
agg = aggregate(files)
ns = sorted(set([n for n, m in agg["list"]] + extra))
claimed = dict(agg["list"])
T = PairTable(iroot4(max(ns)))
for n in ns:
    r = T.reps(n)
    assert n not in claimed or claimed[n] == len(r), (n, claimed.get(n), len(r))
    print(n, len(r), "; ".join(" ".join(map(str, q)) for q in r))
