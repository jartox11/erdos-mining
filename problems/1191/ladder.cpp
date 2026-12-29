// Erdos #1191: ladder search for Golomb rulers 0=b_0<...<b_n with small max b_k/k^2.
// usage: ladder dir hours threads seed nlo nhi.  Keeps dir/best.txt ("n P Q marks..."), appends dir/records.txt.
// Randomised-restart depth-first search with the usual shifted-bitmap test for repeated differences.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <thread>
#include <atomic>
#include <chrono>
#include <mutex>
#include <immintrin.h>
#include <string>
#include <numeric>
#include <ctime>
#include <algorithm>
typedef uint64_t u64;
struct R{u64 s;u64 n(){s^=s<<13;s^=s>>7;s^=s<<17;return s;}};
template<int V> struct Search{ // V*256 bits; comp relative to last mark: bit d => last+d forbidden
 alignas(32) u64 C[90][V*4+4]; alignas(32) u64 D[90][V*4+4]; int b[90];int n;const int*cap;u64 nodes,lim;int deep;std::atomic<bool>*stop;
 void place(int k,int st){ // from level k with step st to level k+1
  int M=V*4;D[k+1][0]=0;memcpy(D[k+1],D[k],M*8);int y=b[k]+st;b[k+1]=y;for(int i=0;i<=k;i++){int d=y-b[i];D[k+1][d>>6]|=1ULL<<(d&63);}
  int q=st>>6,s=st&63;u64*o=C[k+1];const u64*a=C[k];const u64*dd=D[k+1];
  if(s){int w=0;__m256i sr=_mm256_set1_epi64x(s),sl=_mm256_set1_epi64x(64-s);for(;w+q+5<=M+1&&w<M;w+=4){__m256i x=_mm256_loadu_si256((const __m256i*)(a+w+q)),z=_mm256_loadu_si256((const __m256i*)(a+w+q+1));_mm256_storeu_si256((__m256i*)(o+w),_mm256_or_si256(_mm256_or_si256(_mm256_srlv_epi64(x,sr),_mm256_sllv_epi64(z,sl)),_mm256_loadu_si256((const __m256i*)(dd+w))));}
   for(;w<M;w++){u64 v=0;if(w+q<M)v=a[w+q]>>s;if(w+q+1<M)v|=a[w+q+1]<<(64-s);o[w]=v|dd[w];}}
  else for(int w=0;w<M;w++)o[w]=(w+q<M?a[w+q]:0)|dd[w];
 }
 bool rec(int k){if(k>deep)deep=k;if(k==n)return true;if(++nodes>lim)return false;int mx=cap[k+1]-b[k];const u64*c=C[k];
  // prune: need free slots for k+2.. too
  {int cnt=0,pos=0;for(int j=1;j<=6&&k+j<=n;j++){int e=cap[k+j]-b[k];int w=pos>>6;/*count zeros in (0,e]*/ (void)w;int t=0;for(int q=0;q<=e>>6;q++){u64 m=~c[q];if(q==0)m&=~1ULL;if(q==e>>6&&(e&63)!=63)m&=(2ULL<<(e&63))-1;t+=__builtin_popcountll(m);if(t>=j)break;}if(t<j)return false;(void)cnt;}}
  for(int w=0;w<=mx>>6;w++){u64 m=~c[w];if(!w)m&=~1ULL;if(w==mx>>6&&(mx&63)!=63)m&=(2ULL<<(mx&63))-1;while(m){int st=w*64+__builtin_ctzll(m);m&=m-1;place(k,st);if(rec(k+1))return true;if(nodes>lim)return false;}}
  return false;}
};

struct Best{long P,Q;std::vector<int>b;};
static std::vector<Best> best;static std::mutex mu;static std::string dir;static std::atomic<u64> tot(0),ver(0);
static void save(){std::string p=dir+"/best.txt",q=p+".tmp";FILE*f=fopen(q.c_str(),"w");for(size_t n=1;n<best.size();n++)if(!best[n].b.empty()){fprintf(f,"%zu %ld %ld",n,best[n].P,best[n].Q);for(int x:best[n].b)fprintf(f," %d",x);fputc('\n',f);}fclose(f);remove(p.c_str());rename(q.c_str(),p.c_str());}
static void offer(const std::vector<int>&b){ // b[0..n]; every prefix is a ruler too
 int n=(int)b.size()-1;std::vector<char>s(b[n]+1,0);for(int i=0;i<=n;i++)for(int j=0;j<i;j++){int d=b[i]-b[j];if(d<=0||s[d]){fprintf(stderr,"BAD RULER\n");return;}s[d]=1;}
 std::lock_guard<std::mutex>g(mu);long P=0,Q=1;bool ch=false;for(int k=1;k<=n;k++){long p=b[k],q=(long)k*k;if(p*Q>P*q){long h=std::gcd(p,q);P=p/h;Q=q/h;}
  if(k<(int)best.size()&&P*best[k].Q<best[k].P*Q){best[k]={P,Q,std::vector<int>(b.begin(),b.begin()+k+1)};ch=true;if(k>=35){FILE*f=fopen((dir+"/records.txt").c_str(),"a");fprintf(f,"%ld %d %ld/%ld %.6f\n",(long)time(0),k,P,Q,(double)P/Q);fclose(f);}}}
 if(ch){ver++;save();}}
