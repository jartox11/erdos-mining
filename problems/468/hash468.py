"""Erdős #468 — SHA-256 digests of the byte sequence a(1), ..., a(x) (one byte per term) at the checkpoints
x = 1, 2, 5 times a power of ten.  Same convention as the 10^6 digest published in the report of
erdosproblemaday.com/report/468, which this script reproduces as a control.

usage:  python hash468.py <file with a(1..X), one byte each> [output json]
"""
import sys, json, hashlib

SITE_1E6 = 'd23bc50738ae2066183f9c8e99fe2cfcf4c3d89896575df7858be491242d7169'
path = sys.argv[1]
marks = []
k = 1
while k <= 10 ** 12:
    marks += [k, 2 * k, 5 * k]
    k *= 10
h = hashlib.sha256()
out = {}
pos = 0
with open(path, 'rb') as f:
    for m in marks:
        need = m - pos
        ok = True
        while need > 0:
            buf = f.read(min(need, 1 << 24))
            if not buf:
                ok = False
                break
            h.update(buf)
            need -= len(buf)
            pos += len(buf)
        if not ok:
            break
        out[str(m)] = h.copy().hexdigest()
assert out['1000000'] == SITE_1E6, 'digest at 10^6 differs from the published one'
print('digest at 10^6 equals the published one:', SITE_1E6)
for m, d in out.items():
    print(m, d)
if len(sys.argv) > 2:
    json.dump({'convention': 'sha256 of bytes a(1)..a(x), one byte per term', 'length_of_file': pos, 'digests': out},
              open(sys.argv[2], 'w'), indent=1)
