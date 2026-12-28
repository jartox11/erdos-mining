// Erdos #159: search for C4-free graphs on N vertices with independence number <= m-1 (then R(C4,K_m) >= N+1).
// Graphs invariant under x -> x+1 on t = N/k blocks of size k (k=1: no symmetry). Local search in the WalkSAT style:
// find an independent set I of size m; add an edge (orbit) inside I that makes few 4-cycles; delete one edge (orbit) of each
// 4-cycle; refill greedily; repeat. If no m-set is found after a long search the graph is printed as a candidate.
// NOTHING printed here is proved: every candidate goes through the exact checkers.
// GPU: nvcc -O3 -o r159 r159.cu     CPU: c++ -O3 -x c++ -DCPU r159.cu
// usage: r159 N m k chains rounds seed T100(temperature x100) [startfile = adjacency, "u v" per line]   (needs k | N)
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <ctime>
#include <cmath>
#include <vector>
#ifndef CPU
#include <cuda_runtime.h>
#define HD __host__ __device__
#else
#define HD
#endif
typedef uint64_t u64; typedef uint32_t u32;
#define W 3
#define MX 160
struct B{u64 w[W];};
HD inline int pc(u64 x){
#ifdef __CUDA_ARCH__
 return __popcll(x);
#else
 return __builtin_popcountll(x);
#endif
}
HD inline int lz(u64 x){ // index of lowest set bit
#ifdef __CUDA_ARCH__
 return __ffsll((long long)x)-1;
#else
 return __builtin_ctzll(x);
#endif
}
HD inline int cnt(const B&a){int c=0;for(int i=0;i<W;i++)c+=pc(a.w[i]);return c;}
HD inline int cand(const B&a,const B&b){int c=0;for(int i=0;i<W;i++)c+=pc(a.w[i]&b.w[i]);return c;}
HD inline bool tst(const B&a,int v){return a.w[v>>6]>>(v&63)&1;}
HD inline void sb(B&a,int v){a.w[v>>6]|=1ull<<(v&63);}
HD inline void cb(B&a,int v){a.w[v>>6]&=~(1ull<<(v&63));}
HD inline void clr(B&a){for(int i=0;i<W;i++)a.w[i]=0;}
HD inline bool any(const B&a){u64 x=0;for(int i=0;i<W;i++)x|=a.w[i];return x!=0;}
#define EACH(v,S) for(int _i=0;_i<W;_i++)for(u64 _x=(S).w[_i];_x;_x&=_x-1) if(int v=0;(v=_i*64+lz(_x)),true)
struct St{ // one chain
 B adj[MX]; B S; u32 r[2]; u32 step; int edges,best,cand,minhit; u32 tab[(MX+2)*(MX+2)/2]; // tab: step until which an edge orbit is protected / banned
};
struct Par{int N,m,k,t,noise; long ils,lils;};
HD inline u32 rnd(St&s){ // xorshift64*-like in two words
 u64 x=((u64)s.r[1]<<32)|s.r[0]; x^=x>>12;x^=x<<25;x^=x>>27; s.r[0]=(u32)x;s.r[1]=(u32)(x>>32); return (u32)((x*2685821657736338717ull)>>32);}
HD inline int ri(St&s,int n){return (int)(((u64)rnd(s)*(u64)n)>>32);}
HD int pick(St&s,const B&a,int c){int j=ri(s,c);for(int i=0;i<W;i++){int p=pc(a.w[i]);if(j<p){u64 x=a.w[i];while(j--)x&=x-1;return i*64+lz(x);}j-=p;}return -1;}
HD inline int tid(const Par&p,int u,int v){ // canonical index of the edge orbit of {u,v}
 int k=p.k,M=p.t*k; int i=u<M?u/k:p.t+u-M,j=v<M?v/k:p.t+v-M,x=u<M?u%k:0,y=v<M?v%k:0; if(i>j){int q=i;i=j;j=q;q=x;x=y;y=q;} int d=y-x;if(d<0)d+=k; if(j>=p.t)d=0; if(i==j&&d>k-d)d=k-d;
 return (j*(j+1)/2+i)*k+d;}
