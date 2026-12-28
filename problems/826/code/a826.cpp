// n=12m, tau(n+k)<=2k for all k>=1. sieve 5 linear forms. usage: N threads
#include <bits/stdc++.h>
#include <omp.h>
using namespace std; typedef unsigned long long u64; typedef __uint128_t u128;
static u64 mulm(u64 a,u64 b,u64 m){return (u128)a*b%m;}
static u64 pw(u64 a,u64 e,u64 m){u64 r=1;a%=m;while(e){if(e&1)r=mulm(r,a,m);a=mulm(a,a,m);e>>=1;}return r;}
static bool isp(u64 n){if(n<2)return 0;for(u64 p:{2,3,5,7,11,13,17,19,23,29,31,37}){if(n%p==0)return n==p;}u64 d=n-1;int s=__builtin_ctzll(d);d>>=s;for(u64 a:{2,3,5,7,11,13,17,19,23,29,31,37}){u64 x=pw(a,d,n);if(x==1||x==n-1)continue;bool c=1;for(int i=1;i<s&&c;i++){x=mulm(x,x,n);if(x==n-1)c=0;}if(c)return 0;}return 1;}
vector<int> sp;
// returns first k (<=K) where partial tau lower bound >2k, else 0
static int fail(u64 n,int K){for(int k=5;k<=K;k++){u64 x=n+k;u64 t=1;for(int p:sp){if((u64)p*p>x)break;if(x%p==0){int e=0;while(x%p==0)x/=p,e++;t*=e+1;}}if(x>1)t*=2;if(t>2ull*k)return k;}return 0;}
int main(int c,char**v){u64 N=strtod(v[1],0);omp_set_num_threads(atoi(v[2]));
 vector<char> s(3000,1);for(int i=2;i<3000;i++)if(s[i]){sp.push_back(i);for(int j=i*i;j<3000;j+=i)s[j]=0;}
 const int W=85085;int f[5]={12,6,4,3,2};vector<int> res;for(int r=0;r<W;r++){bool ok=1;for(int p:{5,7,11,13,17})for(int a:f)if((a*r+1)%p==0)ok=0;if(ok)res.push_back(r);}
 u64 M=N/12;u64 T=M/W+1; // m=r+W*t
 vector<int> P;for(int p:sp)if(p>=19&&p<1500)P.push_back(p);
 const int B=1<<18; u64 tup=0,sv=0; double t0=omp_get_wtime(); fprintf(stderr,"res %zu T %llu\n",res.size(),T);
 #pragma omp parallel for schedule(dynamic) reduction(+:tup,sv) 
 for(size_t ri=0;ri<res.size();ri++){u64 r=res[ri];vector<u64> b(B/64);
  vector<array<int,5>> st(P.size());for(size_t i=0;i<P.size();i++){int p=P[i];int iw=pw(W%p,p-2,p);for(int j=0;j<5;j++){int m0=(p-pw(f[j],p-2,p))%p;st[i][j]=(u64)((m0+p-(int)(r%p))%p)*iw%p;}}
  for(u64 t=0;t<T;t+=B){fill(b.begin(),b.end(),0);
   for(size_t i=0;i<P.size();i++){int p=P[i];for(int j=0;j<5;j++){int x=st[i][j];for(;x<B;x+=p)b[x>>6]|=1ull<<(x&63);st[i][j]=x-B;}}
   for(int w=0;w<B/64;w++){u64 z=~b[w];while(z){int q=__builtin_ctzll(z);z&=z-1;u64 m=r+W*(t+w*64+q);if(m<300000||m>M)continue;sv++;
     auto pr=[](u64 x){return pw(2,x-1,x)==1&&isp(x);};
     if(!pr(12*m+1)||!pr(6*m+1))continue;u64 x=4*m+1;if(x%3==0)x/=3;if(!pr(x))continue;x=3*m+1;if(!(x&1))x/=2;if(!pr(x))continue;x=2*m+1;if(x%3==0)x/=3;if(!pr(x))continue;tup++;
     int k=fail(12*m,60);if(k==0||k>=26){
      #pragma omp critical
      printf("n=%llu failk=%d\n",12*m,k);fflush(stdout);}}}}}
 // exceptions 4m+1=q^2, 2m+1=q^2
 u64 ex=0;for(u64 q=3;q*q<=4*M+1;q+=2){u64 m;for(int h=0;h<2;h++){m=h?(q*q-1)/2:(q*q-1)/4;if(m>M||m<100)continue;if(isp(12*m+1)&&isp(6*m+1)){ex++;int k=fail(12*m,60);if(k==0||k>=26)printf("ex n=%llu failk=%d\n",12*m,k);}}}
 fprintf(stderr,"N=%.3g sieved survivors %llu tuples %llu exc %llu time %.1f\n",(double)N,sv,tup,ex,omp_get_wtime()-t0);}
