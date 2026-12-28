#!/usr/bin/env python3
"""Exact check of runs of p-smooth integers around p^2 (Erdos #382).
Usage: python3 verify382.py cand.txt [WMIN]   or   python3 verify382.py --p P
For each candidate p: factor p^2+j completely (Miller-Rabin deterministic below 3.3e24 + Pollard-Brent),
find the exact maximal p-smooth run [p^2-L, p^2+R], and certify that the two neighbours have a prime > p."""
import sys, math, random
def is_prime(n):
    if n<2: return False
    sp=[2,3,5,7,11,13,17,19,23,29,31,37,41]
    for p in sp:
        if n%p==0: return n==p
    d=n-1; s=0
    while d%2==0: d//=2; s+=1
    for a in sp:   # deterministic for n < 3.3e24
        x=pow(a,d,n)
        if x==1 or x==n-1: continue
        for _ in range(s-1):
            x=x*x%n
            if x==n-1: break
        else: return False
    return True
def brent(n):
    if n%2==0: return 2
    while True:
        y=random.randrange(1,n); c=random.randrange(1,n); m=128; g=r=q=1
        while g==1:
            x=y
            for _ in range(r): y=(y*y+c)%n
            k=0
            while k<r and g==1:
                ys=y
                for _ in range(min(m,r-k)):
                    y=(y*y+c)%n; q=q*abs(x-y)%n
                g=math.gcd(q,n); k+=m
            r*=2
        if g==n:
            g=1
            while g==1:
                ys=(ys*ys+c)%n; g=math.gcd(abs(x-ys),n)
        if g!=n: return g
def factor(n,out=None):
    if out is None: out={}
    for p in range(2,1000):
        while n%p==0: out[p]=out.get(p,0)+1; n//=p
    st=[n] if n>1 else []
    while st:
        m=st.pop()
        if m==1: continue
        if is_prime(m): out[m]=out.get(m,0)+1; continue
        d=brent(m); st+= [d,m//d]
    return out
def run(p,J=40):
    assert is_prime(p)
    sm=lambda j: max(factor(p*p+j))<=p
    L=0
    while L<J and sm(-(L+1)): L+=1
    R=0
    while R<J and sm(R+1): R+=1
    return L,R
if __name__=="__main__":
    if sys.argv[1]=="--p":
        p=int(sys.argv[2]); L,R=run(p); print(p,L,R,L+R); sys.exit()
    wmin=int(sys.argv[2]) if len(sys.argv)>2 else 0
    for line in open(sys.argv[1]):
        if line.startswith('#') or not line.strip(): continue
        f=line.split(); p=int(f[0]); w=int(f[3])
        if w<wmin: continue
        L,R=run(p); ok=(L==int(f[1]) and R==int(f[2]))
        print(p,f[1],f[2],w,'->',L,R,L+R,'OK' if ok else ('amb-drop' if 'amb' in line else 'MISMATCH'))
