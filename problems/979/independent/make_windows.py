#!/usr/bin/env python3
"""Random value windows in [10^16, 10^17) for pairs22.py win.
usage: python make_windows.py seed how_many log2_width > windows.json"""
import sys, json, random

seed, k, e = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rng = random.Random(seed)
W = 1 << e
los = sorted(rng.randrange(10 ** 16, 10 ** 17 - W) for _ in range(k))
assert all(a + W <= b for a, b in zip(los, los[1:])), "overlap: change the seed"
print(json.dumps([[lo, lo + W] for lo in los]))
