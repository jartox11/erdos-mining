#!/usr/bin/env python3
"""Checker for the F_3(n) table (Erdos #425, r = 3). Standard library only.

  python check.py            witnesses, definition-level brute force for n <= 20, relation files,
                             pure-Python exhaustive search for n <= 42
  python check.py --cnf DIR  also write one DIMACS file per upper bound (all must be UNSAT)
"""
import hashlib, json, os, re, sys, time
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
PYMAX = 42


def need(ok, what=''):
    if not ok:
        raise SystemExit(f'CHECK FAILED {what}')


def primes(n):
    return [p for p in range(2, n + 1) if all(p % q for q in range(2, int(p ** .5) + 1))]


def distinct_triples(A):
    """The definition: products of 3-subsets are pairwise different."""
    seen = set()
    for a, b, c in combinations(A, 3):
        if a * b * c in seen:
            return False
        seen.add(a * b * c)
    return True


def brute(n):
    """max |A| from the definition, no reduction at all."""
    best = 0

    def rec(m, A, S):
        nonlocal best
        best = max(best, len(A))
        if m == 0 or len(A) + m <= best:
            return
        new = [m * a * b for a, b in combinations(A, 2)]
        if len(set(new)) == len(new) and not S.intersection(new):
            rec(m - 1, A + [m], S.union(new))
        rec(m - 1, A, S)
    rec(n, [], frozenset())
    return best


