// Erdos #454, engine A, C port of m454a.cpp for Windows (same algorithm, same p1.bin format; records may be in another chunk order).
// Differences: Win32 threads instead of OpenMP; sieving primes in three size tiers (cache only, same output);
// pauses (both phases) while the computer is on battery; below-normal process priority.
// Usage: m454a_win N T W threads
#include "win_min.h"
typedef struct{ u64*d; u64 n,cap; } V;
static void push(V*v,u64 x){ if(v->n==v->cap){ v->cap=v->cap?v->cap*2:1024; v->d=xm(realloc(v->d,v->cap*8),"V"); } v->d[v->n++]=x; }
static const u64 C=1ULL<<28, MG=1ULL<<22, SUB=8192, B=65536;
static u32*base; static u64 nbase, N, W; static i64 T;
typedef struct{ u64 j,l,p; i64 m; u64 am; } Cand;
typedef struct{ Cand*d; u64 n,cap; } VC;
static void pushc(VC*v,Cand x){ if(v->n==v->cap){ v->cap=v->cap?v->cap*2:64; v->d=xm(realloc(v->d,v->cap*sizeof(Cand)),"VC"); } v->d[v->n++]=x; }
static void make_base(u64 lim){ u8*s=xm(malloc(lim+1),"base"); memset(s,1,lim+1);
  for(u64 i=2;i*i<=lim;i++) if(s[i]) for(u64 j=i*i;j<=lim;j+=i) s[j]=0;
  u64 c=0; for(u64 i=3;i<=lim;i++) c+=s[i]; base=xm(malloc(4*c+4),"base"); for(u64 i=3;i<=lim;i++) if(s[i]) base[nbase++]=(u32)i; free(s); }
typedef struct{ u64*bits; u64 cb; u64*nx; } WS; static WS ws[64];
static void tier(u64*bits,u64 nodd,u64*nx,u64 r0,u64 r1,u64 blk){
  for(u64 b0=0;b0<nodd;b0+=blk){ u64 b1=b0+blk<nodd?b0+blk:nodd;
    for(u64 r=r0;r<r1;r++){ u64 j=nx[r],p=base[r]; for(;j<b1;j+=p) bits[j>>6]&=~(1ULL<<(j&63)); nx[r]=j; } } }
// all primes in [lo,hi), appended in increasing order
static void seg_primes(u64 lo,u64 hi,V*out,int th){
  if(lo<=2&&2<hi) push(out,2);
  u64 a=(lo>3?lo:3)|1; if(a>=hi) return;
  u64 nodd=(hi-a+1)/2, nw=(nodd+63)/64; WS*w=&ws[th];
  if(w->cb<nw){ free(w->bits); w->bits=xm(malloc(nw*8),"bits"); w->cb=nw; }
  if(!w->nx) w->nx=xm(malloc(nbase*8+8),"nx");
  u64*bits=w->bits; memset(bits,255,nw*8); u64 t=0,r1=0,r2=0;
  for(;t<nbase;t++){ u64 p=base[t],pp=p*p; if(pp>=hi) break; u64 st=pp>=a?pp:((a+p-1)/p)*p; if(!(st&1)) st+=p; w->nx[t]=(st-a)/2;
    if(p<65536) r1=t+1; if(p<(1u<<21)) r2=t+1; }
  tier(bits,nodd,w->nx,0,r1,1ULL<<18); tier(bits,nodd,w->nx,r1,r2,1ULL<<22); tier(bits,nodd,w->nx,r2,t,nodd);
  for(u64 k=0;k<nw;k++){ u64 x=bits[k]; if(k==nw-1&&(nodd&63)) x&=(1ULL<<(nodd&63))-1;
    while(x){ int b=__builtin_ctzll(x); push(out,a+2*((k<<6)+b)); x&=x-1; } } }
