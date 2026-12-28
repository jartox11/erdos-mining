// Erdos #159, second search: induced subgraphs of a fixed C4-free host H (a polarity graph).
// Choose D, |D| = V-N, meeting every independent set of size m of H; then H-D is C4-free on N vertices with alpha <= m-1.
// Implicit hitting set: each chain keeps a pool of independent m-sets, repairs D by weighted local search, and asks a tabu search
// for a new independent m-set of H-D when all pool sets are hit. No set found after a long search -> CAND line (NOT proved; use the checkers).
// GPU: nvcc -O3 -std=c++17 -o sub159 sub159.cu    CPU: c++ -O3 -std=c++17 -x c++ -DCPU sub159.cu
// usage: sub159 hostedges V N m chains seed ; env TL seconds, ILS, LILS
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <ctime>
#include <vector>
#ifndef CPU
#include <cuda_runtime.h>
#define HD __host__ __device__
#else
#define HD
#endif
typedef uint64_t u64; typedef uint32_t u32;
#define W 3
#define MX 192
#ifndef PL
#define PL 1024
#endif
struct B{u64 w[W];};
HD inline int pc(u64 x){
#ifdef __CUDA_ARCH__
 return __popcll(x);
#else
 return __builtin_popcountll(x);
#endif
}
HD inline int lz(u64 x){
#ifdef __CUDA_ARCH__
 return __ffsll((long long)x)-1;
#else
 return __builtin_ctzll(x);
#endif
}
HD inline int cnt(const B&a){int c=0;for(int i=0;i<W;i++)c+=pc(a.w[i]);return c;}
HD inline int cand(const B&a,const B&b){int c=0;for(int i=0;i<W;i++)c+=pc(a.w[i]&b.w[i]);return c;}
HD inline B band(const B&a,const B&b){B c;for(int i=0;i<W;i++)c.w[i]=a.w[i]&b.w[i];return c;}
HD inline bool tst(const B&a,int v){return a.w[v>>6]>>(v&63)&1;}
HD inline void sb(B&a,int v){a.w[v>>6]|=1ull<<(v&63);}
HD inline void cb(B&a,int v){a.w[v>>6]&=~(1ull<<(v&63));}
HD inline void clr(B&a){for(int i=0;i<W;i++)a.w[i]=0;}
#define EACH(v,S) for(int _i=0;_i<W;_i++)for(u64 _x=(S).w[_i];_x;_x&=_x-1) if(int v=0;(v=_i*64+lz(_x)),true)
struct St{B pool[PL];int wt[PL];int np;B D,S;u32 r[2];u32 step;u32 last[MX];int cand;u32 calls;};
struct Par{int V,N,m;long ils,lils;};
HD inline u32 rnd(St&s){u64 x=((u64)s.r[1]<<32)|s.r[0];x^=x>>12;x^=x<<25;x^=x>>27;s.r[0]=(u32)x;s.r[1]=(u32)(x>>32);return (u32)((x*2685821657736338717ull)>>32);}
HD inline int ri(St&s,int n){return (int)(((u64)rnd(s)*(u64)n)>>32);}
HD int pick(St&s,const B&a,int c){int j=ri(s,c);for(int i=0;i<W;i++){int p=pc(a.w[i]);if(j<p){u64 x=a.w[i];while(j--)x&=x-1;return i*64+lz(x);}j-=p;}return -1;}
HD bool findI(St&s,const Par&p,const B*adj,long steps){
 unsigned char ti[MX];u32 tb[MX];B K,F,O;clr(F);clr(O);clr(K);int z=0;
 for(int v=0;v<p.V;v++){tb[v]=0;if(!tst(s.D,v))sb(K,v);}
 s.S=band(s.S,K);
 for(int v=0;v<p.V;v++){ti[v]=(unsigned char)cand(adj[v],s.S);if(tst(s.S,v))z++;else if(tst(K,v)){if(ti[v]==0)sb(F,v);else if(ti[v]==1)sb(O,v);}}
 int hit=z;long last=0;
 for(long q=1;q<=steps;q++){
  if(z>=p.m)return true;int v=-1,c=cnt(F);
  if(c)v=pick(s,F,c);
  else{c=cnt(O);if(c&&q-last<4*p.N){for(int g=0;g<5;g++){int x=pick(s,O,c);if(tb[x]<=(u32)q){v=x;break;}}}
   if(v<0){do v=pick(s,K,p.N);while(tst(s.S,v));if(q-last>=4*p.N)last=q;}}
  B nb=band(adj[v],s.S);
  EACH(u,nb){cb(s.S,u);z--;tb[u]=(u32)q+3+ri(s,8);
   B ku=band(adj[u],K);EACH(y,ku){ti[y]--;if(!tst(s.S,y)){if(ti[y]==0){cb(O,y);sb(F,y);}else if(ti[y]==1)sb(O,y);}}
   if(ti[u]==0)sb(F,u);else if(ti[u]==1)sb(O,u);}
  sb(s.S,v);z++;cb(F,v);cb(O,v);
  B kv=band(adj[v],K);EACH(y,kv){ti[y]++;if(!tst(s.S,y)){if(ti[y]==1){cb(F,y);sb(O,y);}else if(ti[y]==2)cb(O,y);}}
  if(z>hit){hit=z;last=q;}
 }
 return z>=p.m;}
