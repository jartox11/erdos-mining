// g382.cu -- Erdos #382: long runs of p-smooth integers around p^2 (p prime).
//
// For every prime p in a window and every offset j in [-J, J], decide whether p^2 + j is
// p-smooth.  The maximal p-smooth run [p^2 - L, p^2 + R] is then a maximal bad interval of
// width L + R (its largest prime is p, and p^2 divides the product).
//
// Method: log sieve of f_j(x) = x^2 + j over x = p, with every prime r <= Rmax = min(2^32, x_min)
// (prime powers for r <= 2^16), plus exact valuations for q <= 31.  Let U be the unsieved part.
//   U <= x                    -> smooth (certain).
//   x < U < Rmax^2            -> U is a prime > x -> not smooth (certain up to log rounding).
//   U >= Rmax^2               -> ambiguous, counted as smooth (optimistic).
// Every reported run is re-verified by exact factorisation (verify382.py).  The sieve can only
// lose a run through a square r^2 | p^2+j with r > 2^16 (probability ~1e-6 per number).
//
// Build GPU:  nvcc -O3 -arch=native -o g382 g382.cu
// Build CPU:  g++ -O3 -march=native -fopenmp -x c++ -o g382cpu g382.cu
// Run:        ./g382 X0 X1 [J=31] [WREP=16] [out=cand.txt]
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <cmath>
#include <vector>
#include <algorithm>
#include <chrono>
typedef uint64_t u64; typedef uint32_t u32; typedef int64_t i64; typedef uint16_t u16;
typedef unsigned __int128 u128; typedef __int128 i128;

#ifdef __CUDACC__
  #define HD __host__ __device__
  #define DEV __device__
  #define CK(x) do{cudaError_t e_=(x); if(e_!=cudaSuccess){fprintf(stderr,"CUDA %s at %s:%d\n",cudaGetErrorString(e_),__FILE__,__LINE__); exit(1);}}while(0)
#else
  #define HD
  #define DEV
  #include <omp.h>
#endif
#ifdef __CUDA_ARCH__
  #define ATOMIC_ADD32(p,v) atomicAdd((unsigned int*)(p),(unsigned int)(v))
  #define ATOMIC_OR32(p,v) atomicOr((unsigned int*)(p),(unsigned int)(v))
#else
  #define ATOMIC_ADD32(p,v) __atomic_fetch_add((p),(v),__ATOMIC_RELAXED)
  #define ATOMIC_OR32(p,v) __atomic_fetch_or((p),(v),__ATOMIC_RELAXED)
#endif

static const double SC = 512.0;   // log2 units in acc
#define TK 8192                    // k-values per tile (entries = 2*TK)

