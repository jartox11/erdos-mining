"""Control for mkcnf.at_most: for 2 <= n <= 9 and 1 <= d < n, every 0/1 assignment of the n literals extends to a model of
the counter clauses if and only if at most d of them are true (checked with a SAT solver under assumptions), and
maximal_independent_sets agrees with a direct subset enumeration on 200 random graphs."""
import itertools, random
from pysat.solvers import Glucose4
import mkcnf
bad = 0; tests = 0
for n in range(2, 10):
    for d in range(1, n):
        cl, top = mkcnf.at_most(list(range(1, n + 1)), d, n)
        s = Glucose4(bootstrap_with=cl + [[1, -1]])
        for bits in itertools.product([0, 1], repeat=n):
            r = s.solve(assumptions=[(i + 1) if b else -(i + 1) for i, b in enumerate(bits)])
            tests += 1; bad += (r != (sum(bits) <= d))
print('counter tests', tests, 'mismatches', bad)
rng = random.Random(7); bad2 = 0
for t in range(200):
    n = rng.randint(1, 11); E = {(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < 0.3}
    A = set(mkcnf.maximal_independent_sets(n, E))
    B = set()
    for mask in range(1 << n):
        S = [u for u in range(n) if mask >> u & 1]
        if any((a, b) in E for a in S for b in S if a < b): continue
        if all(u in S or any((min(u, w), max(u, w)) in E for w in S) for u in range(n)): B.add(tuple(S))
    bad2 += (A != B)
print('MIS tests 200 mismatches', bad2)
