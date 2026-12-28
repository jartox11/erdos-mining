// b826.cpp - engine B for Erdos #826, sharp constant 2: find n with tau(n+k) <= 2k for all k>=1.
// Independent of a826.cpp. Usage: b826 Nlo Nhi L K threads mode(0=fast,1=exact) [donefile|-] [wheelprimes 5..7]
// Searches n in (Nlo, Nhi], n = 12m (forced for n>=100 by the lemma n+1, (n+2)/2 prime).
// Sieve: reject m if p | 12m+k for some k in {1,2,3,4,6} and prime 5 <= p <= L. Valid for n > 6 L^2 (see README).
// Then tests k = 1..K with rigorous lower bounds of tau (fast) or exact tau (exact mode).
// Prints every n passing all k<=K ("CAND"), and late first failures k>=24 ("LATE").
#include <bits/stdc++.h>
#include <omp.h>
using namespace std; typedef uint64_t u64; typedef __uint128_t u128; typedef int64_t i64; typedef uint32_t u32;

// ---------- Montgomery arithmetic (odd modulus < 2^63) ----------
struct Mont { u64 n, ni, r2;
  Mont(u64 n_):n(n_){ ni=n; for(int i=0;i<6;i++) ni*=2-n*ni; r2=(u64)(((u128)1<<64)%n); r2=(u64)((u128)r2*r2%n);} // ni = n^{-1} mod 2^64
  u64 red(u128 t) const { u64 m=(u64)t*(0-ni); u128 s=t+(u128)m*n; u64 r=(u64)(s>>64); // careful overflow: n<2^63 so fine
    return r>=n?r-n:r; }
  u64 to(u64 a) const { return red((u128)(a%n)*r2); }
  u64 mul(u64 a,u64 b) const { return red((u128)a*b); }
};
static bool is_prime(u64 n){
  if(n<2) return false;
  static const u64 sp[]={2,3,5,7,11,13,17,19,23,29,31,37};
  for(u64 p:sp){ if(n%p==0) return n==p; }
  if(n<1369) return true;
  Mont M(n); u64 d=n-1; int s=__builtin_ctzll(d); d>>=s;
  u64 one=M.to(1), mone=M.to(n-1);
  for(u64 a:sp){ u64 x=one, b=M.to(a); u64 e=d; while(e){ if(e&1) x=M.mul(x,b); b=M.mul(b,b); e>>=1; }
    if(x==one||x==mone) continue; bool comp=true; for(int i=1;i<s;i++){ x=M.mul(x,x); if(x==mone){comp=false;break;} }
    if(comp) return false; }
  return true;
}
static u64 isqrt(u64 x){ u64 r=(u64)sqrtl((long double)x); while(r*r>x) r--; while((r+1)*(r+1)<=x) r++; return r; }
static u64 gcdu(u64 a,u64 b){ while(b){ u64 t=a%b; a=b; b=t;} return a; }
static u64 rho(u64 n){ // n odd composite, returns nontrivial factor (Brent)
  if(n%2==0) return 2; Mont M(n);
  for(u64 c=1;;c++){ u64 cc=M.to(c); u64 y=M.to(2),x,g=1,q=M.to(1),ys; u64 r=1;
    auto f=[&](u64 v){ u64 t=M.mul(v,v)+cc; return t>=n?t-n:t; };
    do{ x=y; for(u64 i=0;i<r;i++) y=f(y); u64 k=0;
      do{ ys=y; for(u64 i=0;i<min((u64)128,r-k);i++){ y=f(y); q=M.mul(q, x>y?x-y:y-x);} g=gcdu(q,n); k+=128; } while(k<r && g==1);
      r<<=1; } while(g==1 && r < (1ull<<40));
    if(g==n){ do{ ys=f(ys); g=gcdu(x>ys?x-ys:ys-x,n);} while(g==1); }
    if(g!=n && g!=1) return g; }
}
static vector<u64> small_pr;
static void factor_rec(u64 n, map<u64,int>& f){ if(n==1) return; if(is_prime(n)){ f[n]++; return; }
  u64 r=isqrt(n); if(r*r==n){ map<u64,int> g; factor_rec(r,g); for(auto&kv:g) f[kv.first]+=2*kv.second; return; }
  u64 d=rho(n); factor_rec(d,f); factor_rec(n/d,f); }
static u64 tau_exact(u64 x){ u64 t=1; for(u64 p:small_pr){ if(p*p>x) break; if(x%p==0){ int e=0; while(x%p==0){x/=p;e++;} t*=e+1; } }
  if(x>1){ map<u64,int> f; factor_rec(x,f); for(auto&kv:f) t*=kv.second+1; } return t; }

