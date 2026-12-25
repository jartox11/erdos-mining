// Engine C for f(N): incremental per-candidate loss counters in byte arrays (no bitsets).
// usage: c819 N L parts part [K]   -> decides whether some A, |A|=isqrt(N), has overflow+collision loss <= L
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <atomic>
#include <algorithm>
#include <omp.h>
typedef unsigned char u8; typedef unsigned long long u64;
int N,H,X,m,L; int G[8][20]; int lowb[20][8]; bool ruler; // ruler: only collisions count, marks in [1,X]
std::atomic<bool> found; std::atomic<u64> nodes; int wit[20];
struct St{ alignas(32) u8 c[288]; alignas(32) u8 s[576]; };
static inline int add(St&t,int*a,int i,int y){ // insert y as mark i, return its loss
  int loss=0,fresh[20],nf=0;
  for(int j=1;j<=i;j++){int v=(j<i?a[j]:y)+y; if(t.s[v])loss++; else fresh[nf++]=v;}
  for(int q=0;q<nf;q++){int v=fresh[q]; t.s[v]=1; for(int j=1;j<i;j++){int x=v-a[j]; if(x>0&&x<288)t.c[x]++;} if(!(v&1))t.c[v/2]++;}
  for(int x=0;x<256;x++)t.c[x]+=t.s[x+y];
  a[i]=y; return loss;}
void rec(const St&t,int*a,int i,int bud,u64&n){ // choose mark i
  n++; if(found.load(std::memory_order_relaxed))return;
  if(i>m){
#pragma omp critical
    if(!found){found=true;std::copy(a+1,a+m+1,wit+1);} return;}
  int last=a[i-1]; u8 cand[256]; int k=0,far=0;
  for(int x=last+1;x<=X;x++) far+=t.c[x]<=bud;
  if(far<m-i+1)return;
  for(int x=last+1;x<=X;x++) if(t.c[x]<=bud && (x>H || x<=lowb[i][bud-t.c[x]])) cand[k++]=x;
  for(int q=0;q<k;q++){int x=cand[q]; int r=bud-t.c[x];
    if(i==m){a[i]=x;rec(t,a,i+1,r,n);return;}
    St u=t; int l=add(u,a,i,x); if(l!=t.c[x]){puts("INTERNAL ERROR");exit(3);}
    rec(u,a,i+1,r,n); if(found.load(std::memory_order_relaxed))return;}
}
bool solve(int parts,int part){found=false;nodes=0;St z;memset(&z,0,sizeof z);
  if(!ruler)for(int v=N+1;v<576;v++)z.s[v]=1;
  for(int x=0;x<256;x++)if(z.s[2*x])z.c[x]=1;
  for(int i=1;i<=m;i++)for(int b=0;b<=L;b++){int w=0;
    if(ruler)w=X-G[b][m-i+1]; else for(int t=0;t*(t+1)/2<=b&&m-t>=i;t++)w=std::max(w,H-G[b-t*(t+1)/2][m-t-i+1]);
    lowb[i][b]=w;}
  std::vector<std::pair<int,int>> p; for(int x=2;x<=X;x++)for(int y=x+1;y<=X;y++)p.push_back({x,y});
#pragma omp parallel for schedule(dynamic,1)
  for(size_t q=0;q<p.size();q++){ if(found||int(q%parts)!=part)continue; St t=z;int a[20];int b=L-add(t,a,1,1); if(b<0)continue;
    b-=add(t,a,2,p[q].first); if(b<0||(a[2]<=H&&a[2]>lowb[2][b]))continue;
    b-=add(t,a,3,p[q].second); if(b<0||(a[3]<=H&&a[3]>lowb[3][b]))continue;
    u64 n=0; rec(t,a,4,b,n); nodes+=n;}
  return found;}
int main(int c,char**v){int NN=atoi(v[1]),LL=atoi(v[2]),parts=atoi(v[3]),part=atoi(v[4]),K=c>5?atoi(v[5]):11;
  for(int d=0;d<8;d++)for(int k=0;k<20;k++)G[d][k]=k>0?k-1:0;
  FILE*f=fopen("gC.txt","r");int kk,dd,ss;static int kn[20][8];if(f){while(fscanf(f,"%d %d %d",&kk,&dd,&ss)==3)kn[kk][dd]=ss;fclose(f);}
  ruler=true;for(int k=4;k<=K;k++)for(int d=LL;d>=0;d--){int s=kn[k][d];m=k;L=d;
    if(!s){s=std::max(k-1,G[d][k-1]+1);if(d<LL)s=std::max(s,G[d+1][k]);
      for(;;s++){for(int q=0;q<=d;q++)G[q][k]=std::max(G[q][k],s);X=H=s+1;if(solve(1,0))break;}
      f=fopen("gC.txt","a");fprintf(f,"%d %d %d\n",k,d,s);fclose(f);}
    for(int q=0;q<=d;q++)G[q][k]=std::max(G[q][k],s);}
  for(int k=K+1;k<20;k++)for(int d=0;d<8;d++)G[d][k]=std::max(G[d][k],G[d][k-1]+1);
  ruler=false;N=NN;L=LL;m=0;while((m+1)*(m+1)<=N)m++;H=N/2;X=N-1;double t=omp_get_wtime();bool r=solve(parts,part);
  printf("C part %d/%d N=%d m=%d L=%d %s nodes=%llu %.1fs",part,parts,N,m,L,r?"SAT":"UNSAT",(u64)nodes,omp_get_wtime()-t);
  if(r){for(int i=1;i<=m;i++)printf(" %d",wit[i]);static bool S[600];int cnt=0;for(int i=1;i<=m;i++)for(int j=1;j<=m;j++){int w=wit[i]+wit[j];if(w<=N&&!S[w]){S[w]=1;cnt++;}}printf(" | sums=%d",cnt);}
  puts("");}
