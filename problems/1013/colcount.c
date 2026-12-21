// Count proper K-colourings (up to colour permutation) of a graph, capped. DSATUR-style DFS.
// usage: colcount file.adj K cap [delete_vertex|-1 for all single deletions]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned long long u64;
static int n,K; static u64 adj[64]; static u64 cap, cnt;
static int col[64]; static unsigned forb[64]; // forb[v] bitmask of colours used by neighbours
static int ncnt[64][8];
static void rec(u64 left,int used){
  if(cnt>=cap) return;
  if(!left){cnt++;return;}
  // pick vertex with max saturation
  int best=-1,bs=-1; u64 t=left;
  while(t){int v=__builtin_ctzll(t); t&=t-1; int s=__builtin_popcount(forb[v]); if(s>bs){bs=s;best=v; if(s>=K) return;}}
  int v=best; int lim=used<K?used+1:K;
  for(int c=0;c<lim;c++){
    if(forb[v]>>c&1) continue;
    u64 nb=adj[v]&left; u64 x=nb;
    while(x){int w=__builtin_ctzll(x); x&=x-1; if(ncnt[w][c]++==0) forb[w]|=1u<<c;}
    rec(left&~(1ULL<<v), c==used?used+1:used);
    x=nb; while(x){int w=__builtin_ctzll(x); x&=x-1; if(--ncnt[w][c]==0) forb[w]&=~(1u<<c);}
    if(cnt>=cap) return;
  }
}
static u64 count(u64 verts){cnt=0; memset(forb,0,sizeof forb); memset(ncnt,0,sizeof ncnt); rec(verts,0); return cnt;}
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"r"); K=atoi(argv[2]); cap=strtoull(argv[3],0,10); int del=argc>4?atoi(argv[4]):-2;
  fscanf(f,"%d",&n); char line[128];
  for(int i=0;i<n;i++){fscanf(f,"%s",line); adj[i]=0; for(int j=0;j<n;j++) if(line[j]=='1') adj[i]|=1ULL<<j;}
  u64 all=(n==64)?~0ULL:((1ULL<<n)-1);
  if(del==-2){printf("count=%llu\n",count(all));}
  else if(del==-1){for(int v=0;v<n;v++){u64 c=count(all&~(1ULL<<v)); printf("del %d deg %d count=%llu\n",v,__builtin_popcountll(adj[v]),c);}}
  else printf("count=%llu\n",count(all&~(1ULL<<del)));
  return 0;
}
