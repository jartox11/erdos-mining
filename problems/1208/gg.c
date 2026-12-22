// Erdős #1208 / OEIS A193838: exhaustive search for n points of the k x k grid with all pairwise
// distances distinct.  Usage: gg k n [threads=12] [first_c=-1 (all)]
// Symmetry: let f=(r,c) be the first point in row-major order.  Replacing S by one of its 8 images under
// the symmetries of the square, we may assume no image has a point of smaller index than f.  So all
// points avoid rows <r and >k-1-r, columns <r and >k-1-r, and the 8 corner segments of length c on the
// border of the inner square.  We search r=0 only: a solution with r>=1 lies in a (k-2)x(k-2) grid.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <pthread.h>
#include <time.h>
#define MAXK 24
#define MAXC (MAXK*MAXK)
#define MAXN 20
static int k,n,K,PRE=3;
static uint16_t dist[MAXC][MAXC];
typedef struct { int pts[4]; } task_t;
static task_t *tasks; static long ntasks=0, captasks=0;
static volatile long next_task=0;
static pthread_mutex_t mu=PTHREAD_MUTEX_INITIALIZER;
static unsigned long long tot_nodes=0, tot_sols=0; static long done_tasks=0;
static unsigned long long nodes_by_c[MAXK]; static unsigned long long depth_nodes[MAXN+1];
static FILE *solf;

typedef struct {
  uint8_t used[2*MAXK*MAXK];
  int pts[MAXN];
  int cand[MAXN+1][MAXC]; int clen[MAXN+1];
  unsigned long long nodes, sols, dn[MAXN+1];
} st_t;

static int place(st_t *s,int m,int i){ // choose cand[m][i] as point m; build cand[m+1]; return 1 if ok
  const int *C=s->cand[m]; int L=s->clen[m]; int p=C[i]; const uint16_t *dp=dist[p];
  int j;
  for(j=0;j<m;j++){ int d=dp[s->pts[j]]; if(s->used[d]) break; s->used[d]=1; }
  if(j<m){ for(int q=0;q<j;q++) s->used[dp[s->pts[q]]]=0; return 0; }
  s->pts[m]=p;
  int *N=s->cand[m+1]; int l=0;
  for(int t=i+1;t<L;t++){
    int c=C[t]; const uint16_t *dc=dist[c]; int dnw=dc[p];
    if(s->used[dnw]) continue;
    int good=1;
    for(int q=0;q<m;q++){ int d=dc[s->pts[q]]; if(s->used[d]||d==dnw){good=0;break;} }
    if(good) N[l++]=c;
  }
  s->clen[m+1]=l;
  return 1;
}
static void unplace(st_t *s,int m){ int p=s->pts[m]; for(int q=0;q<m;q++) s->used[dist[p][s->pts[q]]]=0; }

