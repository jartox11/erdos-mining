#!/usr/bin/env python3
"""compare_oeis_323.py -- compare our complete lists of collisions with the OEIS b-files and with
D. Moore's tables of coprime solutions.

  A345010: numbers that are the sum of three fifth powers in two or more ways
  A116643: numbers that are the sum of three sixth powers in two or more ways
  D. Moore, "Generalised Taxicab Numbers" (2009-2010), tables 3_3_5.txt and 3_3_6.txt (Internet Archive copies):
  all coprime solutions of a^k + b^k + c^k = d^k + e^k + f^k up to 17716^5 and 17871^6.

Everything is downloaded at run time (nothing from OEIS or from Moore's pages is stored in this repository).
Usage:  python compare_oeis_323.py
"""
import re, urllib.request

MOORE = {5: 'https://web.archive.org/web/20160324155057id_/http://homepage.ntlworld.com/duncan-moore/taxicab/3_3_5.txt',
         6: 'https://web.archive.org/web/20130521105618id_/http://homepage.ntlworld.com/duncan-moore/taxicab/3_3_6.txt'}

def moore(k, X):
    """integers <= X with two representations that follow from Moore's coprime solutions (times t^k)"""
    req = urllib.request.Request(MOORE[k], headers={'User-Agent': 'Mozilla/5.0'})
    txt = urllib.request.urlopen(req, timeout=120).read().decode('latin-1')
    prim = []
    for line in txt.splitlines():
        t = [int(z) for z in re.findall(r'\d+', line)]
        if len(t) != 6 or '=' not in line: continue
        assert sum(x ** k for x in t[:3]) == sum(x ** k for x in t[3:]), line
        prim.append(sum(x ** k for x in t[:3]))
    vals = set()
    for s in prim:
        t = 1
        while s * t ** k <= X:
            vals.add(s * t ** k); t += 1
    return len(prim), sorted(vals)

def bfile(a):
    req = urllib.request.Request(f'https://oeis.org/A{a}/b{a}.txt', headers={'User-Agent': 'Mozilla/5.0'})
    txt = urllib.request.urlopen(req, timeout=60).read().decode()
    return [int(l.split()[1]) for l in txt.splitlines() if l.strip() and not l.startswith('#')]

def ours(path):
    out = []; X = None
    for l in open(path):
        if l.startswith('#'):
            X = int(l.split('<=')[1].split()[0]); continue
        n, reps = l.split(';')
        n = int(n); reps = [tuple(int(z) for z in r.strip('()').split(',')) for r in reps.split()]
        out.append((n, reps))
    return X, out

for a, k, path in ((345010, 5, 'results/sparse_53_collisions.txt'), (116643, 6, 'results/sparse_63_collisions.txt')):
    b = bfile(a); X, o = ours(path)
    for n, reps in o:                                   # every listed representation is checked
        assert len(reps) >= 2 and len(set(reps)) == len(reps)
        for r in reps:
            assert 0 <= r[0] <= r[1] <= r[2] and sum(t ** k for t in r) == n
    mine = [n for n, _ in o]
    last = b[-1]
    b_in = [n for n in b if n <= X]
    mine_in = [n for n in mine if n <= last]
    zeros = [n for n, reps in o if any(r[0] == 0 for r in reps)]
    multi = [n for n, reps in o if len(reps) > 2]
    print(f'A{a} (k = {k}): b-file has {len(b)} terms, last = {last}; our list is complete up to X = {X} and has {len(mine)} terms')
    print(f'   b-file terms <= X: {len(b_in)}; our terms <= last b-file term: {len(mine_in)}; identical lists: {b_in == mine_in[:len(b_in)] and (last > X or len(mine_in) == len(b_in))}')
    print(f'   b-file terms missing from our list: {sorted(set(b_in) - set(mine))}')
    print(f'   our terms <= last b-file term missing from the b-file: {sorted(set(mine_in) - set(b))}')
    print(f'   our terms beyond the b-file: {len(mine) - len(mine_in)}; with a zero base: {len(zeros)}; with 3 or more representations: {len(multi)}')
    nprim, mv = moore(k, X)
    print(f'   Moore: {nprim} coprime solutions in the table, all identities verified; they give {len(mv)} integers <= X; identical to our list: {mv == mine}')
