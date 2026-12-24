// Column generation for the fractional sparse-ruler problem. usage: frac n k seconds seed out
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <omp.h>
#define TH 4.493409457909064
typedef double D;
static int V,NV,R,q; static int E[200],nd[40000]; static double T;
static D *P; // P[pairs][2q] flattened symmetric index
static int *pi_,*pj_,np;
static D *DS,*B0,*B1;
static int cmp(const void*a,const void*b){return *(int*)a-*(int*)b;}
static unsigned long long s0; static __thread unsigned long long st; 
static D U(){st^=st<<13;st^=st>>7;st^=st<<17;return (st>>11)*(1.0/9007199254740992.0);}
static void feats(const D*x,D*f){memset(f,0,R*sizeof(D));D c[200];for(int i=0;i<V;i++)c[i]=x[i]+x[V+i];
 for(int p=0;p<np;p++){D w=c[pi_[p]]*c[pj_[p]];if(w>0){D*z=P+(size_t)p*R;for(int e=0;e<R;e++)f[e]+=w*z[e];}}
 for(int i=0;i<V;i++){D a=x[i]*x[i],b=x[2*V]*c[i],d=x[2*V+1]*c[i];for(int e=0;e<R;e++)f[e]+=a*DS[i*R+e]+b*B0[i*R+e]+d*B1[i*R+e];}}
static void qmat(const D*w,D*Q){memset(Q,0,NV*NV*sizeof(D));
 for(int p=0;p<np;p++){D s=0,*z=P+(size_t)p*R;for(int e=0;e<R;e++)s+=z[e]*w[e];s/=2;int i=pi_[p],j=pj_[p];
  int a[2]={i,V+i},b[2]={j,V+j};for(int u=0;u<2;u++)for(int v=0;v<2;v++)Q[a[u]*NV+b[v]]=Q[b[v]*NV+a[u]]=s;}
 for(int i=0;i<V;i++){D s=0,b=0,d=0;for(int e=0;e<R;e++){s+=DS[i*R+e]*w[e];b+=B0[i*R+e]*w[e];d+=B1[i*R+e]*w[e];}
  Q[i*NV+i]+=s;int a[2]={i,V+i};for(int u=0;u<2;u++){Q[a[u]*NV+2*V]=Q[2*V*NV+a[u]]=b/2;Q[a[u]*NV+2*V+1]=Q[(2*V+1)*NV+a[u]]=d/2;}}}
static D asc(const D*Q,D*x,int it){D g[402],s=0;for(int i=0;i<NV;i++)s+=x[i];for(int i=0;i<NV;i++)x[i]/=s;D v=0,old=0;
 for(int t=0;t<it;t++){v=0;for(int i=0;i<NV;i++){D a=0;const D*r=Q+i*NV;for(int j=0;j<NV;j++)a+=r[j]*x[j];g[i]=a;v+=a*x[i];}
  s=0;for(int i=0;i<NV;i++){x[i]*=g[i]*g[i];s+=x[i];}for(int i=0;i<NV;i++)x[i]/=s; if(t%50==49){if(v-old<1e-12)break;old=v;}}
 for(int i=0;i<NV;i++)if(x[i]<1e-9)x[i]=0; v=0;for(int i=0;i<NV;i++){D a=0;for(int j=0;j<NV;j++)a+=Q[i*NV+j]*x[j];v+=a*x[i];}return v;}
#define MAXC 60000
static D *CX,*CF;static int nc=0;
static D *Bi,*xb,*y;static int *bas; // bas>=0 column; -1-e surplus e ; -100000-e artificial
static D *rhs;
static D costof(int b){return b>=0?1.0:(b<=-100000?50.0:0.0);}
static void colof(int b,D*a){if(b>=0)memcpy(a,CF+(size_t)b*R,R*sizeof(D));else{memset(a,0,R*sizeof(D));if(b<=-100000)a[-100000-b]=1;else a[-1-b]=-1;}}
static void refac(){D*A=malloc(sizeof(D)*R*R),*c=malloc(sizeof(D)*R);for(int j=0;j<R;j++){colof(bas[j],c);for(int i=0;i<R;i++)A[i*R+j]=c[i];}
 memset(Bi,0,sizeof(D)*R*R);for(int i=0;i<R;i++)Bi[i*R+i]=1;
 for(int c0=0;c0<R;c0++){int p=c0;for(int i=c0;i<R;i++)if(fabs(A[i*R+c0])>fabs(A[p*R+c0]))p=i;
  if(p!=c0)for(int j=0;j<R;j++){D t=A[p*R+j];A[p*R+j]=A[c0*R+j];A[c0*R+j]=t;t=Bi[p*R+j];Bi[p*R+j]=Bi[c0*R+j];Bi[c0*R+j]=t;}
  D d=1/A[c0*R+c0];for(int j=0;j<R;j++){A[c0*R+j]*=d;Bi[c0*R+j]*=d;}
  #pragma omp parallel for schedule(static)
  for(int i=0;i<R;i++)if(i!=c0){D f=A[i*R+c0];if(f!=0)for(int j=0;j<R;j++){A[i*R+j]-=f*A[c0*R+j];Bi[i*R+j]-=f*Bi[c0*R+j];}}}
 for(int i=0;i<R;i++){xb[i]=0;for(int j=0;j<R;j++)xb[i]+=Bi[i*R+j]*rhs[j];}free(A);free(c);}
