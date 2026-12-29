# rho_n of classical dense constructions: every rotation, multiplier and mirror image
from math import gcd
from fractions import Fraction as F
import sys
lens={}; best={}
def primes(a,b): return [p for p in range(a,b) if p>1 and all(p%q for q in range(2,int(p**.5)+1))]
def root(p):
    for g in range(2,p):
        x=1;o=0
        while 1:
            x=x*g%p;o+=1
            if x==1:break
        if o==p-1:return g
    return 1
def bose(p): # {a: theta^a - theta in F_p}, mod p^2-1, q marks
    for c1 in range(p):
        for c0 in range(1,p):
            # theta^2 = c1 theta + c0
            x=(0,1);o=1;M=p*p-1;S=[1]
            while x!=(1,0):
                x=((x[1]*c0)%p,(x[0]+x[1]*c1)%p);o+=1
                if x[1]==1 and o<=M:S.append(o)
                if o>M:break
            if o==M:return sorted(S),M
def singer(p):
    M=p*p+p+1
    for c2 in range(p):
        for c1 in range(p):
            for c0 in range(1,p):
                x=(0,1,0);o=1;S=[0,1]
                while o<=p**3 and x!=(1,0,0):
                    x=((x[2]*c0)%p,(x[0]+x[2]*c1)%p,(x[1]+x[2]*c2)%p);o+=1
                    if x[2]==0 and o<M:S.append(o)
                if o==p**3-1:return sorted(set(S)),M
def ruzsa(p):
    g=root(p);M=p*(p-1);return sorted((p*i*(p-1)*0+ (p*i+(p-1)*pow(g,i,p)*(p-1)*0+0) )%M for i in range(0)) or sorted(((p*i)%M*1+ (p-1)*pow(g,i,p)*1)%M for i in range(1,p)),M
def use(S,M,nm):
    d=set()
    for a in S:
        for b in S:
            if a!=b:
                z=(a-b)%M
                if z in d: print("not modular Golomb",nm);return
                d.add(z)
    m=len(S)
    for u in range(1,M):
        if gcd(u,M)>1:continue
        T=sorted(x*u%M for x in S);E=T+[x+M for x in T]
        for i in range(m):
            r=0.0
            b0=E[i]
            for k in range(1,m):
                b=E[i+k]-b0
                if k not in lens or b<lens[k]:lens[k]=b
                v=b/(k*k)
                if v>r:r=v
                if r>=4 and k<30:   # still need lengths; continue only for lens on small moduli
                    pass
                if k not in best or r<best[k][0]:best[k]=(r,nm,u,i)
for p in primes(29,68):
    for f,nm in((bose,'Bose'),(singer,'Singer'),(ruzsa,'Ruzsa')):
        S,M=f(p);use(S,M,f"{nm}{p}")
ours={}
for l in open(sys.argv[1]):
    v=list(map(int,l.split()));ours[v[0]]=(v[1]/v[2],v[-1])
print("n | shortest classical length, /n^2 | best rho among classical | ours rho, our last mark")
for n in(38,40,44,47,50,55,60):print(n,lens[n],round(lens[n]/n/n,3),'|',round(best[n][0],3),best[n][1],'|',round(ours[n][0],3),ours[n][1])
# greedy Mian-Chowla
b=[0];D=set();x=0
while len(b)<61:
    x+=1;N=[x-y for y in b]
    if not D.intersection(N):D.update(N);b.append(x)
for n in(38,44,50,60):print("greedy",n,round(max(b[k]/k/k for k in range(1,n+1)),3))