HD void rounds(St&s,const Par&p,const B*adj,int R){
 for(int q=0;q<R&&!s.cand;q++){s.step++;
  int un=0,ch=-1;for(int i=0;i<s.np;i++)if(!cand(s.pool[i],s.D)){if(ri(s,++un)==0)ch=i;}
  if(!un){ s.calls++;
   if(!findI(s,p,adj,p.ils)&&!findI(s,p,adj,p.lils)){s.cand=1;return;}
   int j=s.np; if(j<PL)s.np++; else{ j=ri(s,PL);for(int g=0;g<12;g++){int x=ri(s,PL);if(s.wt[x]<s.wt[j])j=x;} }
   s.pool[j]=s.S;s.wt[j]=2; continue; }
  // take the least useful vertex out of D
  int loss[MX];for(int v=0;v<p.V;v++)loss[v]=0;
  for(int i=0;i<s.np;i++){B h=band(s.pool[i],s.D);if(cnt(h)==1){int v=0;for(int k=0;k<W;k++)if(h.w[k])v=k*64+lz(h.w[k]);loss[v]+=s.wt[i];}}
  int bu=-1;EACH(v,s.D){if(s.last[v]+1>=s.step&&ri(s,10))continue;if(bu<0||loss[v]<loss[bu]||(loss[v]==loss[bu]&&s.last[v]<s.last[bu]))bu=v;}
  if(bu<0)bu=pick(s,s.D,cnt(s.D)); cb(s.D,bu);s.last[bu]=s.step;
  // put into D the vertex of an unhit set that hits most weight
  int gain[MX];for(int v=0;v<p.V;v++)gain[v]=0;
  for(int i=0;i<s.np;i++)if(!cand(s.pool[i],s.D)){B c=band(s.pool[i],s.pool[ch]);int w=s.wt[i];EACH(v,c){gain[v]+=w;}}
  int bv=-1;EACH(v,s.pool[ch]){if(v==bu)continue;if(bv<0||gain[v]>gain[bv]||(gain[v]==gain[bv]&&s.last[v]<s.last[bv]))bv=v;}
  sb(s.D,bv);s.last[bv]=s.step;
  int mx=0;for(int i=0;i<s.np;i++)if(!cand(s.pool[i],s.D)){if(++s.wt[i]>mx)mx=s.wt[i];}
  if(mx>400)for(int i=0;i<s.np;i++)s.wt[i]=s.wt[i]*3/10+1;
 }}
HD void init(St&s,const Par&p,u64 seed){
 memset(&s,0,sizeof(St));u64 x=(seed+1)*0x9E3779B97F4A7C15ull;x^=x>>31;x*=0xBF58476D1CE4E5B9ull;x^=x>>29;x|=1;s.r[0]=(u32)x;s.r[1]=(u32)(x>>32);
 for(int i=0;i<20;i++)rnd(s);s.step=2;int d=p.V-p.N;while(d){int v=ri(s,p.V);if(!tst(s.D,v)){sb(s.D,v);d--;}}}
