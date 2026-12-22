/* Definition-level brute force: F_3(n) by subset enumeration; products of ALL 3-subsets compared directly. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int n,A[64],best; static unsigned char used[64*64*64];
static void rec(int x,int k){ if(k>best)best=k; if(x>n||k+n-x+1<=best)return;
  int m=0,p[2048],ok=1; for(int i=0;i<k;i++)for(int j=i+1;j<k;j++){int q=A[i]*A[j]*x;if(used[q]){ok=0;goto d;}used[q]=1;p[m++]=q;}
  d: if(ok){A[k]=x;rec(x+1,k+1);} while(m)used[p[--m]]=0; rec(x+1,k);}
int main(int c,char**v){int M=atoi(v[1]);for(n=1;n<=M;n++){best=0;rec(1,0);printf("%d %d\n",n,best);fflush(stdout);}}
