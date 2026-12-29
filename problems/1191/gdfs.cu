// Erdos #1191: GPU restart DFS. Each lane runs one DFS from a random prefix. usage: gdfs dir hours seed nlo nhi [lanes]
// Lane state: marks b[k], per-level comp bitmaps C[k] (relative to last mark), D recomputed incrementally (toggle bits).
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <string>
#include <numeric>
#include <algorithm>
#include <ctime>
#include <chrono>
typedef uint32_t u32; typedef unsigned long long u64;
#define NM 62
#define WM 224            // 32-bit words: 7168 bits
__device__ __inline__ u64 rn(u64&s){s^=s<<13;s^=s>>7;s^=s<<17;return s;}
struct Out{int n;int b[NM+2];};
// memory: C: lanes*(NM+1)*W words interleaved; D: lanes*W; step: lanes*(NM+1)
#define CC(k,w) C[((size_t)((k)*W+(w)))*L+id]
#define DD(w) D[(size_t)(w)*L+id]
#define BB(k) B[(size_t)(k)*L+id]
__global__ void kern(int L,int W,int n,const int*cap,u32*C,u32*D,int*B,int*K,u64*RS,u32*ND,int iters,u32 limit,int*found,Out*out,u64*total){
 int id=blockIdx.x*blockDim.x+threadIdx.x;if(id>=L)return;int k=K[id];u64 r=RS[id];u32 nd=ND[id];u32 cnt=0;
 // K = current level k (marks 0..k placed); 'pos' = next step to try is kept in B[k+1] (relative step tried last)
 int last=0,pre=0;
 for(int it=0;it<iters;it++){
  if(k<0||nd>limit){ // restart with random prefix
   for(int w=0;w<W;w++){CC(0,w)=0;DD(w)=0;}CC(0,0)=1;DD(0)=1;BB(0)=0;k=0;nd=0;BB(1)=0; pre=8+rn(r)%7;
   bool ok=true;for(int q=0;q<pre;q++){int mx=cap[q+1]-BB(q);int c=0;for(int w=0;w<=mx>>5;w++){u32 m=~CC(q,w);if(w==mx>>5&&(mx&31)!=31)m&=(2u<<(mx&31))-1;c+=__popc(m);}if(!c){ok=false;break;}
     int t=rn(r)%c,st=0;for(int w=0;w<=mx>>5;w++){u32 m=~CC(q,w);if(w==mx>>5&&(mx&31)!=31)m&=(2u<<(mx&31))-1;int p=__popc(m);if(t>=p){t-=p;continue;}while(t--)m&=m-1;st=w*32+__ffs(m)-1;break;}
     int y=BB(q)+st;for(int i=0;i<=q;i++){int d=y-BB(i);DD(d>>5)|=1u<<(d&31);}
     int a=st>>5,s=st&31;for(int w=0;w<W;w++){u32 lo=w+a<W?CC(q,w+a):0,hi=w+a+1<W?CC(q,w+a+1):0;CC(q+1,w)=(s?(lo>>s)|(hi<<(32-s)):lo)|DD(w);}
     BB(q+1)=y;k=q+1;}
   if(!ok){k=-1;continue;}
   BB(k+1)=BB(k);BB(NM+1)=k; // base level
   continue;}
  // find next free step after current tried position at level k
  int base=BB(NM+1);int cur=BB(k+1)-BB(k);int mx=cap[k+1]-BB(k);int st=-1;
  {int w=(cur+1)>>5;if(cur+1<=mx){u32 m=~CC(k,w)&(~0u<<((cur+1)&31));for(;;){if(w==mx>>5&&(mx&31)!=31)m&=(2u<<(mx&31))-1;if(m){st=w*32+__ffs(m)-1;break;}if(++w>mx>>5)break;m=~CC(k,w);}}}
  if(st<0){ // backtrack
   if(k==base){k=-1;continue;}
   int y=BB(k);for(int i=0;i<k;i++){int d=y-BB(i);DD(d>>5)&=~(1u<<(d&31));}k--;continue;} // BB(k+1) keeps y => continue after it
  int y=BB(k)+st;BB(k+1)=y;nd++;cnt++;
  if(k+1==n){int o=atomicAdd(found,1);if(o<64){out[o].n=n;for(int i=0;i<=n;i++)out[o].b[i]=BB(i);}k=-1;continue;}
  for(int i=0;i<=k;i++){int d=y-BB(i);DD(d>>5)|=1u<<(d&31);}
  // child bitmap, only the words still useful (up to cap[n]-y); count zeros for look-ahead of 2 slots
  {int a=st>>5,s=st&31;int need=(cap[n]-y)>>5;u32 lo=CC(k,a);int e1=cap[k+2]-y,z1=0;for(int w=0;w<=need;w++){u32 hi=w+a+1<W?CC(k,w+a+1):0;u32 v=(s?(lo>>s)|(hi<<(32-s)):lo)|DD(w);CC(k+1,w)=v;lo=hi;if(w<=e1>>5){u32 m=~v;if(w==e1>>5&&(e1&31)!=31)m&=(2u<<(e1&31))-1;z1|=m!=0;}}
   if(!z1){for(int i=0;i<=k;i++){int d=y-BB(i);DD(d>>5)&=~(1u<<(d&31));}continue;}}
  k++;BB(k+1)=y;
 }
 K[id]=k;RS[id]=r;ND[id]=nd;(void)last;atomicAdd(total,(u64)cnt);
}
struct Best{long P,Q;std::vector<int>b;};static std::vector<Best>best;static std::string dir;
static void save(){std::string p=dir+"/best.txt",q=p+".tmp";FILE*f=fopen(q.c_str(),"w");for(size_t n=1;n<best.size();n++)if(!best[n].b.empty()){fprintf(f,"%zu %ld %ld",n,best[n].P,best[n].Q);for(int x:best[n].b)fprintf(f," %d",x);fputc('\n',f);}fclose(f);rename(q.c_str(),p.c_str());}
static bool offer(const std::vector<int>&b,bool rec){int n=b.size()-1;std::vector<char>s(b[n]+1,0);for(int i=0;i<=n;i++)for(int j=0;j<i;j++){int d=b[i]-b[j];if(d<=0||s[d]){fprintf(stderr,"BAD RULER n=%d\n",n);return false;}s[d]=1;}
 long P=0,Q=1;bool ch=false;for(int k=1;k<=n;k++){long p=b[k],q=(long)k*k;if(p*Q>P*q){long h=std::gcd(p,q);P=p/h;Q=q/h;}if(k<(int)best.size()&&P*best[k].Q<best[k].P*Q){best[k]={P,Q,std::vector<int>(b.begin(),b.begin()+k+1)};ch=true;if(rec&&k>=35){FILE*f=fopen((dir+"/records.txt").c_str(),"a");fprintf(f,"%ld %d %ld/%ld %.6f gpu\n",(long)time(0),k,P,Q,(double)P/Q);fclose(f);}}}
 if(ch&&rec)save();return true;}
