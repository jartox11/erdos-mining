#!/usr/bin/env python3
"""Erdős #334 — download the two OEIS entries (not copied into this folder) and compare them with our table.

usage: python fetch_oeis.py [results/table_y139.txt]

Prints the SHA-256 of what was downloaded.  On 2026-12-23 they were
  b045535.txt (A045535, n = 0..50):
      cd77b33e152c86d13ac366034de0633517fa135b4ee8af1dd4701493f5a3de24
  the 30 terms a(0..29) of A062241, joined by commas:
      303b831579a1cc7633bc0db3243b0196bbf93a73c73ee11780e8faee5015ee08
"""
import sys, os, hashlib, urllib.request

here = os.path.dirname(os.path.abspath(__file__))
table_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, 'results', 'table_y139.txt')
UA = {'User-Agent': 'python-urllib (sequence check)'}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()


b = get('https://oeis.org/A045535/b045535.txt')
print('sha256 b045535.txt:', hashlib.sha256(b).hexdigest())
A045535 = {int(l.split()[0]): int(l.split()[1]) for l in b.decode().splitlines() if l.strip() and not l.startswith('#')}
e = get('https://oeis.org/search?q=id:A062241&fmt=text').decode()
terms = ''.join(l.split(None, 2)[2] for l in e.splitlines() if l[:2] in ('%S', '%T', '%U'))
A062241 = [int(v) for v in terms.split(',') if v.strip()]
print('sha256 of the A062241 terms:', hashlib.sha256(','.join(map(str, A062241)).encode()).hexdigest(), f'({len(A062241)} terms)')

ours = [(int(l.split()[0]), int(l.split()[1])) for l in open(table_path) if not l.startswith('#')]
print('  k  prime(k)  our G(prime(k))    A062241(k)        A045535(k-1)')
ok = True
for k, (y, g) in enumerate(ours, start=1):
    a = A062241[k] if k < len(A062241) else None
    c = A045535.get(k - 1)
    flag = ''
    if a is not None and a != g:
        flag += '  DIFFERS from A062241'; ok = False
    if a is None:
        flag += '  (not in A062241)'
    if c != g:
        flag += '  DIFFERS from A045535'; ok = False
    print(f'{k:3d} {y:6d} {g:16d} {str(a) if a is not None else "-":>16s} {c:16d}{flag}')
print('agreement with every published term:', ok)
