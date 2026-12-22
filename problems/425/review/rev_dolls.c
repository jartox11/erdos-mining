/* Independent exact solver for F_3(n) (adversarial review).
   Strategy: "Russian dolls" over a fixed order of the elements, with a DYNAMIC CONFLICT GRAPH.
   A set with >=5 elements is valid iff it holds no ab=cd (4 distinct) and no abc=def (6 distinct).
   State: chosen set A, live candidates L, conf[y1] = { y2 : A+y1+y2 contains a relation using both }.
   conf is exact: every relation is detected when only two of its elements are missing, so
   taking x kills exactly L & conf[x]. Upper bound of a live suffix: greedy clique cover of conf,
   restarted wherever the doll value R(j) (= exact maximum inside order[j..]) is better.
   No normalisation of any kind (no lone multiple -> prime, no interchange of primes).
   Only primes > n/2 are set apart: they have one multiple <= n, so they are in no relation.
   usage: rev_dolls n order [maxsec]      order: 0 natural descending outer, 1 smooth outer,
                                               2 large prime factor outer, 3 relation degree outer,
                                               4 as 2 but ascending in block, 5 as 2 but the prime first in its block
   prints n, F, seconds, nodes, witness.  With maxsec exceeded prints TIMEOUT. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
typedef unsigned long long u64; typedef unsigned __int128 B;
#define MX 96
static int n,N,ord[MX],pos[MX+1],R[MX+1],target,best[MX],bestk,maxsec,to; static u64 nodes;
static int A[MX]; static double t0;
static struct { int k; unsigned char a[8],b[8]; } fac[MX*MX+1]; /* factor pairs a<b<=n, both non-free */
static double now(void){struct timespec t;clock_gettime(CLOCK_PROCESS_CPUTIME_ID,&t);return t.tv_sec+t.tv_nsec*1e-9;}
static inline int ctz(B x){u64 l=(u64)x;return l?__builtin_ctzll(l):64+__builtin_ctzll((u64)(x>>64));}
static inline int pop(B x){return __builtin_popcountll((u64)x)+__builtin_popcountll((u64)(x>>64));}
static inline unsigned gcd(unsigned a,unsigned b){int s=__builtin_ctz(a|b);a>>=__builtin_ctz(a);
  do{b>>=__builtin_ctz(b);if(a>b){unsigned t=a;a=b;b=t;}b-=a;}while(b);return a<<s;}
#define BIT(i) ((B)1<<(i))
static inline void edge(B*c,int y,int z){int i=pos[y],j=pos[z];if(i<0||j<0)return;c[i]|=BIT(j);c[j]|=BIT(i);}
static inline void ratio(B*c,unsigned p,unsigned q){ /* y1*p = y2*q */
  unsigned m=p>q?p:q,lim=(unsigned)n;
  if(m>lim){unsigned g=gcd(p,q);if(m>lim*g)return;p/=g;q/=g;m/=g;}
  else{unsigned g=gcd(p,q);p/=g;q/=g;m/=g;}
  if(p==q)abort();
  for(unsigned k=1;k*m<=lim;k++)edge(c,k*q,k*p);}
static inline void prodv(B*c,unsigned v){ if(v>(unsigned)(n*n))return;
  for(int i=0;i<fac[v].k;i++)edge(c,fac[v].a[i],fac[v].b[i]);}
/* add to c all pairs completing a relation with x and elements of A[0..k-1] */
static void update(B*c,int k,int x){
  for(int i=0;i<k;i++){ int a=A[i]; ratio(c,x,a); prodv(c,x*a); }
  for(int i=0;i<k;i++)for(int j=i+1;j<k;j++){ unsigned cd=A[i]*A[j], xcd=cd*x;
    for(int l=0;l<k;l++)if(l!=i&&l!=j){
      ratio(c,x*A[l],cd);
      if(xcd%A[l]==0)prodv(c,xcd/A[l]);
      if(l>j){unsigned e=cd*A[l];if(e%x==0)prodv(c,e/x);} } } }