static void dual(){memset(y,0,sizeof(D)*R);for(int i=0;i<R;i++){D c=costof(bas[i]);if(c!=0)for(int j=0;j<R;j++)y[j]+=c*Bi[i*R+j];}}
static D obj(){D s=0;for(int i=0;i<R;i++)s+=costof(bas[i])*xb[i];return s;}
static int simplex(int maxit){D*a=malloc(sizeof(D)*R),*al=malloc(sizeof(D)*R),*rc=malloc(sizeof(D)*MAXC);int it;
 for(it=0;it<maxit;it++){ if(it%300==299)refac(); dual();
  #pragma omp parallel for schedule(static)
  for(int c=0;c<nc;c++){D s=-1;D*f=CF+(size_t)c*R;for(int e=0;e<R;e++)s+=f[e]*y[e];rc[c]=s;}
  D best=1e-8;int en=0,ok=0;for(int c=0;c<nc;c++)if(rc[c]>best){best=rc[c];en=c;ok=1;}
  for(int e=0;e<R;e++)if(-y[e]>best){best=-y[e];en=-1-e;ok=1;}
  if(!ok)break; colof(en,a);
  for(int i=0;i<R;i++){D s=0,*b=Bi+i*R;for(int j=0;j<R;j++)s+=b[j]*a[j];al[i]=s;}
  D th=1e300;for(int i=0;i<R;i++)if(al[i]>1e-9){D r=(fmax(xb[i],0)+1e-10)/al[i];if(r<th)th=r;}
  if(th>1e299){fprintf(stderr,"unbounded\n");break;}
  int l=-1;for(int i=0;i<R;i++)if(al[i]>1e-9&&fmax(xb[i],0)/al[i]<=th&&(l<0||al[i]>al[l]))l=i;
  D t=fmax(xb[l],0)/al[l];for(int i=0;i<R;i++)xb[i]-=t*al[i];xb[l]=t;bas[l]=en;
  D d=1/al[l],*bl=Bi+l*R;for(int j=0;j<R;j++)bl[j]*=d;for(int i=0;i<R;i++)if(i!=l&&al[i]!=0){D f=al[i],*b=Bi+i*R;for(int j=0;j<R;j++)b[j]-=f*bl[j];}}
 refac();dual();free(a);free(al);free(rc);return it;}
static void save(const char*fn){char t[300];sprintf(t,"%s.tmp",fn);FILE*f=fopen(t,"w");fprintf(f,"%d\n",V);for(int i=0;i<=V;i++)fprintf(f,"%d ",E[i]);fprintf(f,"\n");
 for(int i=0;i<R;i++)if(bas[i]>=0&&xb[i]>1e-10){fprintf(f,"%.15g",xb[i]);D*x=CX+(size_t)bas[i]*NV;for(int j=0;j<NV;j++)fprintf(f," %.12g",x[j]);fprintf(f,"\n");}fclose(f);rename(t,fn);}