// trial primes up to 1000 with fast divisibility (inverse mod 2^64)
struct DP { u64 p, inv, lim; };
static vector<DP> dps;
// lower bound of tau(x): exact on primes<=1000 part; cofactor c (no factor<=1000): 1 / 2 (prime or c<1e6) / >=3 square / >=4 nonsquare composite
// returns lb and flag exact
static u64 tau_lb(u64 x, u64 thr, bool& exact){ u64 t=1; { int a=__builtin_ctzll(x); x>>=a; t=a+1; if(t>thr){exact=false;return t;} }
  for(const DP& d:dps){ if(d.p*d.p>x) break; if(x*d.inv<=d.lim){ int e=0; do{ x*=d.inv; e++; } while(x*d.inv<=d.lim); t*=e+1; if(t>thr){exact=false;return t;} } }
  if(x==1){exact=true;return t;}
  if(x<1000000ull){exact=true; return 2*t;}               // no factor <=1000 and < 1000^2 -> prime
  if(2*t>thr){exact=false; return 2*t;}
  if(3*t<=thr && 4*t<=thr){ exact=false; return 2*t; }    // cannot reject even if composite: keep weak bound
  if(is_prime(x)){exact=true; return 2*t;}
  u64 r=isqrt(x); if(r*r==x){ exact=false; return 3*t; }
  exact=false; return 4*t;
}

