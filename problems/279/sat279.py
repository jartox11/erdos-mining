import sys,time
from pysat.solvers import Solver
from pysat.card import CardEnc
def primes(n): return [p for p in range(2,n+1) if all(p%q for q in range(2,int(p**.5)+1))]
def cnf(k,A,B):
    v={};cl=[];n=0
    for p in primes(B//k):
        occ=[r for r in sorted({m%p for m in range(max(A,k*p),B+1)})]
        for r in occ: n+=1;v[p,r]=n
        cl+=[[-v[p,a],-v[p,b]] for i,a in enumerate(occ) for b in occ[i+1:]]
    for m in range(A,B+1): cl.append([v[p,m%p] for p in primes(m//k)])
    return v,cl
def sat(k,A,B):
    v,cl=cnf(k,A,B)
    if any(not c for c in cl): return None
    with Solver('cadical195',bootstrap_with=cl) as s:
        if not s.solve(): return None
        M=set(x for x in s.get_model() if x>0); a={p:r for (p,r),x in v.items() if x in M}
    assert all(any(p in a and m%p==a[p] for p in primes(m//k)) for m in range(A,B+1))
    return a
if __name__=='__main__':
    k=int(sys.argv[1]);lim=float(sys.argv[2]);A=2*k;t0=time.time();B=A
    # G_k(A)=max B covered from A; staircase
    while time.time()-t0<lim:
        t=time.time();r=sat(k,A,B)
        if r is not None: B+=1
        else: print(k,'A',A,'maxB',B-1,'t%.1f'%(time.time()-t),flush=True);A+=1;B=max(B,A)
