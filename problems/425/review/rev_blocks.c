/* Second independent solver for F_3(n): conflict graph + clique cover + dolls (see rev_dolls.c), plus
   two lemmas used only for primes p with p*p>n (all multiples are c*p with c<p):
   (L1) if exactly one multiple of p is in A it is in no relation: it counts 1 and is NOT put in the state;
        zero multiples is never better.  So a block is "lone" (+1) or has >=2 chosen multiples.
   (L2) primes with equal floor(n/p) can be exchanged: patterns forced non-increasing from the largest
        prime inwards, so after a lone block all equal inner blocks are lone.
   Core (elements whose primes all have p*p<=n): element-by-element dolls, no normalisation.
   usage: rev_blocks n [maxsec] */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
typedef unsigned long long u64; typedef unsigned __int128 B;
#define MX 112
static int n,N,ord[MX],pos[MX+1],R[MX+1],target,best[MX],bestk,maxsec,to; static u64 nodes;
static int A[MX],SEL[MX]; static double t0;
static struct { int k; unsigned char a[16],b[16]; } fac[MX*MX+1]; /* factor pairs a<b<=n, both non-free */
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

static int bound(B L,const B*conf,int*vs,int*U){
  int m=0,nc=0,base=0;B cl[MX],T=L; while(T){int i=ctz(T);T&=T-1;vs[m++]=i;}
  for(int t=m-1;t>=0;t--){int v=vs[t],q;
    for(q=0;q<nc;q++)if((cl[q]&~conf[v])==0){cl[q]|=BIT(v);break;}
    if(q==nc)cl[nc++]=BIT(v);
    if(base+nc>=R[v]){base=R[v];nc=0;}
    U[t]=base+nc;}
  return m;}
static int tick(void){ if((++nodes&4095)==0&&maxsec&&now()-t0>maxsec)to=1; return to;}
static int core(int k,int sz,B L,const B*conf){
  if(sz>=target){bestk=sz;memcpy(best,SEL,sizeof(int)*sz);return 1;}
  if(tick()||sz+pop(L)<target)return 0;
  int vs[MX],U[MX],m=bound(L,conf,vs,U);
  for(int t=0;t<m;t++){int v=vs[t]; if(sz+U[t]<target)return 0;
    L&=~BIT(v); B L2=L&~conf[v]; SEL[sz]=A[k]=ord[v];
    if(sz+1+pop(L2)<target)continue;
    if(sz+1<target){ if(sz+1+R[ctz(L2)]<target)continue;
      if(sz+2==target){ SEL[sz+1]=ord[ctz(L2)]; bestk=target;memcpy(best,SEL,sizeof(int)*bestk);return 1; }
      B c2[MX]; memcpy(c2,conf,sizeof(B)*N); update(c2,k,ord[v]); A[k]=ord[v];
      if(core(k+1,sz+1,L2,c2))return 1; }
    else if(core(k+1,sz+1,L2,conf))return 1;
    if(to)return 0; }
  return 0;}
static int nb,bp[MX],bst[MX+1]; static B bm[MX];
static int blk(int b,int k,int sz,B L,const B*conf,int msk,int cap);
static int nxt(int b,int k,int sz,B L,const B*conf,int msk){ /* open block b; msk = pattern of block b-1 */
  if(b==nb)return core(k,sz,L,conf);
  return blk(b,k,sz,L,conf,0,(b>0&&msk&&n/bp[b-1]==n/bp[b])?msk:1<<30);}
static int blk(int b,int k,int sz,B L,const B*conf,int msk,int cap){
  if(tick())return 0;
  int vs[MX],U[MX],m=bound(L,conf,vs,U),c=__builtin_popcount(msk);
  if(sz+(m?U[0]:0)<target)return 0;
  if(c==0){ SEL[sz]=bp[b]; if(nxt(b+1,k,sz+1,L&~bm[b],conf,1))return 1; if(cap==1)return 0; }
  else if(c>=2&&msk<=cap){ if(nxt(b+1,k,sz,L&~bm[b],conf,msk))return 1; }
  for(int t=0;t<m&&vs[t]<bst[b+1];t++){int v=vs[t]; if(to||sz+U[t]<target)return 0;
    L&=~BIT(v); B L2=L&~conf[v]; if(c==0&&!(L2&bm[b]))continue;
    B c2[MX]; memcpy(c2,conf,sizeof(B)*N); update(c2,k,ord[v]); A[k]=SEL[sz]=ord[v];
    if(blk(b,k+1,sz+1,L2,c2,msk|1<<(ord[v]/bp[b]-1),cap))return 1; }
  return 0;}
static int lpf(int x){int r=1;for(int p=2;p<=x;p++)while(x%p==0){r=p;x/=p;}return r;}
static int timeout(int i){printf("%d TIMEOUT pos %d/%d nodes=%llu t=%.0f\n",n,i,N,nodes,now()-t0);return 1;}
int main(int c,char**v){n=atoi(v[1]);maxsec=c>2?atoi(v[2]):0;t0=now(); if(n<5||n>110)return 2;
  int fr=0,fre[MX]; memset(pos,-1,sizeof pos);
  for(int p=n;p>=2;p--)if(lpf(p)==p){ if(2*p>n)fre[fr++]=p;
    else if(p*p>n){ bp[nb]=p;bst[nb]=N; for(int x=n/p;x>=1;x--){bm[nb]|=BIT(N);ord[N++]=x*p;} nb++; } 
    else { ord[N++]=p; for(int x=n/p;x>1;x--)if(lpf(x*p)==p)ord[N++]=x*p; } }
  bst[nb]= nb? bst[nb-1]+n/bp[nb-1] : 0; ord[N++]=1;
  for(int i=0;i<N;i++)pos[ord[i]]=i;
  if(N+fr!=n)abort();
  for(int a=1;a<=n;a++)for(int b=a+1;b<=n;b++)if(pos[a]>=0&&pos[b]>=0){int p=a*b,k=fac[p].k++;if(k>=16)abort();fac[p].a[k]=a;fac[p].b[k]=b;}
  static B zero[MX]; R[N]=0; B all=0;
  for(int i=N-1;i>=bst[nb];i--){ target=R[i+1]+1; A[0]=SEL[0]=ord[i]; R[i]=core(1,1,all,zero)?target:R[i+1]; all|=BIT(i); if(to)return timeout(i); }
  for(int b=nb-1;b>=0;b--){ int s=bst[b],e=bst[b+1]; all|=bm[b];
    for(int i=s;i<e;i++)R[i]=R[e]+e-i;
    for(target=R[e]+1;target<=R[e]+e-s;target++) if(!nxt(b,0,0,all,zero,0))break;
    if(to)return timeout(s);
    int g=target-1; for(int i=s;i<e;i++)if(R[i]>g)R[i]=g;
    if(getenv("VERB"))fprintf(stderr,"block %d R=%d %.1fs\n",bp[b],g,now()-t0); }
  printf("%d %d t=%.1f nodes=%llu A=",n,R[0]+fr,now()-t0,nodes);
  for(int i=0;i<bestk;i++)printf("%d ",best[i]);
  for(int i=0;i<fr;i++)printf("%d ",fre[i]);
  puts("");return 0;}
