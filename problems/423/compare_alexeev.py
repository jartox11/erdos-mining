"""Erdős #423 — compare our list with the list of holes up to 2^37 published by Boris Alexeev (16 Jan 2026).

usage:  python compare_alexeev.py results/holes_below_2e42.txt [local copy]

His file is downloaded at run time from the commit he linked in the forum thread of the problem
(github.com/plby/lean-proofs, commit 19d32306834b18984114d24ca5acd1a934ef8721, other/b048973.txt) and is not
redistributed here.
"""
import sys, hashlib, urllib.request, bisect
URL = 'https://raw.githubusercontent.com/plby/lean-proofs/19d32306834b18984114d24ca5acd1a934ef8721/other/b048973.txt'
raw = open(sys.argv[2], 'rb').read() if len(sys.argv) > 2 else urllib.request.urlopen(
    urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read()
print('sha256 of his file:', hashlib.sha256(raw).hexdigest())
his = [int(l.split()[-1]) for l in raw.decode().splitlines() if l.strip() and not l.startswith('#')]
ours = [int(x) for x in open(sys.argv[1]).read().split()]
k = bisect.bisect_right(ours, 2 ** 37)
print('his holes:', len(his), ' largest:', his[-1], ' ours up to 2^37:', k)
assert his == ours[:k], 'DISAGREEMENT'
print('identical up to 2^37; holes of ours above 2^37:', len(ours) - k)
