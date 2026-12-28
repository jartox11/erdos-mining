// Engine B (independent): integer only. For each squarefree b (Mobius-free test by trial on primes), a range from exact
// integer roots: a^2 b^3 > L^2  and a^2 b^3 < R^2 ; n = isqrt(a^2 b^3) computed by integer Newton. Window counts.
// usage: e942b L R threads  -> prints hist and n with count>=11
#include <bits/stdc++.h>
#include <omp.h>
using namespace std; typedef unsigned long long u64; typedef __uint128_t u128;
static u128 isq(u128 x){ if(x<2)return x; u128 r=x; int bits=0; for(u128 t=x;t;t>>=1)bits++; r=(u128)1<<((bits+1)/2); // >= sqrt
  while(true){u128 y=(r+x/r)/2; if(y>=r)return r; r=y;} }
int main(int c,char**v){u64 L=strtoull(v[1],0,10),R=strtoull(v[2],0,10);omp_set_num_threads(atoi(v[3]));
 u128 L2=(u128)L*L,R2=(u128)R*R; u64 B=1; while((u128)(B+1)*(B+1)*(B+1)<R2)B++;
 vector<int> pr; {vector<char> c(70000,0);for(int i=2;i<70000;i++)if(!c[i]){pr.push_back(i);for(int j=2*i;j<70000;j+=i)c[j]=1;}}
 u64 W=R-L; vector<unsigned short> cnt(W,0);
 #pragma omp parallel for schedule(dynamic,256)
 for(u64 b=2;b<=B;b++){ u64 x=b; bool sf=true; for(int p:pr){ if((u64)p*p>x)break; if(x%((u64)p*p)==0){sf=false;break;} if(x%p==0)x/=p;} if(!sf)continue;
   u128 b3=(u128)b*b*b; // a^2 > L^2/b3  -> a >= isq(L2/b3)+.. ; iterate a from amin while a^2 b3 < R2
   u128 a=isq(L2/b3); if(a==0)a=1; while(a>1 && (a-1)*(a-1)*b3>L2)a--; while(a*a*b3<=L2)a++;
   for(;a*a*b3<R2;a++){ u128 m=a*a*b3; u64 n=(u64)isq(m); if(n>=L&&n<R){
      #pragma omp atomic
      cnt[n-L]++; } } }
 array<u64,32> h{}; for(u64 i=0;i<W;i++){h[min<int>(cnt[i],31)]++;}
 printf("hist");for(int k=0;k<16;k++)printf(" %llu",h[k]);printf("\n");for(u64 i=0;i<W;i++)if(cnt[i]>=11)printf("n %llu %d\n",L+i,cnt[i]);}
