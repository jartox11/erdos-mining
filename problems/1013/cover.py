"""Erdos #1013: extension of a triangle-free 5-chromatic graph H to a triangle-free 6-chromatic graph
G = H + S + v, where v is adjacent to the independent set S and each s in S is adjacent to a maximal
independent set I_s of H.  G is not 5-colourable iff for every proper 5-colouring c of H and every
colour x there is s with c(I_s) >= [5] minus {x}.  CEGAR: a SAT solver chooses at most d maximal independent
sets; a second (incremental) SAT solver looks for a 5-colouring of the resulting G.
usage: python cover.py file.g6 index d [timeout_s]"""
import sys, time
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType

def dec(s):
    b = [ord(ch) - 63 for ch in s.strip()]; n = b[0]; bits = []
    for x in b[1:]:
        for k in range(5, -1, -1): bits.append((x >> k) & 1)
    adj = [0] * n; t = 0
    for j in range(1, n):
        for i in range(j):
            if bits[t]: adj[i] |= 1 << j; adj[j] |= 1 << i
            t += 1
    return n, adj

def mis_list(n, adj):
    out = []
    def bk(R, P, X):
        if not P and not X: out.append(R); return
        # pivot
        Q = P
        while Q:
            v = (Q & -Q).bit_length() - 1; Q &= Q - 1
            nonnb = ~adj[v] & ~(1 << v)
            bk(R | (1 << v), P & nonnb, X & nonnb)
            P &= ~(1 << v); X |= 1 << v
    bk(0, (1 << n) - 1, 0)
    return out

CLAUSES = []
PAIRS = []
def run(g6, d, tmax=600, verbose=True, enc=None, native=False):
    del CLAUSES[:]; del PAIRS[:]
    n, adj = dec(g6); K = 5
    M = mis_list(n, adj); m = len(M)
    members = [[u for u in range(n) if I >> u & 1] for I in M]
    # --- oracle: colour H (colours 0..4), v has colour 0; s_I (if selected) needs a colour 1..4 unseen on I
    orc = Cadical153(); nv = [0]
    def new():
        nv[0] += 1; return nv[0]
    c = [[new() for k in range(K)] for u in range(n)]
    for u in range(n):
        orc.add_clause(c[u])
        for k in range(K):
            for l in range(k + 1, K): orc.add_clause([-c[u][k], -c[u][l]])
    for u in range(n):
        for w in range(u + 1, n):
            if adj[u] >> w & 1:
                for k in range(K): orc.add_clause([-c[u][k], -c[w][k]])
    # symmetry breaking on the colours 1..4 (colour 0 is the colour of v): for an edge ab of H,
    # c(a) in {0,1}; c(b) in {0,1,2}; c(a)=0 -> c(b)=1.  Every colouring is equivalent to one of this form.
    ea = max(range(n), key=lambda u: bin(adj[u]).count('1'))
    if adj[ea]:
        eb = max((w for w in range(n) if adj[ea] >> w & 1), key=lambda u: bin(adj[u]).count('1'))
        orc.add_clause([c[ea][0], c[ea][1]]); orc.add_clause([c[eb][0], c[eb][1], c[eb][2]])
        orc.add_clause([-c[ea][0], c[eb][1]])
    sel = []
    for I in range(m):
        a = new(); sel.append(a); t = [new() for k in range(1, K)]
        orc.add_clause([-a] + t)
        for j, k in enumerate(range(1, K)):
            for u in members[I]: orc.add_clause([-t[j], -c[u][k]])
    # --- chooser
    y = list(range(1, m + 1))
    if native:
        from pysat.solvers import Minicard
        ch = Minicard(); ch.add_atmost(y, d)
    else:
        ch = Cadical153()
        card = CardEnc.atmost(lits=y, bound=d, top_id=m, encoding=EncType.seqcounter if enc is None else enc)
        for cl in card.clauses: ch.add_clause(cl)
    t0 = time.time(); it = 0
    while True:
        if time.time() - t0 > tmax: return ('TIMEOUT', it, m, None)
        if not ch.solve(): return ('UNSAT', it, m, None)
        model = ch.get_model(); chosen = [i for i in range(m) if model[i] > 0]
        if orc.solve(assumptions=[sel[i] for i in chosen]):
            om = orc.get_model()
            col = [next(k for k in range(K) if om[c[u][k] - 1] > 0) for u in range(n)]
            for x in range(K):
                need = set(range(K)) - {x}
                cl = [y[i] for i in range(m) if need <= {col[u] for u in members[i]}]
                ch.add_clause(cl); CLAUSES.append(cl); PAIRS.append((tuple(col), x))
            it += 1
            if verbose and it % 200 == 0: print('  it', it, 'time', round(time.time() - t0, 1), flush=True)
        else:
            return ('FOUND', it, m, [members[i] for i in chosen])

if __name__ == '__main__':
    lines = open(sys.argv[1]).read().split(); idx = int(sys.argv[2]); d = int(sys.argv[3])
    tmax = float(sys.argv[4]) if len(sys.argv) > 4 else 600
    t0 = time.time(); r = run(lines[idx], d, tmax)
    print('RESULT', sys.argv[1], idx, 'd=%d' % d, r[0], 'iters=%d' % r[1], 'mis=%d' % r[2], 'time=%.1f' % (time.time() - t0))
    if r[3]: print('SETS', r[3]); print('H', lines[idx])
