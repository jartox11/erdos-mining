// Erdős #1208 / OEIS A193838, A271490: exhaustive search for n points of the k x k grid of lattice
// points with all C(n,2) pairwise distances distinct.
//
//   gcc -O3 -march=native -pthread -o gg2 gg2.c
//   ./gg2 k n [threads=12] [first_c=-1 (all)] [prefix=3]
//
// Search: points are chosen in increasing row-major index.  A candidate list is kept per depth; every
// candidate c carries the bitmask Dc of the (ids of the) squared distances from c to the chosen points.
// Invariant: those distances are pairwise distinct and none is already used by two chosen points.
//
// Symmetry (sound, not complete): let f be the first point of S in row-major order.  Among the 8 images
// of S under the symmetries of the square take one whose first point has the smallest index.  For that
// image no symmetry maps a point of S to a cell of smaller index than f.  With f = (0,c) this says that
// S avoids the 8 segments of length c at the two ends of each side of the square; it also forces
// c <= (k-1)/2.  Only f in row 0 is searched: if f is in row r >= 1 the same argument puts S inside
// the central (k-2r) x (k-2r) square, which is covered by running the program for k-2, k-4, ...
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <pthread.h>
#include <time.h>
#define MAXK 22
#define MAXC (MAXK*MAXK)
#define MAXN 20
#define W 4
typedef uint64_t u64;
typedef struct { u64 w[W]; } mask_t;
static int k,n,K,PRE=3,NV;
static uint8_t vid[MAXC][MAXC];        // id of the squared distance between two cells
typedef struct { int pts[6]; } task_t;
static task_t *tasks; static long ntasks=0, captasks=0;
static long next_task=0;
static pthread_mutex_t mu=PTHREAD_MUTEX_INITIALIZER;
static unsigned long long tot_nodes=0, tot_sols=0, tot_checked=0; static long done_tasks=0;
static unsigned long long nodes_by_c[MAXK], depth_nodes[MAXN+1];

typedef struct {
  int pts[MAXN];
  mask_t U[MAXN+1];                    // used distance ids after m points
  uint16_t cand[MAXN+1][MAXC]; mask_t cm[MAXN+1][MAXC]; int clen[MAXN+1];
  unsigned long long nodes, sols, dn[MAXN+1];
} st_t;

static inline int tst(const mask_t *m,int b){ return (m->w[b>>6]>>(b&63))&1; }
static inline void setb(mask_t *m,int b){ m->w[b>>6]|=1ULL<<(b&63); }

