"""Erdos #1206.  a(N) = N - tau(N), donde tau(N) es el menor numero de bases que hay que quitar de {1..N}
para que no quede ninguna igualdad a^3 + b^3 = c^3 + d^3 con {a,b} != {c,d}  (minimo conjunto transversal
del hipergrafo de 'cuadruplas').   Este script calcula tau(N) con el resolvedor entero HiGHS (scipy.optimize.milp)
y guarda un testigo (conjunto transversal).  El resultado del resolvedor NO es un certificado: las cotas
inferiores de tau se certifican aparte (certify.py / check_cert.py).
Uso: python hitting.py N [N ...]   ->  data/tau_N.json"""
import sys, time, json, collections
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix
def quads(N):
    sums=collections.defaultdict(list)
    for a in range(1,N+1):
        a3=a**3
        for b in range(a,N+1): sums[a3+b**3].append((a,b))
    E=set()
    for L in sums.values():
        for i in range(len(L)):
            for j in range(i+1,len(L)): E.add(tuple(sorted(set(L[i])|set(L[j]))))
    return sorted(E)
if __name__=="__main__":
    for N in map(int,sys.argv[1:]):
        E=quads(N); V=sorted(set(x for e in E for x in e)); ix={v:i for i,v in enumerate(V)}
        A=lil_matrix((len(E),len(V)))
        for r,e in enumerate(E):
            for v in e: A[r,ix[v]]=1
        t=time.time()
        r=milp(np.ones(len(V)),constraints=LinearConstraint(A.tocsr(),1,np.inf),integrality=np.ones(len(V)),bounds=Bounds(0,1))
        H=sorted(V[i] for i in range(len(V)) if r.x[i]>0.5)
        assert all(any(v in H for v in e) for e in E)
        json.dump(dict(N=N,edges=len(E),tau=len(H),a=N-len(H),hitting_set=H,milp_status=int(r.status),seconds=round(time.time()-t,1)),open('data/tau_%d.json'%N,'w'))
        print(N,'edges',len(E),'tau',len(H),'a',N-len(H),'%.0fs'%(time.time()-t),flush=True)