// ---------------- 32-bit Montgomery arithmetic (odd r < 2^32) ----------------
struct Mont { u32 r, nr; u32 r2; u32 one; };
HD inline u32 mmul(u32 a, u32 b, const Mont& M){
  u64 t=(u64)a*b; u32 m=(u32)t*M.nr; u64 add=(u64)m*M.r;
  u64 u=(t>>32)+(add>>32)+((u32)t!=0);
  if(u>=M.r) u-=M.r; return (u32)u;
}
HD inline Mont mkmont(u32 r){
  Mont M; M.r=r; u32 inv=r; for(int i=0;i<5;i++) inv*=2u-r*inv; M.nr=(u32)(0u-inv);
  u64 t=((u64)1<<32)%r; M.r2=(u32)((t*t)%r); M.one=(u32)t; return M;
}
HD inline u32 tom(u32 a,const Mont&M){ return mmul(a,M.r2,M); }
HD inline u32 fromm(u32 a,const Mont&M){ return mmul(a,1,M); }
HD inline u32 mpow(u32 a,u32 e,const Mont&M){ u32 r=M.one; while(e){ if(e&1) r=mmul(r,a,M); a=mmul(a,a,M); e>>=1;} return r; }
HD inline u32 msub(u32 a,u32 b,u32 r){ return a>=b? a-b : a+(r-b); }
// Jacobi symbol (a/n), n odd
HD inline int jacobi(u32 a,u32 n){
  int t=1; a%=n;
  while(a){ while(!(a&1)){ a>>=1; u32 r8=n&7; if(r8==3||r8==5) t=-t; }
    u32 tmp=a; a=n; n=tmp; if((a&3)==3 && (n&3)==3) t=-t; a%=n; }
  return n==1? t:0;
}
// square root of a (a is a nonzero QR mod prime r); returns plain residue
HD inline u32 sqrtm(u32 a,u32 r,const Mont&M){
  u32 A=tom(a,M);
  if((r&3)==3) return fromm(mpow(A,(r+1)/4,M),M);
  if((r&7)==5){ u32 a2=A+A; if(a2>=r) a2-=r; // Atkin
    u32 v=mpow(a2,(r-5)/8,M); u32 i=mmul(a2,mmul(v,v,M),M);
    u32 res=mmul(mmul(A,v,M),msub(i,M.one,r),M); return fromm(res,M); }
  u32 q=r-1; int s=0; while(!(q&1)){q>>=1;s++;}
  u32 z=2; while(jacobi(z,r)!=-1) z++;
  u32 c=mpow(tom(z,M),q,M), t=mpow(A,q,M), R=mpow(A,(q+1)/2,M); int Ms=s;
  while(t!=M.one){ int i=0; u32 tt=t; while(tt!=M.one){ tt=mmul(tt,tt,M); i++; }
    u32 b=c; for(int k=0;k<Ms-i-1;k++) b=mmul(b,b,M);
    Ms=i; c=mmul(b,b,M); t=mmul(t,c,M); R=mmul(R,b,M); }
  return fromm(R,M);
}

// ---------------- parameters ----------------
struct Par { u64 B6; u64 K; u64 NE; int j; u32 Rmax; };
// entry e <-> x = B6 + 6*(e>>1) + (e&1 ? 7 : 5)
HD inline u64 xof(u64 e,u64 B6){ return B6+6*(e>>1)+((e&1)?7:5); }

// first k >= 0 with x = B6 + c + 6k == rho (mod m), m coprime to 6; returns value mod m
HD inline u64 k0of(u64 rho,u64 m,u64 B6,u64 c,u64 inv6){
  u64 b=(B6+c)%m; u64 d=(rho%m+m-b)%m; return (u64)((u128)d*inv6%m);
}
HD inline u64 inv6mod(u64 m){ // m coprime to 6
  u64 t=(m%6==1)?5:1; return (u64)(((u128)m*t+1)/6);
}

// ---------------- items (host-computed, r <= 2^16 incl. powers) ----------------
struct Item { u64 m; u64 k0[2]; u32 lg; u32 pad; };


