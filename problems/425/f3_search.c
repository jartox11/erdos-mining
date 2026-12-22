/* F_r(n), r=3: largest A in {1..n} with all products of 3 distinct elements distinct
   (n>=5; equivalently no equal product of two disjoint pairs or two disjoint triples).
   Exact branch and bound, no SAT. Elements are grouped by largest prime factor.
   G[i] = optimum using only elements whose largest prime factor is among the first i primes;
   blocks are decided from the largest prime down and pruned with G[]. 
   Reductions: primes p<q with n/p==n/q and p*p>n are interchangeable; and for p with p*p>n, if exactly one or no multiple of p is used, use p itself. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef unsigned long long u64;
static int n,np,pr[64],bs[64],be[64],el[256],G[64];
static uint8_t *P2,*P3; static int A[128],na,best,bestA[128],target; static u64 nodes;
static int stop,top,mask[64];
static int add(int x){ /* add x if allowed */
  for(int i=0;i<na;i++) if(P2[x*A[i]]) return 0;
  for(int i=0;i<na;i++){int q=x*A[i];for(int j=0;j<i;j++) if(P3[q*A[j]]) return 0;}
  /* new products among themselves: x*a=x*b impossible; x*a*b=x*c*d iff a*b=c*d, excluded by P2 */
  for(int i=0;i<na;i++){int q=x*A[i];P2[q]=1;for(int j=0;j<i;j++)P3[q*A[j]]=1;}
  A[na++]=x;return 1;}
static void del(void){int x=A[--na];
  for(int i=0;i<na;i++){int q=x*A[i];P2[q]=0;for(int j=0;j<i;j++)P3[q*A[j]]=0;}}
static void block(int b);
static void rec(int b,int i,int cnt,int hasp,int m){ /* deciding element el[i] of block b */
  if(stop) return;
  int left=be[b]-i;
  if(na+left+(b?G[b-1]:0)<=best) return;
  nodes++;
  if(i==be[b]){
    int p=pr[b];
    if(p*p>n){ if(cnt==0) return; if(cnt==1&&!hasp) return;
      mask[b]=m; /* p<q with n/p==n/q are interchangeable: order their patterns */
      if(b+1<=top && n/pr[b+1]==n/p && m<mask[b+1]) return; }
    block(b-1); return; }
  if(add(el[i])){ rec(b,i+1,cnt+1,hasp|(el[i]==pr[b]),m|(pr[b]*pr[b]>n?1<<(el[i]/pr[b]):0)); del(); if(stop) return; }
  rec(b,i+1,cnt,hasp,m);
}
static void block(int b){
  if(b<0){ if(na>best){best=na;memcpy(bestA,A,sizeof(int)*na); if(best>=target) stop=1;} return; }
  if(na+G[b]<=best) return;
  rec(b,bs[b],0,0,0);
}
int main(int c,char**v){
  int lo=atoi(v[1]),hi=atoi(v[2]),st=c>3?atoi(v[3]):1;
  P2=calloc(300*300,1);P3=calloc(300*300*300,1);
  for(n=lo;n<=hi;n+=st){
    np=0;int k=0;
    /* block 0 = {1} together with powers of 2 */
    for(int q=2;q<=n;q++){int o=1;for(int d=2;d*d<=q;d++)if(q%d==0)o=0;if(o)pr[np++]=q;}
    for(int b=0;b<np;b++){bs[b]=k;
      for(int x=1;x<=n;x++){int m=x,l=1;for(int d=2;d<=m;d++)while(m%d==0){l=d;m/=d;}
        if(l==pr[b]||(b==0&&x==1))el[k++]=x;}
      be[b]=k;}
    nodes=0;
    for(int b=0;b<np;b++){ top=b;
      best=b?G[b-1]:0;            /* G[b]>=G[b-1] */
      target=best+(be[b]-bs[b]);  /* trivial upper bound */
      G[b]=target; na=0;stop=0;
      /* bound inside the search uses G[b-1] only through rec */
      rec(b,bs[b],0,0,0); G[b]=best; }
    printf("%d %d %d %llu |",n,G[np-1],G[np-1]-np,nodes);
    for(int i=0;i<best;i++)printf(" %d",bestA[i]);printf("\n");fflush(stdout);
  }
}
