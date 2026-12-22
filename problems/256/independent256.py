"""Independent tree. Torus <-> Pluecker vector of V; node test via relation sum (1); merging by min of random linear hash over the group."""
import sys,time,itertools
from math import comb
from collections import Counter
import numpy as np
STAR={2:(1,2),3:(1,2,3),4:(1,3,4,7),5:(1,3,4,5,7)}
def M2(a):
    best=0
    t=np.linspace(0,.5,400001); f=lambda t:np.prod([4*np.sin(np.pi*x*t)**2 for x in a],axis=0)
    v=f(t); i=np.where((v[1:-1]>=v[:-2])&(v[1:-1]>=v[2:]))[0]+1
    best=v[-1]
    for c in t[i]:
        h=2e-6
        for _ in range(6):
            s=np.linspace(max(0,c-h),min(.5,c+h),201); w=f(s); c=s[w.argmax()]; best=max(best,w.max()); h/=30
    return best
def idet(A):
    if len(A)==0: return 1
    if len(A)==1: return A[0][0]
    return sum((-1)**j*A[0][j]*idet([r[:j]+r[j+1:] for r in A[1:]]) for j in range(len(A)) if A[0][j])
def bez(a,b):
    x0,y0,x1,y1=1,0,0,1
    while b: q=a//b; a,b,x0,x1,y0,y1=b,a-q*b,x1,x0-q*x1,y1,y0-q*y1
    return (a,x0,y0) if a>=0 else (-a,-x0,-y0)