// ---------------- per-index bodies shared by GPU and CPU ----------------
// small items (m <= TK) into a tile buffer of TK u32 words (k-values kb..kb+TK-1, 2 classes)
HD inline void tile_items(u32* buf,u64 kb,const Item* it,int i0,int i1,int step){
  for(int i=i0;i<i1;i+=step){ const Item& I=it[i>>1]; int c=i&1;
    u64 m=I.m; u64 off=(I.k0[c]+m-(kb%m))%m; u32 add=I.lg<<(16*c);
    for(u64 k=off;k<TK;k+=m) ATOMIC_ADD32(&buf[k],add); }
}
// large host item (m > TK)
HD inline void item_body(u32* acc,const Item& I,int c,u64 K){
  u32 add=I.lg<<(16*c); for(u64 k=I.k0[c];k<K;k+=I.m) ATOMIC_ADD32(&acc[k],add);
}
// one prime r in (2^16, Rmax]: roots of x^2 == -j (mod r), scatter
HD inline void big_body(u32* acc,u32 r,Par P){
  int j=P.j; u32 a=(u32)((((i64)(-j))%(i64)r+(i64)r)%(i64)r);
  if(jacobi(a,r)!=1) return;
  Mont M=mkmont(r); u32 s=sqrtm(a,r,M);
  u32 lg=(u32)(log2f((float)r)*512.0f+0.5f);
  u64 inv6=inv6mod(r);
  u32 roots[2]={s,r-s};
  for(int t=0;t<2;t++) for(int c=0;c<2;c++){
    u64 k=k0of(roots[t],r,P.B6,c?7:5,inv6); u32 add=lg<<(16*c);
    for(;k<P.K;k+=r) ATOMIC_ADD32(&acc[k],add);
  }
}
// decision for a prime entry e: 0 not smooth, 1 smooth, 2 ambiguous (taken as smooth)
HD inline int decide(const u32* acc,u64 e,Par P,float log2R2){
  u64 x=xof(e,P.B6); int j=P.j;
  u32 w=acc[e>>1]; u32 a16=(e&1)? (w>>16):(w&0xffffu);
  float lgs=(float)a16*(1.0f/512.0f);
  const u32 sp[11]={2,3,5,7,11,13,17,19,23,29,31};
  const float lq[11]={1.0f,1.5849625f,2.3219281f,2.8073549f,3.4594316f,3.7004397f,4.0874628f,4.2479275f,4.5235620f,4.8579810f,4.9541963f};
  for(int i=0;i<11;i++){ u64 q=sp[i]; u64 M=q; int v=0;
    while(M<=(1ull<<31)){ i64 xm=(i64)(x%M); i64 f=(xm*xm+j)%(i64)M; if(f!=0) break; v++; M*=q; }
    lgs+=v*lq[i]; }
  u128 n=(u128)x*x+(i128)j;
  float nf=(float)(u64)(n>>64)*18446744073709551616.0f+(float)(u64)n;
  float D=log2f(nf)-lgs; float lx=log2f((float)x);
  if(D<=lx-0.012f) return 1;          // U < x: smooth
  if(D<=lx+0.012f) return 2;          // U within 0.8% of x: undecided, optimistic
  if(D>=log2R2-0.012f) return 2;      // U may be a product of two primes > Rmax: optimistic
  return 0;                           // U is a prime > x

}
// state update: side 0 = right (R), 1 = left (L); returns 1 if extended
HD inline int update_body(const u32* acc,u64 e,Par P,float log2R2,uint8_t* st,uint8_t* amb,int free_){
  int aj=P.j<0? -P.j: P.j; if(st[0]!=aj-1) return 0;
  int d= free_? 1 : decide(acc,e,P,log2R2);
  if(d){ st[0]=(uint8_t)aj; if(d==2) amb[0]=1; return 1; }
  return 0;
}

#define SEG (1ull<<24)
// window primality: mark entries x divisible by sieving prime r, within k-segment sg
HD inline void mark_body(u32* bits,u64 r,u64 sg,Par P){
  u64 inv6=inv6mod(r);
  for(int c=0;c<2;c++){ u64 k=k0of(0,r,P.B6,c?7:5,inv6); u64 kb=sg*SEG, ke=kb+SEG; if(ke>P.K) ke=P.K;
    if(k<kb) k+=((kb-k+r-1)/r)*r;
    for(;k<ke;k+=r){ u64 e=2*k+c; ATOMIC_OR32(&bits[e>>5],1u<<(e&31)); } }
}