static void dump(const St&s,const Par&p,const B*adj,int c){std::vector<int> id(p.V,-1);int n=0;long e=0;for(int v=0;v<p.V;v++)if(!tst(s.D,v))id[v]=n++;
 for(int u=0;u<p.V;u++)for(int v=u+1;v<p.V;v++)if(id[u]>=0&&id[v]>=0&&tst(adj[u],v))e++;
 printf("CAND N %d m %d k 0 chain %d step %u edges %ld D",n,p.m,c,s.step,e);for(int v=0;v<p.V;v++)if(id[v]<0)printf(" %d",v);printf(" E");
 for(int u=0;u<p.V;u++)for(int v=u+1;v<p.V;v++)if(id[u]>=0&&id[v]>=0&&tst(adj[u],v))printf(" %d-%d",id[u],id[v]);printf("\n");fflush(stdout);}
#ifndef CPU
__global__ void kinit(St*s,Par p,u64 seed){int i=blockIdx.x*blockDim.x+threadIdx.x;init(s[i],p,seed*1000003ull+i);}
__global__ void krun(St*s,Par p,const B*adj,int R){int i=blockIdx.x*blockDim.x+threadIdx.x;rounds(s[i],p,adj,R);}
#define CK(x) {cudaError_t er=(x);if(er){fprintf(stderr,"cuda %s line %d\n",cudaGetErrorString(er),__LINE__);exit(2);}}
#endif
int main(int ac,char**av){if(ac<7){fprintf(stderr,"usage: sub159 hostedges V N m chains seed\n");return 1;}
 Par p;p.V=atoi(av[2]);p.N=atoi(av[3]);p.m=atoi(av[4]);int C=atoi(av[5]);u64 seed=strtoull(av[6],0,10);
 p.ils=getenv("ILS")?atol(getenv("ILS")):4000;p.lils=getenv("LILS")?atol(getenv("LILS")):200000;double TL=getenv("TL")?atof(getenv("TL")):20;
 if(p.V>MX||p.N>=p.V)return 1; std::vector<B> adj(MX);memset(adj.data(),0,sizeof(B)*MX);FILE*f=fopen(av[1],"r");if(!f)return 1;int u,v;while(fscanf(f,"%d %d",&u,&v)==2){sb(adj[u],v);sb(adj[v],u);}fclose(f);
 int found=0;double tot=0;u64 st=0,ca=0;timespec a,b;
#ifdef CPU
 St*s=(St*)malloc(sizeof(St));for(int c=0;c<C;c++){init(*s,p,seed*1000003ull+c);clock_gettime(CLOCK_MONOTONIC,&a);double t=0;while(t<TL&&!s->cand){rounds(*s,p,adj.data(),50);clock_gettime(CLOCK_MONOTONIC,&b);t=(b.tv_sec-a.tv_sec)+1e-9*(b.tv_nsec-a.tv_nsec);}
  tot+=t;st+=s->step;ca+=s->calls;if(s->cand){found++;dump(*s,p,adj.data(),c);}}
#else
 St*d;B*da;CK(cudaMalloc(&d,sizeof(St)*(size_t)C));CK(cudaMalloc(&da,sizeof(B)*MX));CK(cudaMemcpy(da,adj.data(),sizeof(B)*MX,cudaMemcpyHostToDevice));int BL=128;C=C/BL*BL;kinit<<<C/BL,BL>>>(d,p,seed);CK(cudaDeviceSynchronize());
 std::vector<St> h(C);std::vector<char> seen(C,0);int per=8,look=0;bool end=false;while(!end){clock_gettime(CLOCK_MONOTONIC,&a);krun<<<C/BL,BL>>>(d,p,da,per);CK(cudaDeviceSynchronize());clock_gettime(CLOCK_MONOTONIC,&b);double dt=(b.tv_sec-a.tv_sec)+1e-9*(b.tv_nsec-a.tv_nsec);tot+=dt;
  if(dt>0.6&&per>1)per/=2;else if(dt<0.2)per*=2;end=tot>TL;if(++look%40==0||end){CK(cudaMemcpy(h.data(),d,sizeof(St)*(size_t)C,cudaMemcpyDeviceToHost));for(int c=0;c<C;c++)if(h[c].cand&&!seen[c]){seen[c]=1;if(++found<=10)dump(h[c],p,adj.data(),c);}if(found>=10)end=true;}}
 for(int c=0;c<C;c++){st+=h[c].step;ca+=h[c].calls;}
#endif
 printf("DONE host %s N %d m %d chains %d found %d steps %llu calls %llu time %.0f\n",av[1],p.N,p.m,C,found,(unsigned long long)st,(unsigned long long)ca,tot);}
