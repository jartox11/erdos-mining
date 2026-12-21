"""Comprobaciones independientes para #1013 (codificador y decodificador propios).
  python revision_independiente_1013.py lista          -> las 80 graficas: sin triangulos, chi = 5, no isomorfas
  python revision_independiente_1013.py cov [d]        -> para cada grafica NN: CNF propia 'd conjuntos independientes
                                                          maximales cubren los pares de cert22/pairs_NN.txt' (d=19: UNSAT)
  python revision_independiente_1013.py g43            -> G43: 43 vertices, sin triangulos, no 5-coloreable, 6-coloreable
Requiere python-sat solo para resolver; las pruebas DRAT se escriben en el directorio dado por REV_OUT."""
import sys, os, itertools, collections
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
OUT=os.environ.get('REV_OUT','.')
def g6(s):
    s=s.strip(); n=ord(s[0])-63; assert n<63
    bits=''.join(format(ord(c)-63,'06b') for c in s[1:])
    adj=[0]*n; k=0
    for j in range(1,n):
        for i in range(j):
            if bits[k]=='1': adj[i]|=1<<j; adj[j]|=1<<i
            k+=1
    return n,adj
def triangulos(n,adj):
    return any(adj[u]&adj[v] for u in range(n) for v in range(u+1,n) if adj[u]>>v&1)
def coloreable(n,adj,k,proof=None,want_model=False):
    var=lambda v,c: v*k+c+1
    cl=[[var(v,c) for c in range(k)] for v in range(n)]
    for u in range(n):
        for v in range(u+1,n):
            if adj[u]>>v&1:
                for c in range(k): cl.append([-var(u,c),-var(v,c)])
    # ruptura de simetria: una arista con colores 0 y 1 (no pierde generalidad si k >= 2)
    u=next(u for u in range(n) if adj[u]); v=(adj[u]&-adj[u]).bit_length()-1
    cl+= [[var(u,0)],[var(v,1)]]
    s=Solver(name='cadical153',bootstrap_with=cl,with_proof=proof is not None)
    r=s.solve()
    if proof is not None and not r:
        open(proof+'.cnf','w').write('p cnf %d %d\n'%(n*k,len(cl))+''.join(' '.join(map(str,c))+' 0\n' for c in cl))
        open(proof+'.drat','w').write('\n'.join(s.get_proof())+'\n')
    if r and want_model:
        m=set(l for l in s.get_model() if l>0); return [next(c for c in range(k) if var(v,c) in m) for v in range(n)]
    return r
def mis(n,adj):
    """conjuntos independientes maximales: Bron-Kerbosch sobre el complemento"""
    full=(1<<n)-1; nonadj=[full&~adj[v]&~(1<<v) for v in range(n)]; out=[]
    def bk(R,P,X):
        if not P and not X: out.append(R); return
        piv=max((v for v in range(n) if (P|X)>>v&1),key=lambda v: bin(P&nonadj[v]).count('1'))
        cand=P&~nonadj[piv]
        while cand:
            v=(cand&-cand).bit_length()-1; b=1<<v
            bk(R|b,P&nonadj[v],X&nonadj[v]); P&=~b; X|=b; cand&=~b
    bk(0,full,0); return out
def invariante(n,adj):
    deg=[bin(a).count('1') for a in adj]
    return (tuple(sorted(deg)), tuple(sorted(tuple(sorted(deg[u] for u in range(n) if adj[v]>>u&1)) for v in range(n))),
            tuple(sorted(bin(adj[u]&adj[v]).count('1') for u in range(n) for v in range(u+1,n))))
def isomorfas(n,a,b):
    da=[bin(x).count('1') for x in a]; db=[bin(x).count('1') for x in b]
    order=sorted(range(n),key=lambda v:-da[v]); img={}; used=set()
    def rec(i):
        if i==n: return True
        v=order[i]
        for w in range(n):
            if w in used or db[w]!=da[v]: continue
            if all(((a[v]>>u)&1)==((b[w]>>img[u])&1) for u in order[:i]):
                img[v]=w; used.add(w)
                if rec(i+1): return True
                del img[v]; used.discard(w)
        return False
    return rec(0)