#ifdef __CUDACC__
__global__ void k_tile(u32* acc,const Item* it,int nit,u64 t0,u64 t1,u64 K){
  __shared__ u32 buf[TK];
  for(u64 t=t0+blockIdx.x;t<t1;t+=gridDim.x){
    for(int w=threadIdx.x;w<TK;w+=blockDim.x) buf[w]=0;
    __syncthreads();
    u64 kb=t*TK; tile_items(buf,kb,it,threadIdx.x,2*nit,blockDim.x);
    __syncthreads();
    u64 nw=K-kb; if(nw>TK) nw=TK;
    for(int w=threadIdx.x;w<(int)nw;w+=blockDim.x) acc[kb+w]=buf[w];
    __syncthreads();
  }
}
__global__ void k_items(u32* acc,const Item* it,int nit,u64 K){
  int i=blockIdx.x*blockDim.x+threadIdx.x; if(i>=2*nit) return; item_body(acc,it[i>>1],i&1,K);
}
__global__ void k_big(u32* acc,const u32* rl,u64 i0,u64 nr,Par P){
  u64 i=i0+(u64)blockIdx.x*blockDim.x+threadIdx.x; if(i>=nr) return; big_body(acc,rl[i],P);
}
__global__ void k_update(const u32* acc,const u32* pe,u64 np,Par P,float l2,uint8_t* st,uint8_t* amb,int fr,unsigned long long* cnt){
  u64 i=(u64)blockIdx.x*blockDim.x+threadIdx.x; if(i>=np) return;
  if(update_body(acc,pe[i],P,l2,st+i,amb+i,fr)) atomicAdd(cnt,1ull);
}
// window primes: composite marks on entries; thread per (sieving prime, segment)
__global__ void k_mark(u32* bits,const u32* sp,u64 nsp,u64 nseg,Par P){
  u64 id=(u64)blockIdx.x*blockDim.x+threadIdx.x; if(id>=nsp*nseg) return;
  mark_body(bits,sp[id/nseg],id%nseg,P);
}
__global__ void k_collect(const u32* bits,u64 nw,u64 NE,u32* pe,unsigned long long* cnt){
  u64 w=(u64)blockIdx.x*blockDim.x+threadIdx.x; if(w>=nw) return;
  u32 b=~bits[w];
  while(b){ int t=__ffs(b)-1; b&=b-1; u64 e=w*32+t; if(e<NE){ unsigned long long p=atomicAdd(cnt,1ull); pe[p]=(u32)e; } }
}
#endif

// ---------------- host helpers ----------------
static std::vector<u32> primes_upto(u64 N){ // simple segmented sieve, returns primes <= N (N < 2^32)
  std::vector<u32> out; u64 s=(u64)sqrtl((long double)N)+1;
  std::vector<uint8_t> small(s+1,1); std::vector<u32> base;
  for(u64 i=2;i<=s;i++) if(small[i]){ base.push_back((u32)i); for(u64 k=i*i;k<=s;k+=i) small[k]=0; }
  const u64 S=1<<22; std::vector<uint8_t> seg(S);
  for(u64 lo=2;lo<=N;lo+=S){ u64 hi=std::min(N,lo+S-1); std::fill(seg.begin(),seg.end(),1);
    for(u32 p:base){ u64 pp=(u64)p*p; if(pp>hi) break; u64 st=std::max(pp,((lo+p-1)/p)*p); for(u64 k=st;k<=hi;k+=p) seg[k-lo]=0; }
    for(u64 i=lo;i<=hi;i++) if(seg[i-lo]) out.push_back((u32)i); }
  return out;
}
static u64 pw(u64 a,u64 e,u64 m){ u64 r=1%m; a%=m; while(e){ if(e&1) r=(u64)((u128)r*a%m); a=(u64)((u128)a*a%m); e>>=1;} return r; }
static long long sqrt_host(u64 a,u64 p){ a%=p; if(!a) return 0; if(pw(a,(p-1)/2,p)!=1) return -1;
  if(p%4==3) return pw(a,(p+1)/4,p);
  u64 q=p-1; int s=0; while(!(q&1)){q>>=1;s++;} u64 z=2; while(pw(z,(p-1)/2,p)!=p-1) z++;
  u64 M=s,c=pw(z,q,p),t=pw(a,q,p),R=pw(a,(q+1)/2,p);
  while(t!=1){ u64 i=0,tt=t; while(tt!=1){tt=(u64)((u128)tt*tt%p);i++;} u64 b=c; for(u64 k=0;k+1<M-i;k++) b=(u64)((u128)b*b%p);
    M=i; c=(u64)((u128)b*b%p); t=(u64)((u128)t*c%p); R=(u64)((u128)R*b%p); }
  return R;
}
static u64 invmod(u64 a,u64 m){ i128 g0=m,g1=a%m,x0=0,x1=1; while(g1){ i128 q=g0/g1,t=g0-q*g1; g0=g1; g1=t; t=x0-q*x1; x0=x1; x1=t; } x0%=(i128)m; if(x0<0) x0+=m; return (u64)x0; }
// items for primes 37 <= r <= 65536 with all powers r^k <= min(nmax, 2^62)
static void build_items(const std::vector<u32>& pr,int j,u64 B6,u64 K,long double nmax,std::vector<Item>& small,std::vector<Item>& large){
  small.clear(); large.clear();
  for(u32 r:pr){ if(r<37) continue; if(r>65536) break;
    u64 a=(u64)(((i64)(-j)%(i64)r+r)%r); long long s=sqrt_host(a,r); if(s<0) continue;
    u32 lg=(u32)(log2((double)r)*SC+0.5);
    u64 roots[2]={(u64)s,(u64)(r-s)}; u64 m=r;
    while(true){
      for(int t=0;t<2;t++){ Item I; I.m=m; I.lg=lg; I.pad=0; u64 inv6=inv6mod(m);
        bool any=false; for(int c=0;c<2;c++){ I.k0[c]=k0of(roots[t],m,B6,c?7:5,inv6); if(I.k0[c]<K) any=true; }
        if(!any) continue; if(m<=TK) small.push_back(I); else large.push_back(I); }
      if((long double)m*r>nmax || (long double)m*r>4.0e18L) break;
      u64 m2=m*r;
      for(int t=0;t<2;t++){ u64 rho=roots[t]; u128 f=((u128)rho*rho+(u128)m2*64+(i128)j)%m2;
        u64 inv=invmod((2*rho)%m2,m2); roots[t]=(u64)(((u128)rho+m2-(u64)((u128)(u64)f*inv%m2))%m2); }
      m=m2;
    }
  }
}

