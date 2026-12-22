import sys,itertools
def out(name,n,gens): return f"{name} {n} {len(gens)} "+" ".join(str(s)+" "+" ".join(map(str,p)) for s,p in gens)
def blocks(cyc,sign):   # permutation with given cycle lengths
    p=[];o=0
    for c in cyc: p+= [o+(i+1)%c for i in range(c)]; o+=c
    return (sign,p)
L=[]
def cayley(name,els,mul,gens,copies=1,fix=0,signs=None):
    idx={e:i for i,e in enumerate(els)}; m=len(els); n=m*copies+fix; G=[]
    for k,g in enumerate(gens):
        p=[]
        for c in range(copies): p+=[c*m+idx[mul(g,e)] for e in els]
        p+=list(range(m*copies,n)); G.append(((signs[k] if signs else 1),p))
    L.append((n,out(name+f"x{copies}+{fix}",n,G)))
def semi(a,b,k): # Z_a : Z_b, y acts x->x^k
    if pow(k,b,a)!=1%a: return None
    els=[(i,j) for i in range(a) for j in range(b)]
    return els,(lambda g,h:((g[0]+pow(k,g[1],a)*h[0])%a,(g[1]+h[1])%b)),[(1%a,0),(0,1%b)]
lo,hi=int(sys.argv[1]),int(sys.argv[2])
for n in range(lo,hi+1):
    # self-complementary: cycles multiple of 4, up to one fixed point
    for f in (0,1):
        r=n-f
        if r%4==0:
            for c in range(4,r+1,4):
                if r%c==0 and r//c<=4: L.append((n,out(f"sc{c}^{r//c}+{f}",n,[blocks([c]*(r//c)+[1]*f,-1)])))
            for c in range(8,r,4):
                if 4<=r-c<c: L.append((n,out(f"sc{c},{r-c}+{f}",n,[blocks([c,r-c]+[1]*f,-1)])))
    for f in (0,1,2,3,4):
        r=n-f
        for copies in (1,2,3,4):
            if r%copies: continue
            m=r//copies
            for b in (1,2,3,4,5,6,8):
                if m%b: continue
                a=m//b
                if a<2 or a<b//2: continue
                for k in range(1,a):
                    if b==1 and k!=1: continue
                    if b>1 and k==1 and False: continue
                    g=semi(a,b,k)
                    if not g: continue
                    if copies*n*n/(2*m)<7: continue
                    if m<6: continue
                    if b==1: cayley(f"Z{a}",*g,copies,f)
                    else: 
                        cayley(f"Z{a}:{k}Z{b}",*g,copies,f)
                        if f<=1: cayley(f"Z{a}:{k}Z{b}s",*g,copies,f,signs=[1,-1]); cayley(f"Z{a}:{k}Z{b}t",*g,copies,f,signs=[-1,1])
L.sort(key=lambda t:-t[0])
for n,l in L: print(l)
