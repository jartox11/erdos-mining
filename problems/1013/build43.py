"""Build the 43-vertex graph: H = graph 44 of the (5,22) list, 20 maximal independent sets found by cover.py, apex v."""
import cover, g6util
from pysat.solvers import Glucose4
L = open('data/tf_graphs_22v_5chrom.g6').read().split(); g = L[44]
r = cover.run(g, 20, 3600, False); assert r[0] == 'FOUND'
sets = r[3]; n, adj = g6util.dec(g); N = n + len(sets) + 1; A = adj + [0] * (len(sets) + 1)
for j, I in enumerate(sets):
    s = n + j
    for u in I: A[s] |= 1 << u; A[u] |= 1 << s
    A[s] |= 1 << (N - 1); A[N - 1] |= 1 << s
g43 = g6util.enc(N, A); open('G43.g6', 'w', newline='\n').write(g43 + '\n')
with open('G43_sets.txt', 'w', newline='\n') as f:
    f.write('H = %s\n' % g)
    for j, I in enumerate(sets): f.write('s%d (vertex %d): %s\n' % (j, n + j, ' '.join(map(str, I))))
print(N, sum(bin(x).count('1') for x in A) // 2, g43)