def search(n):
    """Exact value by blocks of largest prime factor (same reductions as f3_search.c, written apart)."""
    P = primes(n)
    lpf = {1: 2}
    for p in P:
        for m in range(p, n + 1, p):
            lpf[m] = p
    blocks = {p: [x for x in range(1, n + 1) if lpf[x] == p] for p in P}
    G = {-1: 0}
    A, two, three = [], set(), set()

    def go(b, i, block, chosen, top):
        nonlocal best
        if len(A) + len(block) - i + G[b - 1] <= best:
            return
        if i == len(block):
            p = P[b]
            if p * p > n:
                if not chosen or (len(chosen) == 1 and chosen[0] != p):
                    return
                pat[b] = tuple(x // p for x in chosen)
                if b < top and n // P[b + 1] == n // p and pat[b] > pat[b + 1]:
                    return
            if b == 0:
                best = len(A)
            else:
                go(b - 1, 0, blocks[P[b - 1]], [], top)
            return
        x = block[i]
        n2 = [x * a for a in A]
        if two.isdisjoint(n2):
            n3 = [x * a * c for a, c in combinations(A, 2)]
            if three.isdisjoint(n3):
                two.update(n2); three.update(n3); A.append(x)
                go(b, i + 1, block, chosen + [x], top)
                A.pop(); two.difference_update(n2); three.difference_update(n3)
        go(b, i + 1, block, chosen, top)

    for top in range(len(P)):
        best, pat = G[top - 1], {}
        go(top, 0, blocks[P[top]], [], top)
        G[top] = best
    return G[len(P) - 1]


def normal_clauses(n):
    """Hold for every maximum set of minimum element sum (see WRITEUP.md, section 2)."""
    P, out = primes(n), []
    for p in P:
        M = [p * c for c in range(2, n // p + 1)]
        if not M:
            out.append([p])
        out += [[p] + M[:i] + M[i + 1:] for i in range(len(M))]
    for p, q in combinations(P, 2):
        k = n // p
        if n // q != k or not 2 <= k <= 4:
            continue
        need(k < p)
        subsets = [[c for c in range(1, k + 1) if m >> (c - 1) & 1] for m in range(1 << k)]
        for S in subsets:
            for T in subsets:
                if S and T and sum(S) < sum(T):
                    out.append([-p * c if c in S else p * c for c in range(1, k + 1)] +
                               [-q * c if c in T else q * c for c in range(1, k + 1)])
    return out


def at_least(n, k, top):
    """Clauses for x_1+...+x_n >= k; s(i,j) implies that at least j of x_1..x_i are true."""
    var, cl = {}, []

    def s(i, j):
        nonlocal top
        if (i, j) not in var:
            top += 1
            var[i, j] = top
        return var[i, j]
    for i in range(1, n + 1):
        for j in range(1, k + 1):
            if j > i:
                cl.append([-s(i, j)])
                continue
            if i == 1:
                cl.append([-s(1, 1), 1])
                continue
            cl.append([-s(i, j), s(i - 1, j), i])
            if j > 1:
                cl.append([-s(i, j), s(i - 1, j), s(i - 1, j - 1)])
    cl.append([s(n, k)])
    return cl, top


def check_relation(c, n):
    """c is a set of 4 or 6 distinct integers splitting into two halves of equal product."""
    if len(set(c)) != len(c) or len(c) not in (4, 6) or min(c) < 1 or max(c) > n:
        return False
    tot = 1
    for x in c:
        tot *= x
    for half in combinations(c, len(c) // 2):
        p = 1
        for x in half:
            p *= x
        if p * p == tot:
            return True
    return False


def main():
    t0 = time.time()
    data = json.load(open(os.path.join(HERE, 'results', 'table.json')))
    F = {int(k): v for k, v in data['F3'].items()}
    N = max(F)
    need(sorted(F) == list(range(1, N + 1)))
    wit = {int(k): v for k, v in data['witnesses'].items()}
    for n in range(1, N + 1):
        need(n == 1 or F[n - 1] <= F[n] <= F[n - 1] + 1, f'step n={n}')
        if n > 5 and n in primes(n):    # a prime p > n/2 is in no relation, so it can always be added
            need(F[n] == F[n - 1] + 1, f'prime step n={n}')
        if n == 1 or F[n] > F[n - 1]:
            w = wit[n]
            need(len(set(w)) == len(w) == F[n] and min(w) >= 1 and max(w) <= n and distinct_triples(w))
    print(f'lower bounds: witness at every jump, n <= {N}: ok')
    for n in range(1, 21):
        need(brute(n) == F[n], n)
    print('n <= 20: brute force from the definition: ok')
    log = {}
    for line in open(os.path.join(HERE, 'results', 'search_log.txt')):
        if not line.startswith('#'):
            a, b = line.split('|')
            log[int(a.split()[0])] = (int(a.split()[1]), list(map(int, b.split())))
    for n, (f, w) in log.items():
        if n <= N:
            need(f == F[n] == len(set(w)) and max(w) <= n and distinct_triples(w), f'search_log n={n}')
    need(set(range(5, N)) <= set(log), 'search_log incomplete')
    print('table agrees with the output of f3_search.c: ok')
    drat = {}
    for line in open(os.path.join(HERE, 'results', 'drat_log.txt')):
        m = re.match(r'F3_(\d+)_le_(\d+) cnf_sha256=(\w+) .*s UNSATISFIABLE .*s VERIFIED', line)
        if m:
            drat[int(m[1])] = (int(m[2]), m[3])
    ends = [n for n in range(1, N + 1) if n == N or F[n + 1] > F[n]]
    for n in range(8, PYMAX + 1):
        if n in ends or n == PYMAX:
            need(search(n) == F[n], n)
    print(f'n <= {PYMAX}: exhaustive search in Python: ok   [{time.time() - t0:.0f} s]')
    out = sys.argv[sys.argv.index('--cnf') + 1] if '--cnf' in sys.argv else None
    for n in ends:
        if n <= 5 or F[n] == F[n - 1] + 1:
            continue                    # F(n) <= F(n-1) + 1 already gives the upper bound
        f = os.path.join(HERE, 'certs', f'relations_{n}.json')
        if not os.path.exists(f):
            if n > PYMAX:
                print(f'n = {n}: F_3 <= {F[n]} rests on two exhaustive C programs (rerun them to confirm)')
            continue
        rel = json.load(open(f))
        need(all(check_relation(c, n) for c in rel), f'relations n={n}')
        card, top = at_least(n, F[n] + 1, n)
        cl = card + normal_clauses(n) + [[-x for x in c] for c in rel]
        text = f'p cnf {top} {len(cl)}\n' + ''.join(' '.join(map(str, c)) + ' 0\n' for c in cl)
        need(drat.get(n) == (F[n], hashlib.sha256(text.encode()).hexdigest()), f'drat_log n={n}')
        if out:
            os.makedirs(out, exist_ok=True)
            with open(os.path.join(out, f'F3_{n}_le_{F[n]}.cnf'), 'w', newline='\n') as h:
                h.write(text)
        print(f'n = {n}: {len(rel)} relations valid; CNF is the one refuted in drat_log.txt'
              ' (this script does not run a SAT solver)')
    print(f'ALL CHECKS PASSED; upper bounds above n = {PYMAX} rest on the logged runs [{time.time() - t0:.0f} s]')


if __name__ == '__main__':
    main()
