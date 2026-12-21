"""Prover for c(22) = 20: for each of the 80 (5,22)-graphs find pairs (c,x) that no 19 maximal independent sets
cover (CEGAR, pysat), write them to cert22/pairs_NN.txt, build the CNF with the independent mkcnf.py and produce a
DRAT refutation with Glucose 4.  usage: python prove22.py index"""
import sys, os, time
import cover, mkcnf
from pysat.solvers import Glucose4
from pysat.formula import CNF
i = int(sys.argv[1]); d = int(sys.argv[2]) if len(sys.argv) > 2 else 19
L = open('data/tf_graphs_22v_5chrom.g6').read().split(); g = L[i]
os.makedirs('cert22', exist_ok=True); t0 = time.time()
r = cover.run(g, d, 3600, False)
assert r[0] == 'UNSAT', r[0]
pairs = sorted(set(cover.PAIRS))
pf = 'cert22/pairs_%02d.txt' % i
with open(pf, 'w', newline='\n') as f:
    for col, x in pairs: f.write(''.join(map(str, col)) + ' %d\n' % x)
n, m, top, cl = mkcnf.build(g, mkcnf.read_pairs(pf), d)
cnf = 'cert22/cov_%02d.cnf' % i
with open(cnf, 'w', newline='\n') as f:
    f.write('p cnf %d %d\n' % (top, len(cl)))
    for c in cl: f.write(' '.join(map(str, c)) + ' 0\n')
s = Glucose4(bootstrap_with=cl, with_proof=True)
assert s.solve() is False
proof = s.get_proof()
with open('cert22/cov_%02d.drat' % i, 'w', newline='\n') as f:
    for line in proof: f.write(line + '\n')
print(i, g, 'pairs', len(pairs), 'mis', m, 'clauses', len(cl), 'proof lines', len(proof), 'time', round(time.time() - t0, 1), flush=True)
