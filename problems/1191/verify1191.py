"""Independent check for Erdos #1191 rulers. Lines: n P Q b_0 ... b_n.  Usage: verify1191.py best.txt [nmin]
Uses pair sums (Sidon test), not differences, and exact fractions; shares no code or method with ladder.cpp."""
import sys
from fractions import Fraction as F
PUB = {35:F(1290,961),36:F(722,529),37:F(1159,841),38:F(2137,1444),39:F(1047,676),40:F(1047,676),41:F(1031,648),42:F(1031,648),
       43:F(1031,648),44:F(1031,648),45:F(1551,961),46:F(1551,961),47:F(2709,1600),48:F(630,361),49:F(630,361),50:F(630,361), **{n:F(4417,2209) for n in range(51,61)}}
def check(b):
    assert b[0] == 0 and all(x < y for x, y in zip(b, b[1:]))
    sums = {b[i]+b[j] for i in range(len(b)) for j in range(i, len(b))}
    return len(sums) == len(b)*(len(b)+1)//2
bad = 0; nmin = int(sys.argv[2]) if len(sys.argv) > 2 else 35
assert not check([0,1,2]) and check([0,1,4,6])          # controls
for line in open(sys.argv[1]):
    n, p, q, *b = map(int, line.split())
    if n < nmin: continue
    ok = len(b) == n+1 and check(b)
    r = max(F(b[k], k*k) for k in range(1, n+1)); ok &= r == F(p, q); bad += not ok
    pub = PUB.get(n)
    print(n, r, f"{float(r):.6f}", "ok" if ok else "BAD", "" if pub is None else f"public {float(pub):.6f} " + ("better" if r < pub else "NOT better"))
print("bad:", bad); sys.exit(bad > 0)
