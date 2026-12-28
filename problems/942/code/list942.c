// list all (a,b), b squarefree>=2, with n^2 < a^2 b^3 < (n+1)^2  (pure 128-bit integer test)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
typedef unsigned __int128 u128; typedef unsigned long long u64;
int main(int c,char**v){u64 n=strtoull(v[1],0,10);u128 L=(u128)n*n,R=(u128)(n+1)*(n+1);
 u64 B=(u64)cbrtl((long double)R)+2;char*s=calloc(B+1,1);for(u64 p=2;p*p<=B;p++)for(u64 j=p*p;j<=B;j+=p*p)s[j]=1;for(u64 b=2;b<=B&&(u128)b*b*b<R;b++){if(s[b])continue;
  u128 b3=(u128)b*b*b;u64 a=(u64)sqrtl((long double)L/(long double)b3);if(a>2)a-=2;else a=1;
  for(;;a++){u128 m=(u128)a*a*b3;if(m>=R)break;if(m>L){u64 hi=(u64)(m/1000000000000ull),lo=(u64)(m%1000000000000ull);printf("%llu%012llu %llu %llu\n",hi,lo,a,b);}}}}
