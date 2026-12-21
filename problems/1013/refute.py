"""Refute a CNF with Glucose 4 and write its DRAT proof.  usage: python refute.py in.cnf out.drat
(any proof-producing SAT solver can be used instead; this is only the prover side)"""
import sys
from pysat.solvers import Glucose4
from pysat.formula import CNF
s = Glucose4(bootstrap_with=CNF(from_file=sys.argv[1]).clauses, with_proof=True)
r = s.solve(); print('satisfiable' if r else 'UNSATISFIABLE')
if not r: open(sys.argv[2], 'w', newline='\n').write('\n'.join(s.get_proof()) + '\n')
