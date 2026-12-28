# tools: "python g6.py cand FILE" turns CAND lines into graph6; "python g6.py er q" prints ER_q for prime q or q = 4, 8, 9; "edges" graph6 -> "u v" lines
import sys
def enc(n,E):
    S={(min(a,b),max(a,b)) for a,b in E}; h=chr(n+63) if n<63 else '~'+''.join(chr(((n>>s)&63)+63) for s in(12,6,0))
    b=[1 if (i,j) in S else 0 for j in range(1,n) for i in range(j)]; b+=[0]*(-len(b)%6)
    return h+''.join(chr(63+int(''.join(map(str,b[i:i+6])),2)) for i in range(0,len(b),6))
def dec(s):
    if s[0]=='~': n=((ord(s[1])-63)<<12)|((ord(s[2])-63)<<6)|(ord(s[3])-63); s=s[4:]
    else: n=ord(s[0])-63; s=s[1:]
    b=[(ord(c)-63)>>(5-i)&1 for c in s for i in range(6)]; k=0; E=[]
    for j in range(1,n):
        for i in range(j):
            if b[k]: E.append((i,j))
            k+=1
    return n,E
def er(q):
    p={4:2,8:2,9:3}.get(q,q); e={4:2,8:3,9:2}.get(q,1); red={4:[1,1],8:[1,1,0],9:[2,0]}.get(q,[])
    dg=lambda a:[a//p**i%p for i in range(e)]; un=lambda d:sum(x*p**i for i,x in enumerate(d))
    add=lambda a,b:un([(x+y)%p for x,y in zip(dg(a),dg(b))])
    def mul(a,b):
        r=[0]*(2*e-1)
        for i,x in enumerate(dg(a)):
            for j,y in enumerate(dg(b)): r[i+j]=(r[i+j]+x*y)%p
        for i in range(2*e-2,e-1,-1):
            for j in range(e): r[i-e+j]=(r[i-e+j]+r[i]*red[j])%p
        return un(r[:e])
    P=[(1,x,y) for x in range(q) for y in range(q)]+[(0,1,y) for y in range(q)]+[(0,0,1)]
    M=[[mul(a,b) for b in range(q)] for a in range(q)]
    d=lambda a,b:add(add(M[a[0]][b[0]],M[a[1]][b[1]]),M[a[2]][b[2]])
    return len(P),[(i,j) for j in range(len(P)) for i in range(j) if d(P[i],P[j])==0]
if __name__=='__main__':
    if sys.argv[1]=='er': print(enc(*er(int(sys.argv[2]))))
    elif sys.argv[1]=='edges':
        for a,b in dec(sys.stdin.readline().strip())[1]: print(a,b)
    else:
        for l in open(sys.argv[2]):
            if l.startswith('CAND'):
                w=l.split(); print(enc(int(w[2]),[tuple(map(int,x.split('-'))) for x in w[w.index('E')+1:]]))