static void dfs(st_t *s,int m){
  s->nodes++; s->dn[m]++;
  if(m==n){
    s->sols++;
    pthread_mutex_lock(&mu);
    fprintf(solf,"SOL k=%d n=%d:",k,n); for(int i=0;i<n;i++) fprintf(solf," (%d,%d)",s->pts[i]/k,s->pts[i]%k);
    fprintf(solf,"\n"); fflush(solf);
    pthread_mutex_unlock(&mu);
    return;
  }
  int L=s->clen[m], need=n-m;
  for(int i=0;i+need<=L;i++){
    if(!place(s,m,i)) continue;
    if(s->clen[m+1]>=need-1) dfs(s,m+1);
    unplace(s,m);
  }
}
static void init_first(st_t *s,int c){
  memset(s->used,0,sizeof s->used); s->pts[0]=c; int l=0;
  for(int x=c+1;x<K;x++){ int r=x/k,cc=x%k;
    if((r==0||r==k-1)&&(cc<c||cc>k-1-c)) continue;
    if((cc==0||cc==k-1)&&(r<c||r>k-1-c)) continue;
    s->cand[1][l++]=x; }
  s->clen[1]=l;
}
static void gen(st_t *s,int m){ // enumerate prefixes of length PRE
  if(m==PRE){
    if(ntasks==captasks){captasks=captasks?captasks*2:1024; tasks=realloc(tasks,captasks*sizeof(task_t));}
    for(int i=0;i<PRE;i++) tasks[ntasks].pts[i]=s->pts[i]; ntasks++; return; }
  int L=s->clen[m], need=n-m;
  for(int i=0;i+need<=L;i++){ if(!place(s,m,i)) continue; if(s->clen[m+1]>=need-1) gen(s,m+1); unplace(s,m); }
}
static void *worker(void *arg){
  st_t *s=calloc(1,sizeof(st_t));
  for(;;){
    long t=__sync_fetch_and_add(&next_task,1); if(t>=ntasks) break;
    // rebuild prefix
    init_first(s,tasks[t].pts[0]); int ok=1;
    for(int m=1;m<PRE&&ok;m++){ int L=s->clen[m],i; for(i=0;i<L;i++) if(s->cand[m][i]==tasks[t].pts[m]) break;
      if(i==L||!place(s,m,i)) ok=0; }
    if(!ok){fprintf(stderr,"prefix rebuild failed\n"); exit(2);}
    s->nodes=0; s->sols=0; memset(s->dn,0,sizeof s->dn);
    dfs(s,PRE);
    for(int m=PRE-1;m>=1;m--) unplace(s,m);
    pthread_mutex_lock(&mu);
    tot_nodes+=s->nodes; tot_sols+=s->sols; nodes_by_c[tasks[t].pts[0]]+=s->nodes; done_tasks++;
    for(int m=0;m<=n;m++) depth_nodes[m]+=s->dn[m];
    if(done_tasks%2000==0){ fprintf(stderr,"tasks %ld/%ld nodes %llu sols %llu\n",done_tasks,ntasks,tot_nodes,tot_sols); }
    pthread_mutex_unlock(&mu);
  }
  free(s); return NULL;
}
int main(int argc,char**argv){
  if(argc<3){fprintf(stderr,"usage: gg k n [threads] [first_c]\n");return 1;}
  k=atoi(argv[1]); n=atoi(argv[2]); int nt=argc>3?atoi(argv[3]):12; int onlyc=argc>4?atoi(argv[4]):-1;
  if(k>MAXK||n>MAXN||n<4){fprintf(stderr,"bad params\n");return 1;}
  K=k*k; solf=stdout;
  for(int a=0;a<K;a++)for(int b=0;b<K;b++){int dr=a/k-b/k,dc=a%k-b%k; dist[a][b]=dr*dr+dc*dc;}
  st_t *s=calloc(1,sizeof(st_t));
  for(int c=0;c<=(k-1)/2;c++){ if(onlyc>=0&&c!=onlyc) continue; init_first(s,c); gen(s,1); }
  free(s);
  fprintf(stderr,"k=%d n=%d tasks=%ld threads=%d\n",k,n,ntasks,nt);
  struct timespec t0,t1; clock_gettime(CLOCK_MONOTONIC,&t0);
  pthread_t th[64]; for(int i=0;i<nt;i++) pthread_create(&th[i],NULL,worker,NULL);
  for(int i=0;i<nt;i++) pthread_join(th[i],NULL);
  clock_gettime(CLOCK_MONOTONIC,&t1);
  double sec=(t1.tv_sec-t0.tv_sec)+(t1.tv_nsec-t0.tv_nsec)/1e9;
  printf("RESULT k=%d n=%d first_c=%d tasks=%ld nodes=%llu solutions=%llu seconds=%.1f\n",k,n,onlyc,ntasks,tot_nodes,tot_sols,sec);
  printf("nodes_by_first_c:"); for(int c=0;c<=(k-1)/2;c++) printf(" %llu",nodes_by_c[c]); printf("\n");
  printf("nodes_by_depth:"); for(int m=PRE;m<=n;m++) printf(" %llu",depth_nodes[m]); printf("\n");
  return 0;
}
