# cross-ratio in Z[sqrt-3]: z=u+v*s, s^2=-3. concyclic/collinear iff cross ratio real
from itertools import combinations
P=[(-5,3),(-4,0),(-1,5),(-5,5),(0,2),(2,6),(2,4),(-2,4),(3,3)]
T=[[12,28,52,64,76],[28,52,76,84,144],[4,12,16,28,84],[12,16,52,76],[12,16,28,52],[12,28,52,76,144],[4,12,16,52,84],[4,12,16,28,52],[4,12,28,64,76]]
mul=lambda a,b:(a[0]*b[0]-3*a[1]*b[1],a[0]*b[1]+a[1]*b[0])
sub=lambda a,b:(a[0]-b[0],a[1]-b[1]); con=lambda a:(a[0],-a[1])
for p,t in zip(P,T):
    d=sorted({mul(sub(p,q),con(sub(p,q)))[0] for q in P if q!=p}); print(p,d,d==t,len(d))
bad=[q for q in combinations(P,4) if mul(mul(sub(q[0],q[2]),sub(q[1],q[3])),con(mul(sub(q[0],q[3]),sub(q[1],q[2]))))[1]==0]
col=[q for q in combinations(P,3) if mul(sub(q[1],q[0]),con(sub(q[2],q[0])))[1]==0]
print(len(set(P)),"concyclic",bad,"collinear",col, "parity",[(u+v)%2 for u,v in P])
# control: square-lattice-like rectangle & collinear must be detected
f=lambda q:mul(mul(sub(q[0],q[2]),sub(q[1],q[3])),con(mul(sub(q[0],q[3]),sub(q[1],q[2]))))[1]==0
print("controls",f([(0,0),(2,0),(2,1),(0,1)]),f([(0,0),(1,0),(2,0),(5,0)]),f([(0,0),(2,0),(2,1),(0,2)]))