template<int V> bool job(int n,long P,long Q,R&r,Search<V>&S){int cap[90];for(int k=0;k<=n;k++)cap[k]=k?(int)((P*k*k-1)/Q):0; // strict: b_k*Q<P*k^2
 S.n=n;S.cap=cap;S.b[0]=0;memset(S.C[0],0,sizeof S.C[0]);memset(S.D[0],0,sizeof S.D[0]);S.C[0][0]=S.D[0][0]=1;S.nodes=0;S.deep=0;static const u64 L[4]={100000,1000000,1000000,10000000};S.lim=L[r.n()&3];int pre=8+r.n()%7;
 for(int k=0;k<pre;k++){int mx=cap[k+1]-S.b[k],f[256],c=0;for(int d=1;d<=mx&&c<256;d++)if(!(S.C[k][d>>6]>>(d&63)&1))f[c++]=d;if(!c)return false;S.place(k,f[r.n()%c]);}
 bool s=S.rec(pre);tot+=S.nodes;if(s)offer(std::vector<int>(S.b,S.b+n+1));return s;}
struct Any{Search<8> a;Search<10> b;Search<14> c;Search<18> d;Search<24> e;Search<40> f;};
int main(int c,char**v){dir=v[1];double secs=atof(v[2])*3600;int T=atoi(v[3]);u64 seed=atol(v[4]);int lo=atoi(v[5]),hi=atoi(v[6]);best.resize(hi+1);for(auto&b:best)b={21,10,{}};
 auto rd=[&](const char*p){FILE*f=fopen(p,"r");if(!f)return;static char ln[4096];while(fgets(ln,sizeof ln,f)){std::vector<int>b;char*q=ln;long a=strtol(q,&q,10);strtol(q,&q,10);strtol(q,&q,10);for(int i=0;i<=a;i++)b.push_back(strtol(q,&q,10));offer(b);}fclose(f);};rd((dir+"/best.txt").c_str());
 // published bounds to beat: do not record anything weaker
 {long pb[][3]={{35,1290,961},{36,722,529},{37,1159,841},{38,2137,1444},{39,1047,676},{40,1047,676},{41,1031,648},{42,1031,648},{43,1031,648},{44,1031,648},{45,1551,961},{46,1551,961},{47,2709,1600},{48,630,361},{49,630,361},{50,630,361}};for(auto&x:pb)if(x[0]<=hi&&x[1]*best[x[0]].Q<best[x[0]].P*x[2])best[x[0]]={x[1],x[2],{}};}
 auto t0=std::chrono::steady_clock::now();auto el=[&]{return std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count();};std::vector<std::thread>th;
 for(int t=0;t<T;t++)th.emplace_back([&,t]{auto*A=new Any();R r{(seed*1000+t+1)*0x9e3779b97f4a7c15ULL};for(int i=0;i<30;i++)r.n();
  while(el()<secs){int n=lo+r.n()%(hi-lo+1);long P,Q;{std::lock_guard<std::mutex>g(mu);P=best[n].P;Q=best[n].Q;}int w=(int)(P*n*n/Q)/256+1;
   if(w<=8)job(n,P,Q,r,A->a);else if(w<=10)job(n,P,Q,r,A->b);else if(w<=14)job(n,P,Q,r,A->c);else if(w<=18)job(n,P,Q,r,A->d);else if(w<=24)job(n,P,Q,r,A->e);else if(w<=40)job(n,P,Q,r,A->f);}
  delete A;});
 double tl=0;while(el()<secs){std::this_thread::sleep_for(std::chrono::seconds(2));if(el()-tl>60||el()>=secs){tl=el();FILE*f=fopen((dir+"/progreso.txt").c_str(),"w");fprintf(f,"avance %d/100\nnodos %.3e\n",(int)std::min(100.0,100*el()/secs),(double)tot);fclose(f);}}
 for(auto&x:th)x.join();{FILE*f=fopen((dir+"/progreso.txt").c_str(),"w");fprintf(f,"avance 100/100\n");fclose(f);}time_t z=time(0);FILE*f=fopen((dir+"/fin.txt").c_str(),"w");fputs(ctime(&z),f);fclose(f);}
