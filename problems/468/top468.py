"""Erdős #468 — list every n with a(n) >= T from the byte file a(1..X) (one byte per term).

usage:  python top468.py <byte file> <T> [output json]
"""
import sys, json

path, T = sys.argv[1], int(sys.argv[2])
found = []
pos = 0
with open(path, 'rb') as f:
    while True:
        buf = f.read(1 << 24)
        if not buf:
            break
        top = max(buf)
        for v in range(T, top + 1):
            i = buf.find(v)
            while i >= 0:
                found.append([pos + i + 1, v])
                i = buf.find(v, i + 1)
        pos += len(buf)
found.sort()
print(f'{len(found)} integers n <= {pos} with a(n) >= {T}')
for n, v in found:
    print(n, v)
if len(sys.argv) > 3:
    json.dump({'X': pos, 'threshold': T, 'n_and_a': found}, open(sys.argv[3], 'w'))