HD inline void tog(St&s,const Par&p,int u,int v,bool on){
 int k=p.k,M=p.t*k; bool fu=u>=M,fv=v>=M; int i=u/k,j=v/k,x=u%k,y=v%k; for(int z=0;z<k;z++){int a=fu?u:i*k+x,b=fv?v:j*k+y; if(on){sb(s.adj[a],b);sb(s.adj[b],a);}else{cb(s.adj[a],b);cb(s.adj[b],a);} if(++x==k)x=0; if(++y==k)y=0;}}
HD inline int threep(const St&s,int u,int v){int c=0;EACH(e,s.adj[u]) {c+=cand(s.adj[e],s.adj[v]);} return c;} // 3-paths u-e-w-v for a non-edge uv
HD bool bad(const St&s,int u,int v,int&e,int&w){ // a 4-cycle through edge uv: u-e-w-v
 EACH(a,s.adj[u]) if(a!=v){B c;for(int i=0;i<W;i++)c.w[i]=s.adj[a].w[i]&s.adj[v].w[i];cb(c,u);if(any(c)){e=a;for(int i=0;i<W;i++)if(c.w[i]){w=i*64+lz(c.w[i]);break;}return true;}}
 return false;}
HD void fillup(St&s,const Par&p,int tries,int prot){ // add random edges that close no 4-cycle
 for(int q=0;q<tries;q++){int u=ri(s,p.t+p.N-p.t*p.k);u=u<p.t?u*p.k:u-p.t+p.t*p.k; B n2,n3;clr(n2);clr(n3);
  EACH(e,s.adj[u])for(int i=0;i<W;i++)n2.w[i]|=s.adj[e].w[i]; cb(n2,u);
  EACH(w,n2)for(int i=0;i<W;i++)n3.w[i]|=s.adj[w].w[i];
  B a;clr(a);for(int v=0;v<p.N;v++)sb(a,v);for(int i=0;i<W;i++)a.w[i]&=~(n3.w[i]|s.adj[u].w[i]);cb(a,u);
  for(int g=0;g<6;g++){int c=cnt(a);if(!c)break;int v=pick(s,a,c);cb(a,v);
   if(s.tab[tid(p,u,v)]>s.step)continue; if(threep(s,u,v))continue;
   tog(s,p,u,v,true);int e,w;if(bad(s,u,v,e,w)){tog(s,p,u,v,false);continue;}}}
}
// tabu search for an independent set of size m, warm start in s.S; true if found
HD bool findI(St&s,const Par&p,long steps){
 unsigned char ti[MX]; u32 tb[MX]; B F,O; clr(F);clr(O); int z=0;
 for(int v=0;v<p.N;v++){tb[v]=0;} // make S independent in the current graph
 for(int v=0;v<p.N;v++)if(tst(s.S,v)&&cand(s.adj[v],s.S)){cb(s.S,v);}
 for(int v=0;v<p.N;v++){ti[v]=(unsigned char)cand(s.adj[v],s.S); if(tst(s.S,v))z++; else if(ti[v]==0)sb(F,v); else if(ti[v]==1)sb(O,v);}
 int hit=z; long last=0;
 for(long q=1;q<=steps;q++){
  if(z>=p.m)return true; int v=-1,c=cnt(F);
  if(c)v=pick(s,F,c);
  else{ c=cnt(O); if(c&&q-last<4*p.N){for(int g=0;g<5;g++){int x=pick(s,O,c);if(tb[x]<=(u32)q){v=x;break;}}} if(v<0){do v=ri(s,p.N);while(tst(s.S,v));if(q-last>=4*p.N)last=q;} }
  EACH(u,s.adj[v]) if(tst(s.S,u)){ // drop neighbours
    cb(s.S,u);z--;tb[u]=(u32)q+3+ri(s,8);
    EACH(y,s.adj[u]) {ti[y]--; if(!tst(s.S,y)){if(ti[y]==0){cb(O,y);sb(F,y);}else if(ti[y]==1)sb(O,y);}}
    if(ti[u]==0)sb(F,u);else if(ti[u]==1)sb(O,u);}
  sb(s.S,v);z++;cb(F,v);cb(O,v);
  EACH(y,s.adj[v]) {ti[y]++; if(!tst(s.S,y)){if(ti[y]==1){cb(F,y);sb(O,y);}else if(ti[y]==2)cb(O,y);}}
  if(z>hit){hit=z;last=q;}
 }
 return z>=p.m;}
