"""merge.py out in1 in2 ...: best ruler per n (exact fractions; prefixes of longer rulers count too)."""
import sys, os
from fractions import Fraction as F
best = {}
for p in sys.argv[2:]:
    if not os.path.exists(p): continue
    for line in open(p):
        v = list(map(int, line.split()))
        if len(v) < 5: continue
        b = v[3:]; r = F(0)
        for k in range(1, len(b)):
            r = max(r, F(b[k], k*k))
            if k not in best or r < best[k][0]: best[k] = (r, b[:k+1])
with open(sys.argv[1], 'w', newline='\n') as f:
    for n, (r, b) in sorted(best.items()): f.write(f"{n} {r.numerator} {r.denominator} {' '.join(map(str, b))}\n")