static bool readf(const std::string&p){FILE*f=fopen(p.c_str(),"r");if(!f)return false;static char ln[4096];while(fgets(ln,sizeof ln,f)){std::vector<int>b;char*q=ln;long a=strtol(q,&q,10);strtol(q,&q,10);strtol(q,&q,10);for(int i=0;i<=a;i++)b.push_back(strtol(q,&q,10));if(!b.empty()&&b.size()>1&&b.back()>0)offer(b,false);}fclose(f);return true;}
int main(int c,char**v){dir=v[1];double secs=atof(v[2])*3600;u64 seed=atoll(v[3]);int lo=atoi(v[4]),hi=atoi(v[5]);int L=c>6?atoi(v[6]):16384;best.resize(hi+1);for(auto&b:best)b={21,10,{}};readf(dir+"/best.txt");if(c>7)readf(v[7]);save();
 u32*C,*D;int*B,*K,*dc,*fo;u64*RS,*tt;u32*ND;Out*ou;cudaMalloc(&C,(size_t)L*(NM+1)*WM*4);cudaMalloc(&D,(size_t)L*WM*4);cudaMalloc(&B,(size_t)L*(NM+2)*4);cudaMalloc(&K,L*4);cudaMalloc(&ND,L*4);cudaMalloc(&RS,L*8);cudaMalloc(&dc,64*4);cudaMalloc(&fo,4);cudaMalloc(&tt,8);cudaMalloc(&ou,64*sizeof(Out));
 std::vector<u64>rs(L);u64 x=seed*0x9e3779b97f4a7c15ULL+12345;for(auto&r:rs){x+=0x9e3779b97f4a7c15ULL;u64 z=x;z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;r=(z^(z>>31))|1;}cudaMemcpy(RS,rs.data(),L*8,cudaMemcpyHostToDevice);
 if(cudaGetLastError()!=cudaSuccess){puts("alloc error");return 2;}
 auto t0=std::chrono::steady_clock::now();auto el=[&]{return std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count();};double all=0,tl=0;int n=lo;double slot=c>8?atof(v[8]):60;
 while(el()<secs){if(c>7)readf(v[7]); // share records with the CPU run
  long P=best[n].P,Q=best[n].Q;int cap[64]={0};for(int k=1;k<=n;k++)cap[k]=(int)((P*k*k-1)/Q);int W=std::min(WM,(cap[n]>>5)+2);if(cap[n]>>5>=WM-1){n=n<hi?n+1:lo;continue;}
  cudaMemcpy(dc,cap,64*4,cudaMemcpyHostToDevice);cudaMemset(K,0xff,L*4);cudaMemset(ND,0,L*4);cudaMemset(fo,0,4);cudaMemset(tt,0,8);double s0=el();u64 T=0;int F=0;u32 lim=(rand()&1)?1000000:200000;
  while(el()-s0<slot&&el()<secs){kern<<<(L+255)/256,256>>>(L,W,n,dc,C,D,B,K,RS,ND,2000,lim,fo,ou,tt);cudaMemcpy(&F,fo,4,cudaMemcpyDeviceToHost);if(cudaGetLastError()!=cudaSuccess){puts("cuda error");return 3;}if(F)break;}
  cudaMemcpy(&T,tt,8,cudaMemcpyDeviceToHost);all+=T;double dt=el()-s0;if(getenv("V"))printf("n=%d V<%.4f found=%d %.2e nodes/s\n",n,(double)P/Q,F,T/dt),fflush(stdout);
  if(F){std::vector<Out>o(64);cudaMemcpy(o.data(),ou,64*sizeof(Out),cudaMemcpyDeviceToHost);for(int i=0;i<std::min(F,64);i++)offer(std::vector<int>(o[i].b,o[i].b+n+1),true);}
  if(!F||1)n=n<hi?n+1:lo;
  if(el()-tl>30){tl=el();FILE*f=fopen((dir+"/progreso.txt").c_str(),"w");fprintf(f,"avance %d/100\nnodos %.3e\n",(int)std::min(100.0,100*el()/secs),all);fclose(f);}}
 {FILE*f=fopen((dir+"/progreso.txt").c_str(),"w");fprintf(f,"avance 100/100\nnodos %.3e\n",all);fclose(f);}time_t z=time(0);FILE*f=fopen((dir+"/fin.txt").c_str(),"w");fputs(ctime(&z),f);fclose(f);}