static int rec(int k,B L,const B*conf){
  if(k>=target){bestk=k;memcpy(best,A,sizeof(int)*k);return 1;}
  if(to)return 0;
  if((++nodes&4095)==0&&maxsec&&now()-t0>maxsec){to=1;return 0;}
  if(k+pop(L)<target)return 0;
  /* bounds, from the innermost (largest position) outwards */
  int m=0,vs[MX],U[MX]; B cl[MX]; int nc=0,base=0; B T=L;
  while(T){int i=ctz(T);T&=T-1;vs[m++]=i;}
  for(int t=m-1;t>=0;t--){int v=vs[t],q;
    for(q=0;q<nc;q++)if((cl[q]&~conf[v])==0){cl[q]|=BIT(v);break;}
    if(q==nc)cl[nc++]=BIT(v);
    if(base+nc>=R[v]){base=R[v];nc=0;}
    U[t]=base+nc;}
  for(int t=0;t<m;t++){int v=vs[t];
    if(k+U[t]<target)return 0;
    L&=~BIT(v);
    B L2=L&~conf[v]; int x=ord[v];
    if(k+1+pop(L2)<target)continue;
    if(k+1<target){ B c2[MX]; memcpy(c2,conf,sizeof(B)*N); update(c2,k,x); A[k]=x; if(rec(k+1,L2,c2))return 1; }
    else {A[k]=x; if(rec(k+1,L2,conf))return 1;}
    if(to)return 0; }
  return 0;}
static int lpf(int x){int r=1;for(int p=2;p<=x;p++)while(x%p==0){r=p;x/=p;}return r;}
static double key[MX+1];
static int cmp(const void*a,const void*b){int x=*(int*)a,y=*(int*)b;return key[x]<key[y]?-1:key[x]>key[y]?1:y-x;}
int main(int c,char**v){n=atoi(v[1]);int o=atoi(v[2]);maxsec=c>3?atoi(v[3]):0;t0=now();int fr=0,fre[MX];
  if(n>95||n<5)return 2;
  static int deg[MX+1];
  if(o==3){ /* pair relations through each x */
    for(int a=1;a<=n;a++)for(int b=a+1;b<=n;b++)for(int d=a+1;d<b;d++){int q=a*b;if(q%d)continue;int e=q/d;if(e<=d||e>n)continue;deg[a]++;deg[b]++;deg[d]++;deg[e]++;}}
  for(int x=1;x<=n;x++){int p=lpf(x);pos[x]=-1;if(x>1&&2*p>n){fre[fr++]=x;continue;}ord[N++]=x;
    key[x]= o==0?-x: o==1? p*1000+x : o==2? -(p*1000.0)-x : o==4? -(p*1000.0)+x : o==5? -(p*1000.0)-(x==p?900:x) : -deg[x];}
  qsort(ord,N,sizeof(int),cmp);
  for(int i=0;i<N;i++)pos[ord[i]]=i;
  for(int a=1;a<=n;a++)for(int b=a+1;b<=n;b++)if(pos[a]>=0&&pos[b]>=0){int p=a*b,k=fac[p].k++;if(k>=8)abort();fac[p].a[k]=a;fac[p].b[k]=b;}
  static B zero[MX]; R[N]=0;
  for(int i=N-1;i>=0;i--){ R[i]=R[i+1]+1; /* not used at depth 0: v=i is forced */
    target=R[i+1]+1; A[0]=ord[i]; B L=0; for(int j=i+1;j<N;j++)L|=BIT(j);
    if(!rec(1,L,zero)) {R[i]=R[i+1];}
    if(to){printf("%d TIMEOUT doll %d/%d R=%d(+%d) nodes=%llu\n",n,i,N,R[i+1],fr,nodes);return 1;}
    if(getenv("VERB"))fprintf(stderr,"%d:%d R=%d %.1fs\n",i,ord[i],R[i],now()-t0); }
  printf("%d %d t=%.1f nodes=%llu order=%d A=",n,R[0]+fr,now()-t0,nodes,o);
  for(int i=0;i<bestk;i++)printf("%d ",best[i]);for(int i=0;i<fr;i++)printf("%d ",fre[i]);puts("");return 0;}
