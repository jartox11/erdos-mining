// Engine B for f(N): bit-sliced candidate sieve. x is a candidate for mark i with loss
// c(x) = #{a in A : x+a in S or x+a>N} + [2x in S or 2x>N], computed for all x at once.
#include <bits/stdc++.h>
#include <omp.h>
#include <immintrin.h>
using namespace std; typedef unsigned long long u64; typedef __m256i V;
const int DX=8; static int g[DX][20];
static V pre[257]; // bits 0..k
static V mkpre(int k){alignas(32) u64 w[4]={0,0,0,0};for(int i=0;i<=k&&i<256;i++)w[i>>6]|=1ull<<(i&63);return _mm256_load_si256((V*)w);}
static inline u64 even(u64 v){return _pext_u64(v,0x5555555555555555ull);}
struct Srch{int m,L,H,X;bool okp(int i,int x,int b){return x<=ub[i][b]||(x>H&&x<=X);}int ub[20][DX];bool sat=false;int wit[20];atomic<u64> nodes{0};atomic<bool> found{false};
 // S: 9 words, words>=N+1 set to one when truncated
 void dfs(int i,int last,int bud,int*a,const u64*S,u64&n){
  n++;
  if(i>m){
#pragma omp critical
   if(!found){found=true;copy(a+1,a+m+1,wit+1);}return;}
  V c0,c1=_mm256_setzero_si256(),c2=c1,sat=c1; // saturating counter
  c0=_mm256_set_epi64x(0,0,0,0);
  alignas(32) u64 d[4]={even(S[0])|even(S[1])<<32,even(S[2])|even(S[3])<<32,even(S[4])|even(S[5])<<32,even(S[6])|even(S[7])<<32};
  c0=_mm256_load_si256((V*)d);
  for(int j=1;j<i;j++){int q=a[j]>>6,b=a[j]&63;V x=_mm256_or_si256(_mm256_srl_epi64(_mm256_loadu_si256((V*)(S+q)),_mm_cvtsi32_si128(b)),_mm256_sll_epi64(_mm256_loadu_si256((V*)(S+q+1)),_mm_cvtsi32_si128(64-b)));
   V t=_mm256_and_si256(c0,x);c0=_mm256_xor_si256(c0,x);V u=_mm256_and_si256(c1,t);c1=_mm256_xor_si256(c1,t);sat=_mm256_or_si256(sat,_mm256_and_si256(c2,u));c2=_mm256_xor_si256(c2,u);}
  V lo=pre[last];alignas(32) u64 lev[DX][4];V any=_mm256_setzero_si256(),all=any;const V top=pre[X],over=_mm256_andnot_si256(pre[H],pre[X]);
  for(int k=0;k<=bud;k++){int h=ub[i][bud-k];V e=_mm256_andnot_si256(lo,top);
   e=k&1?_mm256_and_si256(e,c0):_mm256_andnot_si256(c0,e);e=k&2?_mm256_and_si256(e,c1):_mm256_andnot_si256(c1,e);e=k&4?_mm256_and_si256(e,c2):_mm256_andnot_si256(c2,e);e=_mm256_andnot_si256(sat,e);all=_mm256_or_si256(all,e);e=_mm256_and_si256(e,h<0?over:_mm256_or_si256(over,pre[h]));
   _mm256_store_si256((V*)lev[k],e);any=_mm256_or_si256(any,e);}
  alignas(32) u64 A[4];_mm256_store_si256((V*)A,all);
  int tot=0;for(int k=0;k<4;k++)tot+=__builtin_popcountll(A[k]);_mm256_store_si256((V*)A,any); // all: candidates usable by any later mark
  if(tot<m-i+1)return;
  for(int w=0;w<4;w++)while(A[w]){int b=__builtin_ctzll(A[w]);A[w]&=A[w]-1;int x=w*64+b;
   int k=0;while(!(lev[k][w]>>b&1))k++;
   a[i]=x;
   if(i==m){dfs(i+1,x,bud-k,a,S,n);return;}
   if(tot--<m-i+1)return;
   u64 T[13];memcpy(T,S,sizeof T);for(int j=1;j<=i;j++){int s=x+a[j];T[s>>6]|=1ull<<(s&63);}
   dfs(i+1,x,bud-k,a,T,n);if(found.load(memory_order_relaxed))return;}
 }
 bool run(int N,int m_,int L_,int span,int parts=1,int part=0){ // span>=0: untruncated defect search with last mark<=span+1
  m=m_;L=L_;H=span>=0?250:N/2;X=span>=0?min(250,span+1):N-1; // marks >H are allowed whenever their own loss fits the budget
  for(int i=1;i<=m;i++)for(int b=0;b<=L;b++){int best=-1;
    if(span>=0)best=span+1-g[b][m-i+1];
    else for(int t=0;t*(t+1)/2<=b;t++){int d=b-t*(t+1)/2,j=m-t;if(j>=i)best=max(best,H-g[d][j-i+1]);}
    ub[i][b]=min(best,250);}
  u64 S0[13];memset(S0,0,sizeof S0);if(span<0)for(int s=N+1;s<13*64;s++)S0[s>>6]|=1ull<<(s&63);
  struct P{int x,y;};vector<P> ps;for(int x=2;x<=X;x++)for(int y=x+1;y<=X;y++)ps.push_back({x,y});
  auto loss=[&](int i,int*a,u64*S){int l=0;for(int j=1;j<=i;j++){int s=a[i]+a[j];if(S[s>>6]>>(s&63)&1)l++;S[s>>6]|=1ull<<(s&63);}return l;};
  if(m<=3){int a[20];a[1]=1;u64 S[13];memcpy(S,S0,sizeof S);int b=L-loss(1,a,S);if(b<0)return false;u64 n=0;dfs(2,1,b,a,S,n);nodes+=n;return found;}
#pragma omp parallel for schedule(dynamic,1)
  for(size_t q=0;q<ps.size();q++){if(found||int(q%parts)!=part)continue;int a[20];u64 S[13];memcpy(S,S0,sizeof S);a[1]=1;a[2]=ps[q].x;a[3]=ps[q].y;int b=L;bool ok=true;
   for(int i=1;i<=3&&ok;i++){b-=loss(i,a,S);if(b<0||!okp(i,a[i],b))ok=false;}
   if(!ok)continue;u64 n=0;dfs(4,a[3],b,a,S,n);nodes+=n;}
  return found;}
};
static double T0;
static int PT=1,PI=0;static bool go(int N,int m,int L,vector<int>&w){double t=omp_get_wtime();Srch s;bool r=s.run(N,m,L,-1,PT,PI);if(PT>1)printf("part %d/%d",PI,PT);printf("  N=%d m=%d L=%d %s nodes=%llu %.1fs\n",N,m,L,r?"SAT":"UNSAT",(u64)s.nodes,omp_get_wtime()-t);fflush(stdout);if(r)w.assign(s.wit+1,s.wit+m+1);return r;}
// check a witness from the definition
static int val(int N,const vector<int>&w){set<int> s;for(int x:w)for(int y:w)if(x+y<=N)s.insert(x+y);return s.size();}
int main(int c,char**v){int K=atoi(v[1]),DM=atoi(v[2]),mode=atoi(v[3]);T0=omp_get_wtime();for(int i=0;i<=256;i++)pre[i]=mkpre(i);
 for(int d=0;d<DX;d++)for(int k=0;k<20;k++)g[d][k]=max(0,k-1);
 ifstream gi("g.txt");int d,k,z;map<pair<int,int>,int> known;while(gi>>k>>d>>z)known[{k,d}]=z;ofstream go_("g.txt",ios::app);
 for(int k=2;k<=K;k++){printf("g k=%d:",k);for(int d=DM;d>=0;d--){int s;if(known.count({k,d}))s=known[{k,d}];else{
    s=max({g[d][k-1]+(k>1),d<DM?g[d+1][k]:0,k-1});for(;;s++){for(int q=0;q<=d;q++)g[q][k]=max(g[q][k],s);Srch r;if(r.run(0,k,d,s))break;}go_<<k<<" "<<d<<" "<<s<<endl;}
    for(int q=0;q<=d;q++)g[q][k]=max(g[q][k],s);printf(" %d",s);fflush(stdout);}
   printf("  (d=%d..0) %.1fs\n",DM,omp_get_wtime()-T0);fflush(stdout);}
 for(int k=K+1;k<20;k++)for(int d=0;d<DX;d++)g[d][k]=max(g[d][k-1]+1,g[d][k]);
 if(c>7){PT=atoi(v[6]);PI=atoi(v[7]);}if(mode==1){int N=atoi(v[4]),L=atoi(v[5]);int m=0;while((m+1)*(m+1)<=N)m++;vector<int> w;if(go(N,m,L,w)){printf("witness f>=%d:",val(N,w));for(int x:w)printf(" %d",x);puts("");}}
 if(mode==2){int N0=atoi(v[4]),N1=atoi(v[5]),prev=0,pm=0,cur=0;vector<int> w;for(int N=N0;N<=N1;N++){int m=0;while((m+1)*(m+1)<=N)m++;int T=m*(m+1)/2;
   if(m!=pm){pm=m;for(cur=0;!go(N,m,cur,w);cur++);}else while(cur>0&&go(N,m,cur-1,w))cur--;
   if(val(N,w)<T-cur)puts("BAD WITNESS");printf("f(%d)=%d\n",N,T-cur);fflush(stdout);}}
}
