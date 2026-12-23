"""Erdős #359 — short checker (Python standard library only).

usage:  python check359.py results/census_2^36.txt results/first_100000_terms.txt [log2 of the dense re-sieve, default 24]

It does NOT redo the big computation.  In a few minutes it checks
 1. the literal definition (a_1 = 1; a_{i+1} = least integer that is not a sum of consecutive earlier terms)
    against the first terms of the list;
 2. a dense sieve by last term below 2^B against the first 100000 terms, the counts A(2^k) for k <= B and the
    values a(10^j) that fall below 2^B.
"""
import sys

census, first = sys.argv[1], sys.argv[2]
B = int(sys.argv[3]) if len(sys.argv) > 3 else 24
terms_file = [int(x) for x in open(first).read().split()]
A = {}; a10 = {}
mode = None
for line in open(census):
    p = line.split()
    if line.startswith('k '): mode = 'A'; continue
    if line.startswith('n '): mode = 'a'; continue
    if len(p) == 2 and p[0].isdigit():
        (A if mode == 'A' else a10)[int(p[0])] = int(p[1])

# 1. literal definition
a = [1]; sums = {1}
while len(a) < 1500:
    n = a[-1] + 1
    while n in sums: n += 1
    a.append(n)
    s = 0
    for x in reversed(a):
        s += x; sums.add(s)
assert a == terms_file[:len(a)], 'literal definition disagrees'
print(f'1. literal definition: first {len(a)} terms agree (a({len(a)}) = {a[-1]})')

# 2. dense sieve by last term
LIM = 1 << B
is_sum = bytearray(LIM + 1)
terms = []
for v in range(1, LIM + 1):
    if is_sum[v]: continue
    s = v
    for i in range(len(terms) - 1, -1, -1):
        s += terms[i]
        if s > LIM: break
        is_sum[s] = 1
    terms.append(v)
k = min(len(terms), len(terms_file))
assert terms[:k] == terms_file[:k], 'dense sieve disagrees with the list of first terms'
import bisect
ks = [e for e in range(0, B + 1) if e in A]
for e in ks:
    assert bisect.bisect_right(terms, 1 << e) == A[e], f'A(2^{e}) disagrees'
n = 1
while n <= len(terms) and n in a10:
    assert terms[n - 1] == a10[n], f'a({n}) disagrees'
    n *= 10
print(f'2. dense sieve up to 2^{B}: {len(terms)} terms; first {k} terms, A(2^k) for k <= {max(ks)} and a(10^j) for 10^j <= {n // 10} agree')
