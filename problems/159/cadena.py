# Erdos #159: chained search. Keeps, for every m, C4-free graphs with alpha <= m-1; takes one, adds random edges that close no 4-cycle,
# and asks sub159 for a subgraph with alpha one or two smaller. Every kept graph has passed checker A; records also pass checker B.
# usage: python cadena.py STORE BINDIR SECONDS_PER_TRY WORKER_SEED TOTAL_SECONDS      (several workers can share STORE)
import sys,os,random,subprocess,time,glob
import g6
ST,BIN,TL,SEED,TOT=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5])
X='.exe' if os.name=='nt' else ''
REC={19:78,20:82,21:88,22:91,23:94,24:97,25:104,26:111,27:117,28:125,29:132,30:135}  # vertices in J. Beltran's table (R >= N+1)
REC.update({11:39,12:43,13:48,14:52,15:56,16:63,17:66,18:73})
TG=[int(x) for x in os.environ.get('TARGET','').split(',') if x]
random.seed(SEED); os.makedirs(ST,exist_ok=True); tmp=f'{ST}/tmp_{SEED}'
def load():
    L={}
    for f in glob.glob(f'{ST}/m*.g6'):
        m=int(os.path.basename(f)[1:-3])
        for l in open(f):
            l=l.strip()
            if l: L.setdefault(m,{}).setdefault(g6.dec(l)[0],set()).add(l)
    return L
def augment(n,E):
    A=[set() for _ in range(n)]
    for a,b in E: A[a].add(b);A[b].add(a)
    P=[(i,j) for j in range(n) for i in range(j) if j not in A[i]]; random.shuffle(P); k=0
    for a,b in P:
        if any((A[w]&A[b])-{a} for w in A[a]): continue
        A[a].add(b);A[b].add(a)
        k+=1
    return [(i,j) for i in range(n) for j in A[i] if i<j],k
def chk(x,s):
    o=subprocess.run([f'{BIN}/check_{x}{X}'],input=s+'\n',capture_output=True,text=True,timeout=900).stdout.split()
    return int(o[2]),int(o[6]),int(o[8])
t0=time.time()
while time.time()-t0<TOT:
    L=load(); best={m:max(d) for m,d in L.items()}
    ms=[m for m in L if m>=(19 if random.random()<.9 else 13)]; m0=random.choice(ms); dm=random.choice([1,1,1,2,2,3])
    edge=random.random()<float(os.environ.get('EDGE','0')) # edge moves: a kept graph plus one new vertex, same m
    if TG: # only the rows named in TARGET, as goal m (or as the row that gains a vertex)
        m0=random.choice(TG)+(0 if edge else dm)
        if m0 not in L: continue
    ns=sorted(L[m0],reverse=True); n0=ns[0] if len(ns)==1 or random.random()<.7 else random.choice(ns[:3])
    s=random.choice(sorted(L[m0][n0])); n,E=g6.dec(s); add=0
    if random.random()<.8: E,add=augment(n,E)
    m=m0-dm
    if m<12: continue
    cur=max(best.get(m,0),REC.get(m,0)); have=len(L.get(m,{}).get(cur,()))
    N=cur if (have<6 and random.random()<.6) else cur+1
    if random.random()<.15: N=cur-1
    if edge:
        if m0 not in REC or max(ns)<REC[m0]-1: continue
        m,N=m0,n+1
        if n<max(ns) and random.random()<.7: continue
    elif N>=n:
        if m0-m!=1: continue
        N=n-1
        if N<cur: continue
    open(tmp,'w').write(''.join(f'{a} {b}\n' for a,b in E))
    if edge: o=subprocess.run([f'{BIN}/edge{X}',str(N),str(m),'1','4096','1000000000',str(random.randrange(10**9)),random.choice(['15','25','40']),tmp],capture_output=True,text=True,env=dict(os.environ,TL=str(TL))).stdout
    else: o=subprocess.run([f'{BIN}/sub{X}',tmp,str(n),str(N),str(m),os.environ.get('CH','1'),str(random.randrange(10**9))],capture_output=True,text=True,env=dict(os.environ,TL=str(TL))).stdout
    ok=0
    for l in o.splitlines():
        if not l.startswith('CAND'): continue
        w=l.split(); e=[tuple(map(int,z.split('-'))) for z in w[w.index('E')+1:]]; e,_=augment(N,e); c=g6.enc(N,e)
        q=chk('a',c)
        if q[0]==N and q[1]==1 and q[2]<=m-1:
            ok=1; mm=q[2]+1; r=N>REC.get(mm,999) and N>best.get(mm,0)
            if r:
                b=chk('b',c); 
                with open(f'{ST}/records.txt','a') as f: f.write(f'{time.strftime("%F %T")} m {mm} N {N} -> R(C4,K{mm}) >= {N+1} A alpha {q[2]} B alpha {b[2]} c4free {q[1]}{b[1]} from m0 {m0} n0 {n} {c}\n')
            with open(f'{ST}/m{mm}.g6','a') as f: f.write(c+'\n')
    with open(f'{ST}/log_{SEED}.txt','a') as f: f.write(f'{time.strftime("%F %T")} m0 {m0} n0 {n} add {add} -> m {m} N {N} ok {ok}{" edge" if edge else ""}\n')