// independent check of a full solution: recompute all squared distances from coordinates
static int verify(const int *pts){
  static __thread int seen[2*MAXK*MAXK]; static __thread int stamp=0; stamp++;
  for(int i=0;i<n;i++){ if(pts[i]<0||pts[i]>=K) return 0;
    for(int j=i+1;j<n;j++){ int dr=pts[i]/k-pts[j]/k, dc=pts[i]%k-pts[j]%k, d=dr*dr+dc*dc;
      if(d==0||seen[d]==stamp) return 0; seen[d]=stamp; } }
  return 1;
}
// choose candidate i of depth m as point number m; build depth m+1
static void place(st_t *s,int m,int i){
  const uint16_t *C=s->cand[m]; const mask_t *M=s->cm[m]; int L=s->clen[m];
  int p=C[i]; mask_t Dp=M[i]; mask_t U;
  for(int x=0;x<W;x++) U.w[x]=s->U[m].w[x]|Dp.w[x];
  s->U[m+1]=U; s->pts[m]=p;
  uint16_t *N=s->cand[m+1]; mask_t *NM=s->cm[m+1]; int l=0; const uint8_t *vp=vid[p];
  for(int t=i+1;t<L;t++){
    int c=C[t]; int v=vp[c]; const mask_t *Dc=&M[t];
    if(tst(&U,v)) continue;                         // d(c,p) already used (old pairs or pairs p-q)
    if(tst(Dc,v)) continue;                         // d(c,p) = d(c,q) for a chosen q
    u64 x=0; for(int y=0;y<W;y++) x|=Dc->w[y]&Dp.w[y];
    if(x) continue;                                 // d(c,q) = d(p,q') for chosen q,q'
    N[l]=c; NM[l]=*Dc; setb(&NM[l],v); l++;
  }
  s->clen[m+1]=l;
}
static void dfs(st_t *s,int m){
  s->nodes++; s->dn[m]++;
  if(m==n){
    s->sols++;
    int ok=verify(s->pts);
    pthread_mutex_lock(&mu);
    printf("SOL k=%d n=%d verified=%d:",k,n,ok); for(int i=0;i<n;i++) printf(" (%d,%d)",s->pts[i]/k,s->pts[i]%k);
    printf("\n"); fflush(stdout);
    pthread_mutex_unlock(&mu);
    return;
  }
  int L=s->clen[m], need=n-m;
  for(int i=0;i+need<=L;i++){
    place(s,m,i);
    if(s->clen[m+1]>=need-1) dfs(s,m+1);
  }
}
static void init_first(st_t *s,int c){
  memset(&s->U[1],0,sizeof(mask_t)); s->pts[0]=c; int l=0;
  for(int x=c+1;x<K;x++){ int r=x/k,cc=x%k;
    if((r==0||r==k-1)&&(cc<c||cc>k-1-c)) continue;
    if((cc==0||cc==k-1)&&(r<c||r>k-1-c)) continue;
    s->cand[1][l]=x; memset(&s->cm[1][l],0,sizeof(mask_t)); setb(&s->cm[1][l],vid[c][x]); l++; }
  s->clen[1]=l;
}
static void gen(st_t *s,int m){
  if(m==PRE){
    if(ntasks==captasks){captasks=captasks?captasks*2:1024; tasks=realloc(tasks,captasks*sizeof(task_t));}
    for(int i=0;i<PRE;i++) tasks[ntasks].pts[i]=s->pts[i]; ntasks++; return; }
  int L=s->clen[m], need=n-m;
  for(int i=0;i+need<=L;i++){ place(s,m,i); if(s->clen[m+1]>=need-1) gen(s,m+1); }
}
static void *worker(void *arg){
  st_t *s=calloc(1,sizeof(st_t));
  for(;;){
    long t=__sync_fetch_and_add(&next_task,1); if(t>=ntasks) break;
    init_first(s,tasks[t].pts[0]);
    for(int m=1;m<PRE;m++){ int L=s->clen[m],i; for(i=0;i<L;i++) if(s->cand[m][i]==tasks[t].pts[m]) break;
      if(i==L){fprintf(stderr,"prefix rebuild failed\n"); exit(2);} place(s,m,i); }
    s->nodes=0; s->sols=0; memset(s->dn,0,sizeof s->dn);
    dfs(s,PRE);
    pthread_mutex_lock(&mu);
    tot_nodes+=s->nodes; tot_sols+=s->sols; nodes_by_c[tasks[t].pts[0]]+=s->nodes; done_tasks++;
    for(int m=0;m<=n;m++) depth_nodes[m]+=s->dn[m];
    if(done_tasks%5000==0||done_tasks==ntasks){ fprintf(stderr,"tasks %ld/%ld nodes %llu sols %llu\n",done_tasks,ntasks,tot_nodes,tot_sols); }
    pthread_mutex_unlock(&mu);
  }
  free(s); return NULL;
}
int main(int argc,char**argv){
  if(argc<3){fprintf(stderr,"usage: gg2 k n [threads] [first_c] [prefix]\n");return 1;}
  k=atoi(argv[1]); n=atoi(argv[2]); int nt=argc>3?atoi(argv[3]):12; int onlyc=argc>4?atoi(argv[4]):-1;
  if(argc>5) PRE=atoi(argv[5]);
  if(k>MAXK||k<2||n>MAXN||n<=PRE||PRE<2||PRE>6){fprintf(stderr,"bad params\n");return 1;}
  K=k*k;
  static int idof[2*MAXK*MAXK]; memset(idof,-1,sizeof idof); NV=0;
  for(int a=0;a<k;a++)for(int b=a;b<k;b++){ int d=a*a+b*b; if(d&&idof[d]<0) idof[d]=NV++; }
  if(NV>64*W){fprintf(stderr,"too many distance values\n");return 1;}
  for(int a=0;a<K;a++)for(int b=0;b<K;b++){int dr=a/k-b/k,dc=a%k-b%k; int d=dr*dr+dc*dc; vid[a][b]=d?idof[d]:0;}
  st_t *s=calloc(1,sizeof(st_t));
  for(int c=0;c<=(k-1)/2;c++){ if(onlyc>=0&&c!=onlyc) continue; init_first(s,c); gen(s,1); }
  free(s);
  fprintf(stderr,"k=%d n=%d values=%d tasks=%ld threads=%d\n",k,n,NV,ntasks,nt);
  struct timespec t0,t1; clock_gettime(CLOCK_MONOTONIC,&t0);
  pthread_t th[64]; if(nt>64)nt=64; for(int i=0;i<nt;i++) pthread_create(&th[i],NULL,worker,NULL);
  for(int i=0;i<nt;i++) pthread_join(th[i],NULL);
  clock_gettime(CLOCK_MONOTONIC,&t1);
  double sec=(t1.tv_sec-t0.tv_sec)+(t1.tv_nsec-t0.tv_nsec)/1e9;
  printf("RESULT k=%d n=%d first_c=%d prefix=%d tasks=%ld done=%ld nodes=%llu solutions=%llu seconds=%.1f\n",k,n,onlyc,PRE,ntasks,done_tasks,tot_nodes,tot_sols,sec);
  printf("nodes_by_first_c:"); for(int c=0;c<=(k-1)/2;c++) printf(" %llu",nodes_by_c[c]); printf("\n");
  printf("nodes_by_depth:"); for(int m=PRE;m<=n;m++) printf(" %llu",depth_nodes[m]); printf("\n");
  return 0;
}