HD void rounds(St&s,const Par&p,int R){
 for(int q=0;q<R&&!s.cand;q++){ s.step++;
  if(!findI(s,p,p.ils)){ if(!findI(s,p,p.lils)){s.cand=1;return;} }
  // choose an edge inside the independent set
  int I[MX],n=0;EACH(v,s.S) {if(n<p.m)I[n++]=v;}
  int bu=-1,bv=-1,bc=1<<30,nt=0; int G=p.k>1?80:60;
  for(int g=0;g<G;g++){int a=ri(s,n),b=ri(s,n-1);if(b>=a)b++;int u=I[a],v=I[b]; if(s.tab[tid(p,u,v)]>s.step&&ri(s,20))continue;
    int c=threep(s,u,v);if(c<bc){bc=c;bu=u;bv=v;nt=1;}else if(c==bc&&ri(s,++nt)==0){bu=u;bv=v;}}
  if(bu>=0&&bc>1){ float pr=expf(-(float)(bc-1)*100.f/(float)p.noise); if((rnd(s)>>8)*(1.f/16777216.f)>pr){ // too expensive: neutral move elsewhere
     bu=-1; for(int g=0;g<30;g++){int u=ri(s,p.N),v=ri(s,p.N);if(u==v||tst(s.adj[u],v)||s.tab[tid(p,u,v)]>s.step)continue; if(threep(s,u,v)<=1){bu=u;bv=v;break;}} } }
  if(bu<0)continue; tog(s,p,bu,bv,true); int id0=tid(p,bu,bv),e,w,g=0; bool ok=true;
  // remove one edge orbit of every 4-cycle through the new orbit
  while(bad(s,bu,bv,e,w)){ int a[3][2]={{bu,e},{e,w},{w,bv}}; int j=ri(s,3),h; if(ri(s,3)){ /* degree at both ends decides: remove from the richer pair */ int bd=-1;for(int i=0;i<3;i++)if(tid(p,a[i][0],a[i][1])!=id0){int d=(cnt(s.adj[a[i][0]])+cnt(s.adj[a[i][1]]))*8+ri(s,8);if(d>bd){bd=d;j=i;}}} for(h=0;h<3;h++){int i=(j+h)%3;if(tid(p,a[i][0],a[i][1])!=id0){j=i;break;}}
    if(h==3||++g>60){ok=false;break;} tog(s,p,a[j][0],a[j][1],false); s.tab[tid(p,a[j][0],a[j][1])]=s.step+5+ri(s,10); }
  if(!ok){tog(s,p,bu,bv,false);s.tab[id0]=s.step+50;}
  fillup(s,p,p.t<8?p.t:8,0);
 }}
HD void init(St&s,const Par&p,const B*st,u64 seed){
 memset(&s,0,sizeof(St)); u64 x=(seed+1)*0x9E3779B97F4A7C15ull; x^=x>>31;x*=0xBF58476D1CE4E5B9ull;x^=x>>29;x|=1; s.r[0]=(u32)x;s.r[1]=(u32)(x>>32);
 if(st)for(int v=0;v<p.N;v++)s.adj[v]=st[v]; for(int i=0;i<20;i++)rnd(s); s.step=1; fillup(s,p,40*p.t,0);}
static bool dump(FILE*f,const St&s,const Par&p,int c){ long e=0;bool ok=true;int mn=999,mx=0;
 for(int u=0;u<p.N;u++){int d=cnt(s.adj[u]);e+=d;if(d<mn)mn=d;if(d>mx)mx=d;for(int v=0;v<u;v++)if(cand(s.adj[u],s.adj[v])>1)ok=false;}
 fprintf(f,"CAND N %d m %d k %d chain %d step %u edges %ld deg %d-%d c4free %d E",p.N,p.m,p.k,c,s.step,e/2,mn,mx,ok);
 for(int u=0;u<p.N;u++)for(int v=u+1;v<p.N;v++)if(tst(s.adj[u],v))fprintf(f," %d-%d",u,v); fprintf(f,"\n");fflush(f);return ok;}