int main(int argc,char**argv){
  if(argc<7){fprintf(stderr,"usage\n");return 1;}
  u64 Nlo=(u64)strtold(argv[1],0), Nhi=(u64)strtold(argv[2],0); u64 L=strtoull(argv[3],0,10); int K=atoi(argv[4]);
  int th=atoi(argv[5]); int mode=atoi(argv[6]); const char* donef = (argc>7 && strcmp(argv[7],"-"))?argv[7]:nullptr;
  omp_set_num_threads(th);
  if(Nlo < 6*L*L){ fprintf(stderr,"Nlo must be >= 6 L^2 = %llu\n",(unsigned long long)(6*L*L)); return 1; }
  { vector<char> c(L+1,1); for(u64 i=2;i<=L;i++) if(c[i]){ small_pr.push_back(i); for(u64 j=i*i;j<=L;j+=i) c[j]=0; } }
  if(L<1000){ fprintf(stderr,"L>=1000\n"); return 1; }
  for(u64 p:small_pr){ if(p>1000) break; if(p==2) continue; u64 inv=p; for(int i=0;i<6;i++) inv*=2-p*inv; dps.push_back({p,inv,(~0ull)/p}); }
  const int KS[5]={1,2,3,4,6};
  // wheel over 5..23
  const u64 wp[7]={5,7,11,13,17,19,23}; int NW=argc>8?atoi(argv[8]):7; u64 W=1; for(int i=0;i<NW;i++) W*=wp[i];
  auto inv_mod=[](u64 a,u64 p)->u64{ i64 t=0,nt=1,r=p,nr=a%p; while(nr){ i64 q=r/nr; i64 tmp=t-q*nt; t=nt; nt=tmp; tmp=r-q*nr; r=nr; nr=tmp;} if(t<0)t+=p; return t; };
  vector<u32> res; // r mod W with 12r+k not divisible by wheel primes
  { vector<vector<char>> bad(NW); for(int i=0;i<NW;i++){ u64 p=wp[i]; bad[i].assign(p,0); u64 i12=inv_mod(12,p); for(int k:KS) bad[i][(p - (k%p)*i12%p)%p]=1; }
    for(u64 r=0;r<W;r++){ bool ok=true; for(int i=0;i<NW&&ok;i++) if(bad[i][r%wp[i]]) ok=false; if(ok) res.push_back((u32)r); } }
  vector<u64> SP; for(u64 p:small_pr) if(p>wp[NW-1]) SP.push_back(p);
  size_t NP=SP.size();
  vector<u32> roots(NP*5), iW(NP);
  for(size_t i=0;i<NP;i++){ u64 p=SP[i]; u64 i12=inv_mod(12,p); iW[i]=inv_mod(W%p,p); for(int j=0;j<5;j++) roots[i*5+j]=(u32)((p - (KS[j]%p)*i12%p)%p); }
  u64 mlo = Nlo/12 + 1; u64 mhi = Nhi/12; // n=12m in (Nlo,Nhi]
  set<u32> done; if(donef){ FILE* f=fopen(donef,"r"); if(f){ unsigned a; while(fscanf(f,"%u",&a)==1) done.insert(a); fclose(f);} }
  FILE* fdone = donef? fopen(donef,"a"):nullptr;
  fprintf(stderr,"W=%llu residues=%zu sieve primes=%zu m in [%llu,%llu] done=%zu\n",(unsigned long long)W,res.size(),NP,(unsigned long long)mlo,(unsigned long long)mhi,done.size());
  const u64 BS=1<<21; // bits per block
  u64 g_surv=0, g_tup_prime=0, g_tup=0; vector<u64> g_ff(K+2,0); // first-fail histogram (by test order)
  double t0=omp_get_wtime(); u64 ndone=0;
  #pragma omp parallel
  { vector<u64> bits(BS/64); vector<u32> off(NP*5); vector<u64> ff(K+2,0); u64 surv=0,tupp=0,tup=0;
    #pragma omp for schedule(dynamic,1)
    for(size_t ri=0; ri<res.size(); ri++){
      if(done.count(ri)) continue;
      u64 r=res[ri]; if(mhi<r) { goto mark; }
      { u64 tlo = mlo>r ? (mlo-r+W-1)/W : 0; u64 thi=(mhi-r)/W; if(tlo>thi) goto mark;
      for(size_t i=0;i<NP;i++){ u64 p=SP[i]; u64 rp=r%p, tp=tlo%p; for(int j=0;j<5;j++){ u64 t0r=( (roots[i*5+j]+p-rp)%p )*iW[i]%p; off[i*5+j]=(u32)((t0r+p-tp)%p); } }
      for(u64 tb=tlo; tb<=thi; tb+=BS){ u64 len=min(BS,thi-tb+1); u64 nw=(len+63)/64; fill(bits.begin(),bits.begin()+nw,0);
        for(size_t i=0;i<NP;i++){ u32 p=(u32)SP[i]; for(int j=0;j<5;j++){ u64 x=off[i*5+j]; for(;x<len;x+=p) bits[x>>6]|=1ull<<(x&63); off[i*5+j]=(u32)(x-len); } }
        if(len%64) bits[nw-1]|= ~0ull<<(len%64);
        for(u64 w=0;w<nw;w++){ u64 z=~bits[w]; while(z){ int q=__builtin_ctzll(z); z&=z-1; u64 m=r+W*(tb+w*64+q); u64 n=12*m; surv++;
          int failk=0; bool allprime=true;
          if(mode==0){
            // forced k first
            for(int j=0;j<5 && !failk;j++){ int k=KS[j]; u64 x=n+k; int a=__builtin_ctzll(x); x>>=a; int b=0; while(x%3==0){x/=3;b++;} u64 ts=(u64)(a+1)*(b+1); u64 thr=2*k;
              if(x==1){ if(ts>thr) failk=k; continue; }
              if(2*ts>thr){failk=k;break;}
              if(is_prime(x)) continue; allprime=false;
              u64 s=isqrt(x); if(s*s==x){ if(3*ts>thr) failk=k; continue; }
              if(4*ts>thr) failk=k; }
            if(!failk){ tup++; if(allprime) tupp++;
              for(int k=5;k<=K;k++){ if(k==6) continue; bool ex; u64 lb=tau_lb(n+k,2*k,ex); if(lb>(u64)2*k){failk=k;break;} } }
          } else {
            for(int k=1;k<=K;k++){ bool ex; u64 lb=tau_lb(n+k,2*k,ex); if(lb>(u64)2*k){failk=k;break;} if(!ex){ u64 t=tau_exact(n+k); if(t>(u64)2*k){failk=k;break;} } }
            if(!failk || failk>6) tup++;
          }
          ff[failk? failk : K+1]++;
          if(!failk || failk>=24){
            #pragma omp critical
            { printf("%s n=%llu failk=%d\n", failk?"LATE":"CAND",(unsigned long long)n,failk); fflush(stdout); }
          }
        } }
      } }
      mark:
      if(fdone){
        #pragma omp critical
        { fprintf(fdone,"%zu\n",ri); fflush(fdone); ndone++; if(ndone%2000==0) fprintf(stderr,"progress %llu/%zu %.0fs\n",(unsigned long long)ndone,res.size(),omp_get_wtime()-t0); }
      }
    }
    #pragma omp critical
    { g_surv+=surv; g_tup+=tup; g_tup_prime+=tupp; for(int i=0;i<=K+1;i++) g_ff[i]+=ff[i]; }
  }
  fprintf(stderr,"DONE (%llu,%llu] L=%llu K=%d mode=%d sieve_survivors=%llu pass_forced=%llu pass_forced_allprime=%llu time=%.1fs\n",
    (unsigned long long)Nlo,(unsigned long long)Nhi,(unsigned long long)L,K,mode,(unsigned long long)g_surv,(unsigned long long)g_tup,(unsigned long long)g_tup_prime,omp_get_wtime()-t0);
  fprintf(stderr,"firstfail"); for(int k=1;k<=K+1;k++) if(g_ff[k]) fprintf(stderr," %d:%llu",k,(unsigned long long)g_ff[k]); fprintf(stderr,"\n");
}