LISTA=[l.strip() for l in open('data/tf_graphs_22v_5chrom.g6') if l.strip()]
def lista():
    G=[g6(s) for s in LISTA]; assert len(G)==80
    for i,(n,adj) in enumerate(G):
        assert n==22 and not triangulos(n,adj), i
        assert coloreable(n,adj,5) and not coloreable(n,adj,4), i
    inv=collections.defaultdict(list)
    for i,(n,adj) in enumerate(G): inv[invariante(n,adj)].append(i)
    pares=0
    for L in inv.values():
        for i,j in itertools.combinations(L,2):
            pares+=1; assert not isomorfas(22,G[i][1],G[j][1]), (i,j)
    print('80 graficas de 22 vertices: sin triangulos, 4-coloreable = no, 5-coloreable = si; clases de invariante: %d; pares con el mismo invariante comprobados no isomorfos: %d'%(len(inv),pares))
    print('aristas: min %d (graficas %s)'%(min(sum(bin(a).count('1') for a in adj)//2 for n,adj in G),[i for i,(n,adj) in enumerate(G) if sum(bin(a).count('1') for a in adj)//2==69]))
def cov(d,solver='cadical153',which=None):
    res=[]
    for NN in (which if which is not None else range(80)):
        n,adj=g6(LISTA[NN]); I=mis(n,adj)
        for S in I:   # independiente y maximal
            vs=[v for v in range(n) if S>>v&1]
            assert all(not (adj[v]&S) for v in vs) and all((S>>v&1) or (adj[v]&S) for v in range(n))
        assert len(set(I))==len(I)
        cl=[]; npairs=0
        for line in open('cert22/pairs_%02d.txt'%NN):
            if not line.strip(): continue
            c,x=line.split(); x=int(x); c=[int(ch) for ch in c]; assert len(c)==n and all(0<=k<5 for k in c) and 0<=x<5
            assert all(c[u]!=c[v] for u in range(n) for v in range(u+1,n) if adj[u]>>v&1), 'coloracion impropia'
            need=set(range(5))-{x}
            cl.append([i+1 for i,S in enumerate(I) if need<= {c[v] for v in range(n) if S>>v&1}]); npairs+=1
        card=CardEnc.atmost(lits=list(range(1,len(I)+1)),bound=d,top_id=len(I),encoding=EncType.totalizer)
        allc=cl+card.clauses
        s=Solver(name=solver,bootstrap_with=allc,with_proof=(d==19 and solver=='cadical153'))
        r=s.solve()
        if d==19 and solver=='cadical153' and not r:
            nv=max(abs(l) for c in allc for l in c)
            open(os.path.join(OUT,'rev_cov_%02d.cnf'%NN),'w').write('p cnf %d %d\n'%(nv,len(allc))+''.join(' '.join(map(str,c))+' 0\n' for c in allc))
            open(os.path.join(OUT,'rev_cov_%02d.drat'%NN),'w').write('\n'.join(s.get_proof())+'\n')
        res.append((NN,len(I),npairs,r)); print('NN=%02d  MIS=%d  pares=%d  <=%d conjuntos: %s'%(NN,len(I),npairs,d,'SAT' if r else 'UNSAT'),flush=True)
    print('d=%d (%s): UNSAT en %d de %d; MIS entre %d y %d; pares entre %d y %d'%(d,solver,sum(1 for r in res if not r[3]),len(res),min(r[1] for r in res),max(r[1] for r in res),min(r[2] for r in res),max(r[2] for r in res)))
def g43():
    n,adj=g6(open('G43.g6').read()); E=sum(bin(a).count('1') for a in adj)//2
    deg=[bin(a).count('1') for a in adj]
    print('G43: vertices',n,'aristas',E,'triangulos:',triangulos(n,adj),'grado del ultimo vertice:',deg[-1])
    v=n-1; resto=[u for u in range(n) if u!=v and not adj[v]>>u&1]
    sub=[sum(1<<i for i,w in enumerate(resto) if adj[u]>>w&1) for u in resto]
    print('G43 - N[v]: %d vertices; igual (etiquetado) a la grafica 44: %s; isomorfa a la 44: %s'%(len(resto),sub==g6(LISTA[44])[1],isomorfas(22,sub,g6(LISTA[44])[1])))
    print('  isomorfa a alguna otra de la lista:',[i for i in range(80) if i!=44 and invariante(22,sub)==invariante(22,g6(LISTA[i])[1]) and isomorfas(22,sub,g6(LISTA[i])[1])])
    r5=coloreable(n,adj,5,proof=os.path.join(OUT,'rev_G43_5col')); c6=coloreable(n,adj,6,want_model=True)
    ok6=bool(c6) and all(c6[u]!=c6[w] for u in range(n) for w in range(u+1,n) if adj[u]>>w&1)
    print('5-coloreable (CaDiCaL, codificacion propia):',r5,'; 6-coloracion encontrada y comprobada:',ok6)
    for nm in ('glucose4','minisat22','maplechrono'):
        var=lambda v,c: v*5+c+1
        cl=[[var(v,c) for c in range(5)] for v in range(n)]+[[-var(u,c),-var(w,c)] for u in range(n) for w in range(u+1,n) if adj[u]>>w&1 for c in range(5)]
        print('  sin ruptura de simetria,',nm,':',Solver(name=nm,bootstrap_with=cl).solve())
if __name__=="__main__":
    m=sys.argv[1]
    if m=='lista': lista()
    elif m=='cov': cov(int(sys.argv[2]) if len(sys.argv)>2 else 19, sys.argv[3] if len(sys.argv)>3 else 'cadical153')
    else: g43()