def ker(w):
    """basis of w-perp by recursive Bezout; returns list of columns, and (g, c) with c.w=g"""
    if len(w)==1: 
        return ([[1]] if w[0]==0 else []), abs(w[0]), [0 if w[0]==0 else (1 if w[0]>0 else -1)]
    cols,g,c=ker(w[:-1]); cols=[x+[0] for x in cols]; z=w[-1]
    if g==0:
        if z==0: return cols+[[0]*(len(w)-1)+[1]],0,[0]*len(w)
        return cols,abs(z),[0]*(len(w)-1)+[1 if z>0 else -1]
    G,x,y=bez(g,z)
    cols.append([ci*(z//G) for ci in c]+[-(g//G)])
    return cols,G,[x*ci for ci in c]+[y]
def minors(V,d): return [idet([list(V[i]) for i in I]) for I in itertools.combinations(range(len(V)),d)]
rng=np.random.default_rng(256)
def group_hash(n,d):
    C=list(itertools.combinations(range(n),d)); ix={I:i for i,I in enumerate(C)}
    h=rng.integers(1,2**63,size=len(C),dtype=np.uint64)*np.uint64(2)+np.uint64(1)
    H=set()
    for s in itertools.permutations(range(n)):
        for e in itertools.product((1,-1),repeat=n):
            row=[0]*len(C)
            for i,I in enumerate(C):
                J=[s[x] for x in I]; sg=1
                for a in range(d):
                    sg*=e[I[a]]
                    for b in range(a): 
                        if J[b]>J[a]: sg=-sg
                row[ix[tuple(sorted(J))]]=sg*int(h[i])%2**64
            H.add(tuple(row)); H.add(tuple(-x%2**64 for x in row))
    return np.array(sorted(H),dtype=np.uint64).T
def canon(X,H):
    out=np.empty(len(X),dtype=np.uint64)
    for s in range(0,len(X),4000):
        Y=X[s:s+4000].astype(np.uint64); acc=np.zeros((len(Y),H.shape[1]),dtype=np.uint64)
        for j in range(H.shape[0]): acc+=Y[:,j,None]*H[None,j]
        out[s:s+4000]=acc.min(1)
    return out
def run(n):
    t0=time.time(); r=M2(STAR[n])+1.5e-12*1; print("n",n,"M2",repr(M2(STAR[n])),"M",r**.5,flush=True)
    boxes={}
    def box(K):
        if K not in boxes:
            m=np.array(list(itertools.product(range(-K,K+1),repeat=n)),dtype=np.int64); boxes[K]=m
        return boxes[K]
    def wt(k,K):
        m=box(K); tab=np.array([(-1)**abs(x)*comb(2*k,k+x) if abs(x)<=k else 0 for x in range(-K,K+1)],dtype=np.int64)
        return tab[m+K].prod(1)
    def choose(Vs):
        """least k for each V, using (1)"""
        ks=np.full(len(Vs),-1); gap=9e9; todo=np.arange(len(Vs)); R=1<<12
        V=np.array(Vs); assert abs(V).max()*n*8<R/2, abs(V).max()
        enc=(V*np.array([R**j for j in range(V.shape[2])])).sum(2).astype(float)
        k=0
        while len(todo):
            m=box(k+1).astype(float); w1=wt(k+1,k+1); w0=wt(k,k+1); keep=[]
            assert n*(k+1)<=31
            for s in range(0,len(todo),500):
                id=todo[s:s+500]; Z=(m@enc[id].T)==0
                hi=np.array([w1[Z[:,j]].sum() for j in range(len(id))]); lo=np.array([w0[Z[:,j]].sum() for j in range(len(id))])
                q=hi/lo; gap=min(gap,abs(q-r).min()); ok=q>r; ks[id[ok]]=k; keep.append(id[~ok])
            todo=np.concatenate(keep); k+=1
        return ks,gap
    level=[np.eye(n,dtype=np.int64)]
    for d in range(n,1,-1):
        ks,gap=choose(level); print(f" d={d} tori={len(level)} k={dict(sorted(Counter(ks.tolist()).items()))} min|ratio-r|={gap:.2e} t={time.time()-t0:.0f}",flush=True)
        H=group_hash(n,d-1) if d>2 else None; C=list(itertools.combinations(range(n),d-1)); reps={}; lines=[]
        for V,k in zip(level,ks):
            m=box(k+1); m=m[:len(m)//2]; W=m@V
            off=abs(W).max()+1; B=2*off+1; e=np.zeros(len(W),dtype=np.int64)
            for j in range(d): e=e*B+W[:,j]
            W=W[np.unique(e,return_index=True)[1]]; g=np.gcd.reduce(W,axis=1); W=W[g>0]//g[g>0][:,None]
            if d==2:
                A=np.abs(W[:,1:]*V[:,0]-W[:,:1]*V[:,1]); A=A[(A>0).all(1)]; A.sort(1); assert A.max()<1024
                e=np.zeros(len(A),dtype=np.int64)
                for j in range(n): e=e*1024+A[:,j]
                lines.append(np.unique(e)); 
                if len(lines)>3000: lines=[np.unique(np.concatenate(lines))]
                continue
            VL=V.tolist()
            F=np.array([[(-1)**(d-1+j)*idet([VL[i][:j]+VL[i][j+1:] for i in I]) for j in range(d)] for I in C],dtype=np.int64)
            X=W@F.T
            good=np.ones(len(X),bool)
            for i in range(n): good&=(X[:,[q for q,I in enumerate(C) if i in I]]!=0).any(1)
            X=X[good];W=W[good]; key=canon(X,H)
            u,ix=np.unique(key,return_index=True)
            for h,i in zip(u.tolist(),ix):
                if h not in reps:
                    cols,g,_=ker(W[i].tolist()); assert g==1 and len(cols)==d-1
                    Bm=np.array(cols).T; assert not (W[i]@Bm).any()
                    N=V@Bm; mi=minors(N.tolist(),d-1); assert mi==X[i].tolist() or mi==(-X[i]).tolist()
                    # shorten
                    ch=True
                    while ch:
                        ch=False
                        for a in range(d-1):
                            for b in range(d-1):
                                if a!=b:
                                    for s in (1,-1):
                                        while ((N[:,a]+s*N[:,b])**2).sum()<(N[:,a]**2).sum(): N[:,a]+=s*N[:,b]; ch=True
                    reps[h]=N
        level=list(reps.values())
    L=np.unique(np.concatenate(lines)); T=np.stack([(L>>(10*(n-1-j)))&1023 for j in range(n)],1)
    print(f" lines={len(T)} maxexp={T.max()} t={time.time()-t0:.0f}",flush=True)
    left=T; low=[]
    for N in (1009,2520,30030,720720):
        tab=4*np.sin(np.pi*np.arange(N)/N)**2; j=np.arange(N//2+1); nl=[]
        S=np.array([tab[(x*j)%N] for x in range(T.max()+1)]) if N<5000 else None
        for s in range(0,len(left),500 if N<5000 else 1):
            Q=left[s:s+500] if N<5000 else left[s:s+1]
            p=1.0
            for i in range(n): p=p*(S[Q[:,i]] if S is not None else np.array([tab[(x*j)%N] for x in Q[:,i]]))
            b=p.max(1); nl.append(Q[b<=r+1e-6]); low+=[(float(y),tuple(q.tolist())) for y,q in zip(b,Q) if y<r*1.03]
        left=np.concatenate(nl); print("  N",N,"left",len(left),flush=True)
        if len(left)<2: break
    print(" remaining",left.tolist(),"runner-ups",sorted((M2(q),q) for q in {q for _,q in low})[:4],f"t={time.time()-t0:.0f}",flush=True)
for n in map(int,sys.argv[1:]): run(n)
