// Exact search for long p-smooth runs around p^2 (Erdos #382), CPU reference.
// For every prime p in [X0,X1] and every offset j in [-J,J], decides exactly (log sieve
// over ALL primes r <= p, with prime powers) whether p^2+j is p-smooth.
// Output: for each p with run width >= WMIN: p, left, right, width.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cmath>
#include <vector>
#include <cstring>
typedef unsigned __int128 u128; typedef uint64_t u64; typedef int64_t i64;
static u64 mulmod(u64 a,u64 b,u64 m){return (u64)((u128)a*b%m);}
static u64 powmod(u64 a,u64 e,u64 m){u64 r=1%m;a%=m;while(e){if(e&1)r=mulmod(r,a,m);a=mulmod(a,a,m);e>>=1;}return r;}
static long long sqrtmod(u64 a,u64 p){ // p odd prime, returns -1 if non-residue
  a%=p; if(a==0) return 0;
  if(powmod(a,(p-1)/2,p)!=1) return -1;
  if(p%4==3) return powmod(a,(p+1)/4,p);
  u64 q=p-1; int s=0; while(!(q&1)){q>>=1;s++;}
  u64 z=2; while(powmod(z,(p-1)/2,p)!=p-1) z++;
  u64 M=s, c=powmod(z,q,p), t=powmod(a,q,p), R=powmod(a,(q+1)/2,p);
  while(t!=1){ u64 i=0,tt=t; while(tt!=1){tt=mulmod(tt,tt,p);i++;}
    u64 b=c; for(u64 k=0;k<M-i-1;k++) b=mulmod(b,b,p);
    M=i; c=mulmod(b,b,p); t=mulmod(t,c,p); R=mulmod(R,b,p);}
  return R;
}
int main(int argc,char**argv){
  u64 X0=strtoull(argv[1],0,10), X1=strtoull(argv[2],0,10); int J=atoi(argv[3]); int WMIN=atoi(argv[4]);
  const double SC=512.0;
  // primes up to X1
  std::vector<uint8_t> comp(X1+1,0); std::vector<u64> pr;
  for(u64 i=2;i<=X1;i++){ if(!comp[i]){pr.push_back(i); if(i*i<=X1) for(u64 k=i*i;k<=X1;k+=i) comp[k]=1;} }
  std::vector<u64> px; for(u64 p:pr) if(p>=X0 && p>=37) px.push_back(p);
  size_t NP=px.size(); fprintf(stderr,"primes r: %zu, target p: %zu\n",pr.size(),NP);
  u64 base=X0|1; if(base<37) base=37; // odd x from base
  size_t NI=(X1-base)/2+1; std::vector<uint16_t> acc(NI);
  std::vector<u64> mask(NP,0);
  double maxn=(double)X1*X1+J;
  for(int j=-J;j<=J;j++){ if(j==0) continue;
    std::fill(acc.begin(),acc.end(),0);
    for(u64 r:pr){ if(r<=31) continue; // small primes handled directly
      u64 a=(u64)((i64)(r) - ((i64)j%(i64)r))%r; // a = -j mod r
      long long s=sqrtmod(a,r); if(s<0) continue; // r does not divide x^2+j (r>31 so r !| j)
      uint16_t lg=(uint16_t)llround(log2((double)r)*SC);
      u64 roots[2]={(u64)s,(r-(u64)s)%r}; int nr=(s==0)?1:2; // s==0 impossible since r!|j
      u64 m=r;
      while(true){
        for(int t=0;t<nr;t++){ u64 rho=roots[t]; u64 x=rho; // smallest x>=max(r,base) odd, x=rho mod m
          u64 lo = r>base? r: base; if(x<lo){ x += ((lo-x+m-1)/m)*m; }
          if(!(x&1)) x+=m; // m odd
          for(;x<=X1;x+=2*m) acc[(x-base)/2]+=lg;
        }
        if((double)m*r > maxn) break;
        // Hensel lift roots mod m -> mod m*r
        u64 m2=m*r;
        for(int t=0;t<nr;t++){ u64 rho=roots[t];
          // f(rho)=rho^2+j ; rho_new = rho - f(rho)*inv(2rho) mod m2
          i64 f=(i64)(( (u128)rho*rho + (u128)(i64)(J+0) ) - (u128)(J+0)); (void)f;
          u128 fr=(u128)rho*rho; long long fj; // compute (rho^2+j) mod m2 exactly
          u64 fv = (u64)(( fr + (u128)m2*64 + (i64)j ) % m2);
          u64 inv2r = powmod((2*rho)%m2, 0,1); (void)inv2r;
          // inverse of 2rho mod r suffices via Newton: use extended Euclid mod m2
          i64 g0=m2,g1=(2*rho)%m2,x0=0,x1=1; while(g1){i64 q=g0/g1; i64 t2=g0-q*g1; g0=g1; g1=t2; t2=x0-q*x1; x0=x1; x1=t2;}
          u64 inv=(u64)((x0%(i64)m2+(i64)m2)%(i64)m2);
          u64 nrho=(rho + m2 - mulmod(fv,inv,m2))%m2; roots[t]=nrho; (void)fj;
        }
        m=m2;
      }
    }
    // direct small primes and final decision for prime x
    for(size_t k=0;k<NP;k++){ u64 x=px[k]; u128 n=(u128)x*x + (i64)j; size_t idx=(x-base)/2;
      double lgs=acc[idx];
      static const int sp[]={2,3,5,7,11,13,17,19,23,29,31};
      for(int q:sp){ if((u64)q>x) break; while(n%q==0){ n/=q; lgs+=log2((double)q)*SC; } }
      double tgt=log2((double)((u128)x*x+(i64)j))*SC;
      if(lgs >= tgt - 128) mask[k] |= (1ULL<<(j+J));
    }
    fprintf(stderr,"j=%d done\n",j);
  }
  long hist[80]={0};
  for(size_t k=0;k<NP;k++){ u64 m=mask[k]|(1ULL<<J); int L=0,R=0;
    while(L<J && (m>>(J-L-1)&1)) L++; while(R<J && (m>>(J+R+1)&1)) R++;
    int w=L+R; hist[w]++;
    if(w>=WMIN) printf("p=%llu L=%d R=%d w=%d%s\n",(unsigned long long)px[k],L,R,w,(L==J||R==J)?" (edge!)":"");
  }
  for(int w=0;w<2*J;w++) if(hist[w]) fprintf(stderr,"w=%d count=%ld\n",w,hist[w]);
}