static u64 lowb(const V*P,u64 x){ u64 l=0,h=P->n; while(l<h){ u64 m=(l+h)/2; if(P->d[m]<x) l=m+1; else h=m; } return l; }
static u64 nch,*cnt,*off,prog,ndone0; static u64**sub; static u8*done; static VC cands; static FILE*fo; static SRWLOCK L; static double t0; static V PP[64];
static int on_battery(void){ POWER s; return GetSystemPowerStatus(&s)&&s.ac==0; }
static void wait_ac(int th){ if(on_battery()){ if(!th) fprintf(stderr,"on battery: paused\n"); while(on_battery()) Sleep(10000); if(!th) fprintf(stderr,"on AC: resumed\n"); } }
static void phase1(i64 jj,int th){
  u64 j=jj; if(done[j]) return;
  wait_ac(th);
  u64 a=j*C,b=a+C,lo=a>MG?a-MG:0; V*P=&PP[th]; P->n=0; seg_primes(lo,b+MG,P,th);
  u64 s=lowb(P,a),e=lowb(P,b);
  if((a>0&&s<W+1)||P->n-e<W+1){ fprintf(stderr,"margin too small at chunk %llu\n",j); exit(3); }
  u64 ns=(e-s+SUB-1)/SUB,*ss=xm(malloc(ns*8+8),"ss"); for(u64 k=s,q=0;k<e;k+=SUB) ss[q++]=P->d[k];
  VC cc={0}; const u64*D=P->d;
  for(u64 k=s;k<e;k++){ i64 pk=D[k]; u64 lim=W<k?W:k; i64 m=0x7fffffffffffffffLL; u64 am=0; int c=1;
    for(u64 i=1;i<=lim;i++){ i64 v=(i64)(D[k+i]+D[k-i])-2*pk; if(v<=T){c=0;break;} if(v<m){m=v;am=i;} }
    if(c){ Cand x={j,k-s,(u64)pk,m,am}; pushc(&cc,x); } }
  AcquireSRWLockExclusive(&L);
  u64 h[4]={j,e-s,ns,cc.n}; int ok=fwrite(h,8,4,fo)==4&&fwrite(ss,8,ns,fo)==ns&&(!cc.n||fwrite(cc.d,sizeof(Cand),cc.n,fo)==cc.n)&&!fflush(fo);
  if(!ok){ fprintf(stderr,"write error\n"); exit(4); }
  cnt[j]=e-s; sub[j]=ss; for(u64 q=0;q<cc.n;q++) pushc(&cands,cc.d[q]); done[j]=1; prog++;
  if(prog%256==0){ fprintf(stderr,"phase1 %llu/%llu chunks, %.0f s, cands %llu\n",prog,nch,now()-t0,cands.n); fflush(stderr); }
  ReleaseSRWLockExclusive(&L); free(cc.d); }
static u64 chunk_of(u64 g){ u64 l=0,h=nch+1; while(l<h){ u64 m=(l+h)/2; if(off[m]<=g) l=m+1; else h=m; } return l-1; }
static u64 subpt(u64 g,u64*q){ u64 j=chunk_of(g),t=(g-off[j])/SUB; *q=sub[j][t]; return off[j]+t*SUB; }
static const u64* primes_from(u64 g,u64 len,V*tmp,int th){ u64 lo,g0=subpt(g,&lo),need=(g-g0)+len,w=need*40>(1<<20)?need*40:(1<<20);
  tmp->n=0; while(tmp->n<need){ seg_primes(lo,lo+w,tmp,th); lo+=w; } return tmp->d+(g-g0); }
static Cand*cs; static u64 *nn,*amm,*expl; static i64*mm,thr; static V RR[64],LL[64];
static void phase2(i64 q,int th){ wait_ac(th); u64 n=off[cs[q].j]+cs[q].l; i64 pn=cs[q].p,m=cs[q].m; u64 am=cs[q].am,ex=0;
  for(u64 Lo=W+1;Lo<=n-1&&m>thr;Lo+=B){ u64 U=Lo+B-1<n-1?Lo+B-1:n-1,x,y; subpt(n+Lo,&x); subpt(n-U,&y);
    if((i64)(x+y)-2*pn>=m) continue;
    ex++; u64 len=U-Lo+1; const u64*R=primes_from(n+Lo,len,&RR[th],th),*Q=primes_from(n-U,len,&LL[th],th);
    for(u64 t=0;t<len;t++){ i64 v=(i64)(R[t]+Q[len-1-t])-2*pn; if(v<m){m=v;am=Lo+t;} } }
  nn[q]=n; mm[q]=m; amm[q]=am; expl[q]=ex; }
