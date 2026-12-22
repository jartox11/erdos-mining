/* Program 2.  Reads graphs H (graph6) on n = 2r+2 vertices and looks, straight from the definition, for disjoint
   r-sets A, B with no H-edge between them (a K_{r,r} in the complement).  Prints how many H have none.
   usage: geng -q n m:m | ./direct r */
#include <stdio.h>
#include <stdlib.h>
typedef unsigned long long u64;
static int n, r; static u64 nb[64];
static int go(int v, u64 A, u64 B, int a, int b){
  if(a==r && b==r) return 1;
  if(v==n || n-v < 2*r-a-b) return 0;
  if(a<r && !(nb[v]&B) && go(v+1,A|1ull<<v,B,a+1,b)) return 1;
  if(b<r && a>0 && !(nb[v]&A) && go(v+1,A,B|1ull<<v,a,b+1)) return 1;   /* a>0: A holds the first used vertex */
  return go(v+1,A,B,a,b);
}
int main(int c,char**w){ char s[512]; long tot=0,good=0; r=atoi(w[1]);
  while(fgets(s,512,stdin)){ if(s[0]=='>')continue; n=s[0]-63; if(n!=2*r+2)return 2;
    for(int i=0;i<n;i++)nb[i]=0;
    for(int j=1,k=0;j<n;j++)for(int i=0;i<j;i++,k++) if((s[1+k/6]-63)>>(5-k%6)&1){nb[i]|=1ull<<j;nb[j]|=1ull<<i;}
    tot++; if(!go(0,0,0,0,0)){ good++; if(good<=3) fprintf(stderr,"free: %s",s);} }
  printf("r=%d n=%d graphs=%ld K_rr-free complements=%ld\n",r,2*r+2,tot,good); return 0; }
