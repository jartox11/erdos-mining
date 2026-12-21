"""Independent check of the 43-vertex graph (pure Python, no solver): decodes G43.g6, checks that it is
triangle-free, that its last vertex v has degree 20, that G - N[v] is graph number 44 of the (5,22) list,
writes the CNF 'G43 is 5-colourable' (with one edge precoloured 0,1, which loses no generality) and checks
a 6-colouring found greedily/backtracking.  usage: python verify43.py [out.cnf]"""
import sys
def decode_g6(s):
    data = [ord(ch) - 63 for ch in s.strip()]; n = data[0]; bits = []
    for x in data[1:]: bits.extend((x >> k) & 1 for k in (5, 4, 3, 2, 1, 0))
    E = set(); t = 0
    for j in range(1, n):
        for i in range(j):
            if bits[t]: E.add((i, j))
            t += 1
    return n, E
n, E = decode_g6(open('G43.g6').read())
nb = [set() for _ in range(n)]
for i, j in E: nb[i].add(j); nb[j].add(i)
assert n == 43
assert all(not (nb[i] & nb[j]) for i, j in E), 'triangle'
v = n - 1; assert len(nb[v]) == 20
rest = [u for u in range(n) if u != v and u not in nb[v]]
assert rest == list(range(22))
H = open('data/tf_graphs_22v_5chrom.g6').read().split()[44]; n2, E2 = decode_g6(H)
assert n2 == 22 and E2 == {(i, j) for i, j in E if j < 22}
for s in nb[v]: assert nb[s] - {v} <= set(range(22))
assert len(E) == 223
print('G43: 43 vertices, %d edges, triangle-free, apex degree 20, remainder = (5,22)-graph no. 44' % len(E))
print('degree sequence', sorted(len(x) for x in nb))
# 6-colouring by backtracking
col = [-1] * n; order = sorted(range(n), key=lambda u: -len(nb[u]))
def bt(k):
    if k == n: return True
    u = order[k]
    for c in range(6):
        if all(col[w] != c for w in nb[u]):
            col[u] = c
            if bt(k + 1): return True
    col[u] = -1; return False
assert bt(0) and all(col[i] != col[j] for i, j in E); print('6-colouring:', ''.join(map(str, col)))
# CNF for 5-colourability
K = 5; var = lambda u, c: u * K + c + 1; cl = []
for u in range(n):
    cl.append([var(u, c) for c in range(K)])
for i, j in sorted(E):
    for c in range(K): cl.append([-var(i, c), -var(j, c)])
a, b = min(E); cl.append([var(a, 0)]); cl.append([var(b, 1)])
out = sys.argv[1] if len(sys.argv) > 1 else 'G43_5col.cnf'
with open(out, 'w', newline='\n') as f:
    f.write('p cnf %d %d\n' % (n * K, len(cl)))
    for c in cl: f.write(' '.join(map(str, c)) + ' 0\n')
print('wrote', out, len(cl), 'clauses; precoloured edge', a, b)