static int cmpc(const void*a,const void*b){ const Cand*x=a,*y=b; u64 p=off[x->j]+x->l,q=off[y->j]+y->l; return p<q?-1:p>q; }
int main(int argc,char**argv){
  if(argc<5){ fprintf(stderr,"usage: N T W threads\n"); return 1; }
  N=strtoull(argv[1],0,10); T=atoi(argv[2]); W=strtoull(argv[3],0,10); int th=atoi(argv[4]); if(th<1||th>60||W+1>100000) return 1;
  SetPriorityClass(GetCurrentProcess(),0x4000);
  double K=2.0*N+10,lk=log(K); u64 X=(u64)(K*(lk+log(lk)-0.9484))+100000000ULL; if(K<40000) X=1000000;
  nch=(X+C-1)/C; make_base((u64)sqrt((double)(nch*C+MG))+10);
  fprintf(stderr,"N=%llu T=%lld W=%llu X=%llu chunks=%llu threads=%d base=%llu\n",N,T,W,X,nch,th,nbase);
  cnt=xm(calloc(nch,8),"cnt"); sub=xm(calloc(nch,8),"sub"); done=xm(calloc(nch,1),"done"); off=xm(malloc(8*(nch+1)),"off");
  FILE*f=fopen("p1.bin","r+b");
  if(f){ u64 h[4]; i64 good=0; while(fread(h,8,4,f)==4){ if(h[2]>(1ULL<<24)||h[3]>(1ULL<<24)) break;
      u64*s=xm(malloc(h[2]*8+8),"s"); Cand*cc=xm(malloc(h[3]*sizeof(Cand)+8),"cc");
      if(fread(s,8,h[2],f)!=h[2]||(h[3]&&fread(cc,sizeof(Cand),h[3],f)!=h[3])) break;
      good=_ftelli64(f); if(h[0]<nch&&!done[h[0]]){ done[h[0]]=1; cnt[h[0]]=h[1]; sub[h[0]]=s; for(u64 q=0;q<h[3];q++) pushc(&cands,cc[q]); ndone0++; } free(cc); }
    if(_chsize_s(_fileno(f),good)){ fprintf(stderr,"truncate failed\n"); return 1; } fclose(f); }
  prog=ndone0; fprintf(stderr,"resume: %llu chunks done\n",ndone0); fflush(stderr);
  fo=fopen("p1.bin","ab"); if(!fo) return 1;
  t0=now(); par(0,nch,th,phase1); fclose(fo);
  fprintf(stderr,"phase1 done %.0f s, candidates %llu\n",now()-t0,cands.n);
  off[0]=1; for(u64 j=0;j<nch;j++) off[j+1]=off[j]+cnt[j];
  u64 total=off[nch]-1; fprintf(stderr,"primes below %llu: %llu\n",nch*C,total); if(total<2*N+2){ fprintf(stderr,"not enough primes sieved\n"); return 1; }
  u64 nc=0; cs=xm(malloc(cands.n*sizeof(Cand)+8),"cs"); for(u64 q=0;q<cands.n;q++){ u64 n=off[cands.d[q].j]+cands.d[q].l; if(n<=N&&n>=2) cs[nc++]=cands.d[q]; }
  qsort(cs,nc,sizeof(Cand),cmpc); fprintf(stderr,"phase2: %llu candidates with n<=N\n",nc); fflush(stderr);
  nn=xm(malloc(nc*8+8),""); mm=xm(malloc(nc*8+8),""); amm=xm(malloc(nc*8+8),""); expl=xm(malloc(nc*8+8),"");
  double t1=now(); i64 best=T; printf("# N=%llu T=%lld W=%llu candidates=%llu\n",N,T,W,nc);
  for(u64 q0=0;q0<nc;q0+=512){ u64 q1=q0+512<nc?q0+512:nc; thr=best; par(q0,q1,th,phase2);
    for(u64 q=q0;q<q1;q++) if(mm[q]>best){ best=mm[q]; printf("RECORD n=%llu p=%llu M=%lld i=%llu blocks=%llu\n",nn[q],cs[q].p,mm[q],amm[q],expl[q]); fflush(stdout); }
    fprintf(stderr,"phase2 %llu/%llu, best %lld, %.0f s\n",q1,nc,best,now()-t1); fflush(stderr); }
  fprintf(stderr,"phase2 done %.0f s\n",now()-t1); return 0; }
