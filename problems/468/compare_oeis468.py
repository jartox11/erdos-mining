"""Erdős #468 — compare with the OEIS b-files of A387502 (a(n)) and A387503 (U(n)), n <= 10^4 (V. Kovač, 2025).

The b-files are downloaded, not copied into the repository; their SHA-256 is printed.  a(n) is recomputed here
from the literal definition, and U(x) is also compared with results/table468.tsv.  Standard library only.

usage:  python compare_oeis468.py
"""
import os, hashlib, urllib.request

here = os.path.dirname(os.path.abspath(__file__))


def bfile(name):
    req = urllib.request.Request(f'https://oeis.org/{name}/b{name[1:]}.txt', headers={'User-Agent': 'python-urllib (b-file check)'})
    raw = urllib.request.urlopen(req, timeout=60).read()
    print(f'{name}: {len(raw)} bytes, sha256 {hashlib.sha256(raw).hexdigest()}')
    out = {}
    for line in raw.decode().splitlines():
        if line.strip() and not line.startswith('#'):
            k, v = line.split()[:2]
            out[int(k)] = int(v)
    return out


b1, b2 = bfile('A387502'), bfile('A387503')
N = max(b1)
assert N == max(b2) and N >= 10000
seen, a, U = set(), {}, {}
tot = 0
for n in range(1, N + 1):
    s = c = 0
    new = []
    for d in range(2, n + 1):
        if n % d == 0:
            s += d
            if s not in seen:
                c += 1
            new.append(s)
    seen.update(new)
    tot += c
    a[n], U[n] = c, tot
assert all(b1[n] == a[n] for n in range(1, N + 1)), 'A387502 differs'
assert all(b2[n] == U[n] for n in range(1, N + 1)), 'A387503 differs'
rows = 0
with open(os.path.join(here, 'results', 'table468.tsv')) as f:
    f.readline()
    for line in f:
        x, Ux = (int(v) for v in line.split()[:2])
        if x <= N:
            assert b2[x] == Ux, ('table', x)
            rows += 1
print(f'A387502 and A387503 agree with the literal definition for n <= {N}; {rows} rows of table468.tsv agree with A387503')
