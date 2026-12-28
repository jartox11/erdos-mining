#!/usr/bin/env python3
"""Erdos #159: quick check of the graphs in graphs/ (standard library only, a few seconds; no exhaustive search).
For each file mM_NN.g6: decode graph6, count vertices, check that no two vertices have two common neighbours (no 4-cycle),
and look for m-1 independent vertices. That alpha is not larger is the exhaustive part: check_a.cpp and check_b.cpp."""
import glob,os,random,re
here=os.path.dirname(os.path.abspath(__file__)); bad=0
def dec(s):
    v=[ord(c)-63 for c in s]
    if v[0]==63: n,v=(v[1]<<12)|(v[2]<<6)|v[3],v[4:]
    else: n,v=v[0],v[1:]
    bits=((x>>(5-i))&1 for x in v for i in range(6)); A=[set() for _ in range(n)]
    for j in range(1,n):
        for i in range(j):
            if next(bits): A[i].add(j); A[j].add(i)
    return n,A
def big_set(n,A,k,rnd):
    I=set(); cnt=[0]*n; tabu=[0]*n     # local search: add a free vertex, else swap one in for one out
    for t in range(1,400000):
        f=[v for v in range(n) if v not in I and cnt[v]==0]
        if not f:
            c=[v for v in range(n) if v not in I and cnt[v]==1 and tabu[v]<t] or [v for v in range(n) if v not in I]
            f=c
        v=rnd.choice(f)
        for w in A[v]&I:
            I.discard(w); tabu[w]=t+7+rnd.randrange(8)
            for x in A[w]: cnt[x]-=1
        I.add(v)
        for x in A[v]: cnt[x]+=1
        if len(I)>=k: return I
    return None
for f in sorted(glob.glob(os.path.join(here,'graphs','*.g6'))):
    m,N=map(int,re.findall(r'm(\d+)_N(\d+)',f)[0]); n,A=dec(open(f).read().strip())
    c4=any(len(A[i]&A[j])>1 for i in range(n) for j in range(i)); I=big_set(n,A,m-1,random.Random(1))
    ok=n==N and not c4 and I is not None and all(not(A[v]&I) for v in I); bad+=not ok
    print(f"m={m} N={n} edges={sum(map(len,A))//2} no_4_cycle={not c4} independent_set_of_{m-1}={'found' if I else 'not found'} {'ok' if ok else 'FAIL'}",flush=True)
raise SystemExit(bad)