#ifndef CPU
__global__ void kinit(St*s,Par p,const B*st,u64 seed,int hs){int i=blockIdx.x*blockDim.x+threadIdx.x;init(s[i],p,hs?st:0,seed*1000003ull+i);}
__global__ void krun(St*s,Par p,int R){int i=blockIdx.x*blockDim.x+threadIdx.x;rounds(s[i],p,R);}
#define CK(x) {cudaError_t er=(x);if(er){fprintf(stderr,"cuda %s line %d\n",cudaGetErrorString(er),__LINE__);exit(2);}}
#endif
int main(int ac,char**av){
 if(ac<8){fprintf(stderr,"usage: r159 N m k chains rounds seed noise [start]\n");return 1;}
 Par p;p.N=atoi(av[1]);p.m=atoi(av[2]);p.k=atoi(av[3]);p.t=p.N/p.k;int C=atoi(av[4]);long R=atol(av[5]);u64 seed=strtoull(av[6],0,10);p.noise=atoi(av[7]);
 p.ils=getenv("ILS")?atol(getenv("ILS")):3000;p.lils=getenv("LILS")?atol(getenv("LILS")):200000; double TL=getenv("TL")?atof(getenv("TL")):0; int per=getenv("PER")?atoi(getenv("PER")):20;
 if(p.N>MX){fprintf(stderr,"bad N,k\n");return 1;}
 std::vector<B> st; if(ac>8){st.resize(MX);memset(st.data(),0,sizeof(B)*MX);FILE*f=fopen(av[8],"r");if(!f)return 1;int u,v;while(fscanf(f,"%d %d",&u,&v)==2){sb(st[u],v);sb(st[v],u);}fclose(f);}
 int found=0; time_t t0=time(0); long E=0;
#ifdef CPU
 St*s=(St*)malloc(sizeof(St)); for(int c=0;c<C;c++){init(*s,p,st.empty()?0:st.data(),seed*1000003ull+c);long e0=0;for(int v=0;v<p.N;v++)e0+=cnt(s->adj[v]);rounds(*s,p,(int)R);
  if(s->cand){found++;dump(stdout,*s,p,c);} E=0;for(int v=0;v<p.N;v++)E+=cnt(s->adj[v]); if(getenv("V"))printf("chain %d steps %u edges %ld -> %ld cand %d t %ld\n",c,s->step,e0/2,E/2,s->cand,(long)(time(0)-t0));}
#else
 St*d;B*ds=0;CK(cudaMalloc(&d,sizeof(St)*(size_t)C)); if(!st.empty()){CK(cudaMalloc(&ds,sizeof(B)*MX));CK(cudaMemcpy(ds,st.data(),sizeof(B)*MX,cudaMemcpyHostToDevice));}
 int BL=128;C=C/BL*BL; kinit<<<C/BL,BL>>>(d,p,ds,seed,ds?1:0);CK(cudaDeviceSynchronize()); std::vector<St> h(C); std::vector<char> seen(C,0); double worst=0;
 int look=0;double tot=0;bool end=false; for(long r=0;r<R&&!end;){ timespec a,b;clock_gettime(CLOCK_MONOTONIC,&a); krun<<<C/BL,BL>>>(d,p,per);CK(cudaDeviceSynchronize());clock_gettime(CLOCK_MONOTONIC,&b);
  double dt=(b.tv_sec-a.tv_sec)+1e-9*(b.tv_nsec-a.tv_nsec);if(dt>worst)worst=dt; int was=per; if(dt>0.6&&per>1)per=per/2;else if(dt<0.2)per=per*2;
  r+=was;tot+=dt;look++;end=TL>0&&tot>TL; if(look%20==0||r>=R||end){CK(cudaMemcpy(h.data(),d,sizeof(St)*(size_t)C,cudaMemcpyDeviceToHost));E=0;for(int c=0;c<C;c++){for(int v=0;v<p.N;v++)E+=cnt(h[c].adj[v]);if(h[c].cand&&!seen[c]){seen[c]=1;found++;if(found<=20)dump(stdout,h[c],p,c);}} if(found>=20)break;}}
 E/=C; fprintf(stderr,"longest launch %.2f s\n",worst);
#endif
 printf("DONE N %d m %d k %d chains %d rounds %ld seed %llu noise %d found %d meanedges %ld time %ld\n",p.N,p.m,p.k,C,R,(unsigned long long)seed,p.noise,found,E/2,(long)(time(0)-t0));
}
