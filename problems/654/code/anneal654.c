// Erdős #654: recocido sobre puntos (u, v*sqrt(K)), u,v enteros (con EIS=1: u≡v mód 2, retículo triangular si K=3).
// Busca n puntos sin cuatro concíclicos (y, con GP=1, sin tres alineados) con R(p) <= T para todo p.
// uso: ./anneal654 n T K RAD semilla iters EIS GP segundos
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
typedef long long ll;
static unsigned int st;
static double rnd(void){st+=0x6D2B79F5u;unsigned int t=st;t=(t^(t>>15))*(t|1u);t^=t+(t^(t>>7))*(t|61u);return ((t^(t>>14))>>0)/4294967296.0;}
static int ri(int a){return (int)(rnd()*a);}
int n,T,K,RAD,EIS,GP;
int P[32][2];
static int okpt(int u,int v){return abs(u)<=RAD&&abs(v)<=RAD&&(!EIS||(((u+v)&1)==0));}
static int cmpll(const void*a,const void*b){ll x=*(const ll*)a,y=*(const ll*)b;return x<y?-1:x>y;}
static int Rv[32];
static double energy(int*eo,int*co){
  int e=0,sum=0,c=0;ll d[32];
  for(int i=0;i<n;i++){int m=0;for(int j=0;j<n;j++)if(j!=i){ll a=P[i][0]-P[j][0],b=P[i][1]-P[j][1];d[m++]=a*a+K*b*b;}
    qsort(d,m,sizeof(ll),cmpll);int r=1;for(int j=1;j<m;j++)if(d[j]!=d[j-1])r++;Rv[i]=r;if(r>T)e+=r-T;sum+=r;}
  for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)for(int cc=b+1;cc<n;cc++){
    ll x1=P[b][0]-P[a][0],y1=P[b][1]-P[a][1],x2=P[cc][0]-P[a][0],y2=P[cc][1]-P[a][1];
    ll col=x1*y2-x2*y1; if(col==0){if(GP)c++;continue;}
    ll s1=x1*x1+K*y1*y1,s2=x2*x2+K*y2*y2;
    ll m1=x1*y2-x2*y1, m2=s1*y2-s2*y1, m3=s1*x2-s2*x1;
    for(int d2=cc+1;d2<n;d2++){ll x3=P[d2][0]-P[a][0],y3=P[d2][1]-P[a][1];ll s3=x3*x3+K*y3*y3;
      if(s3*m1-x3*m2+y3*m3==0)c++;}}
  *eo=e;*co=c;return 10.0*e+6.0*c+0.05*sum;}
int main(int argc,char**argv){
  n=atoi(argv[1]);T=atoi(argv[2]);K=atoi(argv[3]);RAD=atoi(argv[4]);st=(unsigned)atoi(argv[5]);ll ITERS=atoll(argv[6]);EIS=atoi(argv[7]);GP=atoi(argv[8]);double secs=atof(argv[9]);
  time_t t0=time(NULL);int found=0;
  for(int rep=0;;rep++){
    if(difftime(time(NULL),t0)>secs)break;
    for(int i=0;i<n;){int u=ri(2*RAD+1)-RAD,v=ri(2*RAD+1)-RAD;if(!okpt(u,v))continue;int dup=0;for(int j=0;j<i;j++)if(P[j][0]==u&&P[j][1]==v)dup=1;if(dup)continue;P[i][0]=u;P[i][1]=v;i++;}
    int e,c;double E=energy(&e,&c);
    for(ll it=0;it<ITERS;it++){
      double fr=1.0-(double)it/ITERS;double temp=2.0*fr*fr+0.15;
      int i=ri(n),ou=P[i][0],ov=P[i][1],nu,nv;
      if(rnd()<0.6){int du=ri(3)-1,dv=ri(3)-1;if(EIS){static const int S[6][2]={{2,0},{-2,0},{1,1},{1,-1},{-1,1},{-1,-1}};int q=ri(6);du=S[q][0];dv=S[q][1];}nu=ou+du;nv=ov+dv;}
      else{nu=ri(2*RAD+1)-RAD;nv=ri(2*RAD+1)-RAD;}
      if(!okpt(nu,nv))continue;int dup=0;for(int j=0;j<n;j++)if(P[j][0]==nu&&P[j][1]==nv)dup=1;if(dup)continue;
      P[i][0]=nu;P[i][1]=nv;int e2,c2;double E2=energy(&e2,&c2);
      if(E2<=E||rnd()<exp((E-E2)/temp)){E=E2;e=e2;c=c2;
        if(e==0&&c==0){energy(&e2,&c2);printf("FOUND n=%d T=%d K=%d EIS=%d GP=%d R=",n,T,K,EIS,GP);for(int j=0;j<n;j++)printf("%d%s",Rv[j],j<n-1?",":"");printf(" P=[");for(int j=0;j<n;j++)printf("[%d,%d]%s",P[j][0],P[j][1],j<n-1?",":"");printf("]\n");fflush(stdout);found++;break;}
      }else{P[i][0]=ou;P[i][1]=ov;}
      if((it&0xFFFF)==0&&difftime(time(NULL),t0)>secs)break;
    }
    if(found>=5)break;
  }
  fprintf(stderr,"fin n=%d T=%d K=%d EIS=%d GP=%d found=%d\n",n,T,K,EIS,GP,found);return 0;}