int main(int argc,char** argv){
  if(argc<3){ fprintf(stderr,"usage: %s X0 X1 [J=31] [WREP=16] [out=cand.txt]\n",argv[0]); return 1; }
  u64 X0=strtoull(argv[1],0,10), X1=strtoull(argv[2],0,10);
  int J= argc>3? atoi(argv[3]):31; int WREP= argc>4? atoi(argv[4]):16; const char* outn= argc>5? argv[5]:"cand.txt";
  if(J>40) J=40;
  auto T0=std::chrono::steady_clock::now();
  auto el=[&](){ return std::chrono::duration<double>(std::chrono::steady_clock::now()-T0).count(); };
  Par P; P.B6=(X0/6)*6; if(P.B6+5<1000) { fprintf(stderr,"X0 too small\n"); return 1; }
  P.K=(X1-P.B6)/6+1; P.NE=2*P.K;
  if(P.NE>=(1ull<<32)) { fprintf(stderr,"window too large (entries %llu >= 2^32)\n",(unsigned long long)P.NE); return 1; }
  u64 xmin=P.B6+5, xmax=xof(P.NE-1,P.B6);
  u64 Rmax=std::min<u64>(xmin,4294967295ull);
  if((long double)Rmax*Rmax*1.0L < (long double)xmax) { fprintf(stderr,"need Rmax^2 > xmax\n"); return 1; }
  float log2R2=(float)(2*log2((double)Rmax));
  long double nmax=(long double)xmax*xmax+J;
  fprintf(stderr,"window x in [%llu,%llu], entries %llu, Rmax %llu, J %d\n",(unsigned long long)xmin,(unsigned long long)xmax,(unsigned long long)P.NE,(unsigned long long)Rmax,J);
  std::vector<u32> pr=primes_upto(Rmax);
  size_t ib=std::lower_bound(pr.begin(),pr.end(),65537u)-pr.begin();
  u64 nbig=pr.size()-ib;
  fprintf(stderr,"sieving primes %zu (big %llu) [%.1fs]\n",pr.size(),(unsigned long long)nbig,el());
  u64 NW=P.K; // acc words (2 entries each)
  u64 ntiles=(P.K+TK-1)/TK;
  std::vector<u32> pe; u64 np=0;
  // sieving primes for window primality: 5 <= r <= sqrt(xmax)
  u64 sq=(u64)sqrtl((long double)xmax)+1; std::vector<u32> sp; for(u32 r:pr){ if(r<5) continue; if(r>sq) break; sp.push_back(r); }
  if(sq>Rmax){ fprintf(stderr,"sqrt(xmax) > Rmax\n"); return 1; }
#ifdef __CUDACC__
  u32 *d_acc,*d_big,*d_pe,*d_bits,*d_sp; Item* d_it; uint8_t *d_L,*d_R,*d_amb; unsigned long long* d_cnt;
  CK(cudaMalloc(&d_acc,NW*4)); CK(cudaMalloc(&d_cnt,8));
  { u64 nbw=(P.NE+31)/32; CK(cudaMalloc(&d_bits,nbw*4)); CK(cudaMemset(d_bits,0,nbw*4));
    CK(cudaMalloc(&d_sp,sp.size()*4)); CK(cudaMemcpy(d_sp,sp.data(),sp.size()*4,cudaMemcpyHostToDevice));
    u64 nseg=(P.K+SEG-1)/SEG; u64 tot=sp.size()*nseg;
    k_mark<<<(tot+255)/256,256>>>(d_bits,d_sp,sp.size(),nseg,P); CK(cudaGetLastError());
    CK(cudaMemset(d_cnt,0,8));
    u64 cap=(u64)(1.2*(double)P.NE*3/ log((double)xmin))+1000000; CK(cudaMalloc(&d_pe,cap*4));
    k_collect<<<(nbw+255)/256,256>>>(d_bits,nbw,P.NE,d_pe,d_cnt); CK(cudaDeviceSynchronize());
    unsigned long long c; CK(cudaMemcpy(&c,d_cnt,8,cudaMemcpyDeviceToHost)); np=c; if(np>cap){fprintf(stderr,"prime cap overflow\n");return 1;}
    CK(cudaFree(d_bits)); CK(cudaFree(d_sp)); }
  CK(cudaMalloc(&d_big,nbig*4)); CK(cudaMemcpy(d_big,pr.data()+ib,nbig*4,cudaMemcpyHostToDevice));
  CK(cudaMalloc(&d_L,np)); CK(cudaMalloc(&d_R,np)); CK(cudaMalloc(&d_amb,np));
  CK(cudaMemset(d_L,0,np)); CK(cudaMemset(d_R,0,np)); CK(cudaMemset(d_amb,0,np));
  CK(cudaMalloc(&d_it,sizeof(Item)*200000));
#else
  std::vector<u32> acc(NW);
  { u64 nbw=(P.NE+31)/32; std::vector<u32> bits(nbw,0); u64 nseg=(P.K+SEG-1)/SEG;
    #pragma omp parallel for schedule(dynamic,1)
    for(long long id=0;id<(long long)(sp.size()*nseg);id++) mark_body(bits.data(),sp[id/nseg],id%nseg,P);
    for(u64 w=0;w<nbw;w++){ u32 b=~bits[w]; while(b){ int t=__builtin_ctz(b); b&=b-1; u64 e=w*32+t; if(e<P.NE) pe.push_back((u32)e); } }
    np=pe.size(); }
  std::vector<uint8_t> L(np,0),R(np,0),amb(np,0);
#endif
  fprintf(stderr,"window primes %llu [%.1fs]\n",(unsigned long long)np,el());
  std::vector<Item> small,large;
  for(int side=0;side<2;side++){
    for(int aj=1;aj<=J;aj++){
      int j= side==0? aj : -aj; P.j=j;
      int sq_=0; if(side==1){ int s=(int)llround(sqrt((double)aj)); if(s*s==aj && (s&1)) sq_=1; } // p^2-a^2 = (p-a)(p+a) is p-smooth for odd a
      unsigned long long ext=0;
      if(!sq_){
        build_items(pr,j,P.B6,P.K,nmax,small,large);
#ifdef __CUDACC__
        std::vector<Item> all(small); all.insert(all.end(),large.begin(),large.end());
        if(all.size()>200000){fprintf(stderr,"too many items\n");return 1;}
        CK(cudaMemcpy(d_it,all.data(),sizeof(Item)*all.size(),cudaMemcpyHostToDevice));
        // launches are chunked so no kernel runs long (Windows/WSL watchdog)
        for(u64 t0=0;t0<ntiles;t0+=16384){ u64 t1=std::min<u64>(ntiles,t0+16384);
          k_tile<<<(unsigned)(t1-t0),256>>>(d_acc,d_it,(int)small.size(),t0,t1,P.K); CK(cudaGetLastError()); CK(cudaDeviceSynchronize()); }
        if(large.size()){ k_items<<<(2*large.size()+255)/256,256>>>(d_acc,d_it+small.size(),(int)large.size(),P.K); CK(cudaGetLastError()); CK(cudaDeviceSynchronize()); }
        for(u64 i0=0;i0<nbig;i0+=(1ull<<23)){ u64 n1=std::min<u64>(nbig,i0+(1ull<<23));
          k_big<<<(unsigned)((n1-i0+255)/256),256>>>(d_acc,d_big,i0,n1,P); CK(cudaGetLastError()); CK(cudaDeviceSynchronize()); }
#else
        #pragma omp parallel
        { std::vector<u32> buf(TK);
          #pragma omp for schedule(dynamic,16)
          for(long long t=0;t<(long long)ntiles;t++){ std::fill(buf.begin(),buf.end(),0); u64 kb=(u64)t*TK;
            for(size_t i=0;i<2*small.size();i++){ const Item& I=small[i>>1]; int c=i&1; u64 m=I.m; u64 off=(I.k0[c]+m-(kb%m))%m; u32 add=I.lg<<(16*c);
              for(u64 k=off;k<TK;k+=m) buf[k]+=add; }
            u64 nw=std::min<u64>(TK,P.K-kb); for(u64 w=0;w<nw;w++) acc[kb+w]=buf[w]; } }
        #pragma omp parallel for schedule(dynamic,1)
        for(long long i=0;i<(long long)(2*large.size());i++) item_body(acc.data(),large[i>>1],i&1,P.K);
        #pragma omp parallel for schedule(dynamic,4096)
        for(long long i=0;i<(long long)nbig;i++) big_body(acc.data(),pr[ib+i],P);
#endif
      }
#ifdef __CUDACC__
      CK(cudaMemset(d_cnt,0,8));
      k_update<<<(np+255)/256,256>>>(d_acc,d_pe,np,P,log2R2,side==0? d_R:d_L,d_amb,sq_,d_cnt);
      CK(cudaDeviceSynchronize()); CK(cudaMemcpy(&ext,d_cnt,8,cudaMemcpyDeviceToHost));
#else
      #pragma omp parallel for reduction(+:ext)
      for(long long i=0;i<(long long)np;i++){ uint8_t* st= side==0? &R[i]:&L[i]; ext+=update_body(acc.data(),pe[i],P,log2R2,st,&amb[i],sq_); }
#endif
      fprintf(stderr,"j=%+d extended %llu [%.1fs]\n",j,ext,el());
      if(ext==0) break;
    }
  }
#ifdef __CUDACC__
  pe.resize(np); std::vector<uint8_t> L(np),R(np),amb(np);
  CK(cudaMemcpy(pe.data(),d_pe,np*4,cudaMemcpyDeviceToHost));
  CK(cudaMemcpy(L.data(),d_L,np,cudaMemcpyDeviceToHost)); CK(cudaMemcpy(R.data(),d_R,np,cudaMemcpyDeviceToHost)); CK(cudaMemcpy(amb.data(),d_amb,np,cudaMemcpyDeviceToHost));
#endif
  long hist[100]={0}; FILE* fo=fopen(outn,"a");
  fprintf(fo,"# window %llu %llu J=%d primes=%llu\n",(unsigned long long)X0,(unsigned long long)X1,J,(unsigned long long)np);
  for(u64 i=0;i<np;i++){ u64 x=xof(pe[i],P.B6); if(x<X0||x>X1) continue; int w=L[i]+R[i]; hist[w]++;
    if(w>=WREP) fprintf(fo,"%llu %d %d %d%s\n",(unsigned long long)x,L[i],R[i],w,amb[i]?" amb":""); }
  for(int w=0;w<100;w++) if(hist[w]) fprintf(fo,"# hist w=%d %ld\n",w,hist[w]);
  fclose(fo);
  for(int w=0;w<100;w++) if(hist[w]) fprintf(stderr,"w=%d count=%ld\n",w,hist[w]);
  fprintf(stderr,"done [%.1fs]\n",el());
  return 0;
}