int main(int c,char**v){int n=atoi(v[1]),k=atoi(v[2]);D TL=atof(v[3]);s0=atoi(v[4]);int H=1<<k;V=0;int sub=c>6?atoi(v[6]):1; // half length = n*H/2; near an end cells have width max(1,2^floor(log2(x))/sub), at most H
 {int half=n*H/2,x=0;E[0]=0;V=0;while(x<half){int wd=1;while(2*wd*sub<=x&&2*wd<=H)wd*=2;if(x+wd>half)wd=half-x;x+=wd;E[++V]=x;}int h0=V;for(int i=h0-1;i>=0;i--)E[++V]=n*H-E[i];T=n*H;}NV=2*V+2;
 int m=0;for(int i=0;i<=V;i++)for(int j=0;j<=i;j++)nd[m++]=E[i]-E[j];qsort(nd,m,4,cmp);int u=0;for(int i=0;i<m;i++)if(!u||nd[i]!=nd[u-1])nd[u++]=nd[i];q=u-1;R=2*q;
 np=V*(V-1)/2;P=calloc((size_t)np*R,8);pi_=malloc(np*4);pj_=malloc(np*4);DS=calloc(V*R,8);B0=calloc(V*R,8);B1=calloc(V*R,8);
 int p=0;for(int i=0;i<V;i++)for(int j=i+1;j<V;j++,p++){pi_[p]=i;pj_[p]=j;for(int e=0;e<q;e++)for(int s=0;s<2;s++){D z=nd[e+s];D lo=fmax(E[i],E[j]-z),hi=fmin(E[i+1],E[j+1]-z);
  P[(size_t)p*R+2*e+s]=fmax(hi-lo,0)*T/((D)(E[i+1]-E[i])*(E[j+1]-E[j]));}}
 for(int i=0;i<V;i++){D w=E[i+1]-E[i];for(int e=0;e<q;e++){D mid=(nd[e]+nd[e+1])/2.0;for(int s=0;s<2;s++){DS[i*R+2*e+s]=fmax(1-nd[e+s]/w,0)*T/w;
  B0[i*R+2*e+s]=(E[i]<mid&&mid<E[i+1])*T/w;B1[i*R+2*e+s]=(T-E[i+1]<mid&&mid<T-E[i])*T/w;}}}
 CX=malloc(sizeof(D)*MAXC*NV);CF=malloc(sizeof(D)*MAXC*R);Bi=malloc(sizeof(D)*R*R);xb=malloc(sizeof(D)*R);y=malloc(sizeof(D)*R);bas=malloc(4*R);rhs=malloc(sizeof(D)*R);
 srand(s0);for(int i=0;i<R;i++){bas[i]=-100000-i;rhs[i]=1+1e-7*rand()/RAND_MAX;}
 D*bw=calloc(R,8),*w=calloc(R,8),sw=0;for(int e=0;e<q;e++)for(int t=0;t<200;t++){D x=(t+.5)/200,s=(nd[e]+(nd[e+1]-nd[e])*x)/T,z=(1-cos(TH*s))*(nd[e+1]-nd[e])/T/200;bw[2*e]+=z*(1-x);bw[2*e+1]+=z*x;}
 D bv=0,K0=2-2*sin(TH)/TH;D*Q=malloc(sizeof(D)*NV*NV);double t0=omp_get_wtime();printf("V %d filas %d K0 %.10f\n",V,R,K0);fflush(stdout);refac();
 D alph[5]={1,.4,.15,.05,.015};double ls=t0;D*lastw=calloc(R,8);
 for(int it=0;;it++){
  int nst=it?96:1200;D ls0=0;
  for(int a=0;a<(it?5:1);a++){sw=0;for(int e=0;e<R;e++){w[e]=it?alph[a]*fmax(y[e],0)+(1-alph[a])*bw[e]:bw[e];}
   qmat(w,Q);int base=nc;D*vals=malloc(sizeof(D)*nst);
   if(nc+nst>=MAXC){ // compact: keep basis and best reduced cost
     int kn=0;int*map=malloc(4*nc);D thr=-.02;char*inb=calloc(nc,1);for(int i=0;i<R;i++)if(bas[i]>=0)inb[bas[i]]=1;
     for(int cc=0;cc<nc;cc++){D s=-1;for(int e=0;e<R;e++)s+=CF[(size_t)cc*R+e]*y[e];map[cc]=-1;if(inb[cc]||(s>thr&&kn<MAXC/2)){map[cc]=kn;memmove(CX+(size_t)kn*NV,CX+(size_t)cc*NV,NV*8);memmove(CF+(size_t)kn*R,CF+(size_t)cc*R,R*8);kn++;}}
     for(int i=0;i<R;i++)if(bas[i]>=0)bas[i]=map[bas[i]];nc=kn;base=nc;free(map);free(inb);}
   #pragma omp parallel for schedule(dynamic)
   for(int r=0;r<nst;r++){st=(s0*1000003ULL+it*7919ULL+a*104729ULL+r+1)*0x9E3779B97F4A7C15ULL;for(int z=0;z<5;z++)U();D*x=CX+(size_t)(base+r)*NV;int wb=(int)(U()*R);
     if(it&&r%3==0&&bas[wb]>=0){memcpy(x,CX+(size_t)bas[wb]*NV,NV*8);for(int i=0;i<NV;i++)x[i]+=1e-5+ (r%2?.02*U()*U()*U():0);}
     else{D pw=1+7*U();for(int i=0;i<NV;i++)x[i]=pow(U(),pw)*(i<2*V?sqrt((E[i%V+1]-E[i%V])/(D)H):1)+1e-7;}
     vals[r]=asc(Q,x,it?1500:600);feats(x,CF+(size_t)(base+r)*R);}
   D mx=0;for(int r=0;r<nst;r++)if(vals[r]>mx)mx=vals[r];
   D sm=0;for(int e=0;e<R;e++)sm+=w[e]*rhs[e]; D lb=sm/mx; if(lb>ls0){ls0=lb;memcpy(lastw,w,R*8);} nc=base+nst;free(vals);}
  if(ls0>bv){bv=ls0;D s=0;for(int e=0;e<R;e++)s+=lastw[e];memcpy(bw,lastw,R*8);}
  int piv=simplex(4000);D o=obj(); // rescale bw so comparable with y
  D s1=0,s2=0;for(int e=0;e<R;e++){s1+=bw[e];s2+=fmax(y[e],0);}for(int e=0;e<R;e++)bw[e]*=s2/s1;
  double now=omp_get_wtime();if(it%5==0||now-t0>TL){printf("it %d t %.0f cols %d piv %d obj %.8f exc %.8f LBheur %.8f\n",it,now-t0,nc,piv,o,o-K0,bv);fflush(stdout);save(v[5]);}
  if(now-t0>TL||o-bv<3e-7){printf("FIN %.9f exc %.9f\n",o,o-K0);save(v[5]);break;}}
}
