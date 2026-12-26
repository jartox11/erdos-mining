// Erdos #454: strict records of M_n = min_{0<i<n} (p_{n+i} + p_{n-i} - 2 p_n), n <= N.
// Engine A. Phase 1: segmented sieve by chunks, local window test (i <= W), exact subsamples
// of the prime list every SUB primes. Phase 2: exact evaluation of every window candidate over
// all 0<i<n, skipping a block of offsets only when a rigorous lower bound from exact
// subsampled primes shows it cannot lower the current minimum.
// Usage: m454a N T W [threads] [workdir]   (resumable: phase-1 chunks are appended to workdir/p1.bin)
#include <bits/stdc++.h>
#include <omp.h>
#include <unistd.h>
using namespace std;
typedef uint64_t u64; typedef int64_t i64; typedef uint32_t u32;
static vector<u32> base;
static const u64 C = 1ULL<<28, MG = 1ULL<<22, SUB = 8192, B = 65536;

static void make_base(u64 lim){
  vector<char> s(lim+1,1); s[0]=s[1]=0;
  for(u64 i=2;i*i<=lim;i++) if(s[i]) for(u64 j=i*i;j<=lim;j+=i) s[j]=0;
  for(u64 i=3;i<=lim;i++) if(s[i]) base.push_back((u32)i);
}
// all primes in [lo,hi), appended in increasing order
static void seg_primes(u64 lo, u64 hi, vector<u64>& out){
  if(lo<=2 && 2<hi) out.push_back(2);
  u64 a = max<u64>(lo,3) | 1;
  if(a>=hi) return;
  u64 nodd = (hi - a + 1)/2;
  vector<u64> bits((nodd+63)/64, ~0ULL);
  static const u32 SMALLP=1u<<16; static const u64 BLK=1ULL<<18;
  vector<u64> nxt; vector<u32> sp;
  size_t t=0;
  for(; t<base.size(); ++t){
    u32 p=base[t]; u64 pp=(u64)p*p; if(pp>=hi) break;
    u64 st = pp>=a ? pp : ((a+p-1)/p)*p;
    if(!(st&1)) st+=p;
    u64 j0=(st-a)/2;
    if(p<SMALLP){ sp.push_back(p); nxt.push_back(j0); }
    else for(u64 j=j0; j<nodd; j+=p) bits[j>>6] &= ~(1ULL<<(j&63));
  }
  for(u64 b0=0;b0<nodd;b0+=BLK){ u64 b1=min(nodd,b0+BLK);
    for(size_t r=0;r<sp.size();++r){ u64 j=nxt[r]; u64 p=sp[r]; for(;j<b1;j+=p) bits[j>>6] &= ~(1ULL<<(j&63)); nxt[r]=j; } }
  size_t nw=bits.size();
  for(size_t w=0; w<nw; ++w){
    u64 x=bits[w];
    if(w==nw-1 && (nodd&63)) x &= (1ULL<<(nodd&63))-1;
    while(x){ int b=__builtin_ctzll(x); out.push_back(a+2*((((u64)w)<<6)+b)); x&=x-1; }
  }
}
struct Cand{ u64 j, l, p; i64 m; u64 am; };
int main(int argc,char**argv){
  if(argc<4){fprintf(stderr,"usage: N T W [threads] [dir]\n");return 1;}
  u64 N=strtoull(argv[1],0,10); i64 T=atoll(argv[2]); u64 W=strtoull(argv[3],0,10);
  int th = argc>4? atoi(argv[4]) : omp_get_max_threads();
  string dir = argc>5? argv[5] : ".";
  omp_set_num_threads(th);
  double K=2.0*N+10; double lk=log(K);
  u64 X = (u64)(K*(lk+log(lk)-0.9484)) + 100000000ULL; // Dusart: p_k < k(ln k + ln ln k - 0.9484), k>=39017
  if(K<40000) X=1000000;
  u64 nch = (X + C - 1)/C;
  make_base((u64)sqrtl((long double)(nch*C+MG))+10);
  fprintf(stderr,"N=%llu T=%lld W=%llu X=%llu chunks=%llu threads=%d base=%zu\n",(unsigned long long)N,(long long)T,(unsigned long long)W,(unsigned long long)X,(unsigned long long)nch,th,base.size());
  if(W+1 > 100000){fprintf(stderr,"W too large for margin\n");return 1;}
  // ---- resume
  vector<u64> cnt(nch,0); vector<vector<u64>> sub(nch); vector<char> done(nch,0); vector<Cand> cands;
  string p1=dir+"/p1.bin";
  { FILE*f=fopen(p1.c_str(),"rb");
    if(f){ u64 h[4]; long good=0;
      while(fread(h,8,4,f)==4){
        if(h[2]>(1ULL<<24) || h[3]>(1ULL<<24)) break;
        u64 j=h[0]; vector<u64> s(h[2]); vector<Cand> cc(h[3]);
        if(fread(s.data(),8,h[2],f)!=h[2]) break;
        if(h[3] && fread(cc.data(),sizeof(Cand),h[3],f)!=h[3]) break;
        good=ftell(f);
        if(j<nch && !done[j]){ done[j]=1; cnt[j]=h[1]; sub[j]=s; for(auto&c:cc) cands.push_back(c);} }
      fclose(f);
      if(truncate(p1.c_str(),good)!=0){perror("truncate");return 1;} } }
  u64 nd=0; for(auto d:done) nd+=d;
  fprintf(stderr,"resume: %llu chunks done\n",(unsigned long long)nd);
  FILE* fo=fopen(p1.c_str(),"ab"); if(!fo){perror("p1");return 1;}
  double t0=omp_get_wtime(); u64 prog=nd;
  // ---- phase 1
  #pragma omp parallel for schedule(dynamic,1)
  for(i64 jj=0; jj<(i64)nch; ++jj){
    u64 j=jj; if(done[j]) continue;
    u64 a=j*C, b=a+C; u64 lo = a>MG? a-MG : 0;
    vector<u64> P; P.reserve((b+MG-lo)/20);
    seg_primes(lo,b+MG,P);
    u64 s = lower_bound(P.begin(),P.end(),a)-P.begin();
    u64 e = lower_bound(P.begin(),P.end(),b)-P.begin();
    if((a>0 && s<W+1) || P.size()-e < W+1){ fprintf(stderr,"margin too small at chunk %llu\n",(unsigned long long)j); abort(); }
    vector<u64> ss; for(u64 k=s;k<e;k+=SUB) ss.push_back(P[k]);
    vector<Cand> cc;
    for(u64 k=s;k<e;++k){
      i64 pk=P[k]; u64 lim = min<u64>(W, k); // at chunk 0, k = n-1, so i<n means i<=k
      i64 m=INT64_MAX; u64 am=0; bool cand=true;
      for(u64 i=1;i<=lim;++i){ i64 v=(i64)(P[k+i]+P[k-i])-2*pk; if(v<=T){cand=false;break;} if(v<m){m=v;am=i;} }
      if(cand) cc.push_back({j,k-s,(u64)pk,m,am});
    }
    #pragma omp critical
    {
      u64 h[4]={j,e-s,ss.size(),cc.size()};
      fwrite(h,8,4,fo); fwrite(ss.data(),8,ss.size(),fo); if(cc.size()) fwrite(cc.data(),sizeof(Cand),cc.size(),fo); fflush(fo);
      cnt[j]=e-s; sub[j]=ss; for(auto&c:cc) cands.push_back(c); done[j]=1; prog++;
      if(prog%256==0) fprintf(stderr,"phase1 %llu/%llu chunks, %.0f s, cands %zu\n",(unsigned long long)prog,(unsigned long long)nch,omp_get_wtime()-t0,cands.size());
    }
  }
  fclose(fo);
  fprintf(stderr,"phase1 done %.0f s, candidates %zu\n",omp_get_wtime()-t0,cands.size());
  // ---- global offsets: off[j] = global (1-based) index of first prime >= j*C
  vector<u64> off(nch+1); off[0]=1; for(u64 j=0;j<nch;j++) off[j+1]=off[j]+cnt[j];
  u64 total=off[nch]-1;
  fprintf(stderr,"primes below %llu: %llu\n",(unsigned long long)(nch*C),(unsigned long long)total);
  if(total < 2*N+2){ fprintf(stderr,"not enough primes sieved\n"); return 1; }
  auto chunk_of=[&](u64 g)->u64{ return (u64)(upper_bound(off.begin(),off.end(),g)-off.begin())-1; };
  // exact prime at the subsample point at or below index g: returns (index, prime)
  auto subpt=[&](u64 g)->pair<u64,u64>{ u64 j=chunk_of(g); u64 l=g-off[j]; u64 t=l/SUB; return {off[j]+t*SUB, sub[j][t]}; };
  // exact primes p_g .. p_{g+len-1}
  auto primes_from=[&](u64 g, u64 len, vector<u64>& out){
    auto [g0,q0]=subpt(g); out.clear(); vector<u64> tmp; u64 lo=q0; u64 need=(g-g0)+len; u64 w=max<u64>(need*40,1<<20);
    while(tmp.size()<need){ seg_primes(lo,lo+w,tmp); lo+=w; }
    out.assign(tmp.begin()+(g-g0), tmp.begin()+(g-g0)+len);
  };
  // ---- phase 2
  vector<Cand> cs; for(auto&c:cands){ u64 n=off[c.j]+c.l; if(n<=N && n>=2) cs.push_back(c);} 
  sort(cs.begin(),cs.end(),[&](const Cand&x,const Cand&y){return off[x.j]+x.l < off[y.j]+y.l;});
  fprintf(stderr,"phase2: %zu candidates with n<=N\n",cs.size());
  vector<u64> nn(cs.size()); vector<i64> mm(cs.size()); vector<u64> amm(cs.size()); vector<u64> expl(cs.size()); vector<char> full(cs.size(),0);
  double t1=omp_get_wtime();
  i64 best=T; // running strict prefix maximum of exact M_n over processed candidates
  printf("# N=%llu T=%lld W=%llu candidates=%zu\n",(unsigned long long)N,(long long)T,(unsigned long long)W,cs.size());
  const size_t BAT=512;
  for(size_t q0=0;q0<cs.size();q0+=BAT){
    size_t q1=min(cs.size(),q0+BAT); i64 thr=best;
    #pragma omp parallel for schedule(dynamic,1)
    for(i64 q=q0;q<(i64)q1;++q){
      u64 n=off[cs[q].j]+cs[q].l; i64 pn=cs[q].p; i64 m=cs[q].m; u64 am=cs[q].am; u64 ex=0;
      vector<u64> R,L;
      for(u64 Lo=W+1; Lo<=n-1 && m>thr; Lo+=B){
        u64 U=min<u64>(Lo+B-1,n-1);
        i64 lb=(i64)(subpt(n+Lo).second + subpt(n-U).second) - 2*pn;
        if(lb>=m) continue;
        ex++;
        u64 len=U-Lo+1; primes_from(n+Lo,len,R); primes_from(n-U,len,L); // L[t] = p_{n-U+t}
        for(u64 t=0;t<len;++t){ u64 i=Lo+t; i64 v=(i64)(R[t]+L[len-1-t])-2*pn; if(v<m){m=v;am=i;} }
      }
      nn[q]=n; mm[q]=m; amm[q]=am; expl[q]=ex; full[q]= (m>thr);
    }
    // within the batch, thr <= best so every n with M_n > (running max) was computed exactly
    for(size_t q=q0;q<q1;++q) if(full[q] && mm[q]>best){ best=mm[q];
      printf("RECORD n=%llu p=%llu M=%lld i=%llu blocks=%llu\n",(unsigned long long)nn[q],(unsigned long long)cs[q].p,(long long)mm[q],(unsigned long long)amm[q],(unsigned long long)expl[q]); fflush(stdout); }
    fprintf(stderr,"phase2 %zu/%zu, best %lld, %.0f s\n",q1,cs.size(),(long long)best,omp_get_wtime()-t1);
  }
  fprintf(stderr,"phase2 done %.0f s\n",omp_get_wtime()-t1);
  return 0;
}
