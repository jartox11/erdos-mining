"""Erdős #423 — compare the list of holes with the OEIS b-file of A048973 (T. D. Noe, 6564 holes below 10^8).

usage:  python compare_oeis.py results/holes_below_2^40.txt [local copy of b048973.txt]

The b-file is downloaded from https://oeis.org/A048973/b048973.txt at run time and is not redistributed here.
SHA-256 of the copy used on 23 Dec 2026 is printed for reference.
"""
import sys, hashlib, urllib.request, bisect
if len(sys.argv) > 2:
    raw = open(sys.argv[2], 'rb').read()
else:
    req = urllib.request.Request('https://oeis.org/A048973/b048973.txt', headers={'User-Agent': 'Mozilla/5.0'})
    raw = urllib.request.urlopen(req, timeout=60).read()
print('b048973.txt sha256:', hashlib.sha256(raw).hexdigest())
b = [int(l.split()[1]) for l in raw.decode().splitlines() if l.strip() and not l.startswith('#')]
holes = [int(x) for x in open(sys.argv[1]).read().split()]
k = bisect.bisect_left(holes, 10 ** 8)
print('OEIS terms:', len(b), ' largest:', b[-1], ' our holes below 10^8:', k)
assert b == holes[:len(b)] and len(b) == k, 'DISAGREEMENT with OEIS'
print('identical to the OEIS b-file below 10^8')
