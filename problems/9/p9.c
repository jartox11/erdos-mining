/* Erdos #9 / OEIS A156695: all odd n in [LO, HI) that are NOT of the form p + 2^a + 2^b
 * with p prime and a, b >= 1.
 *
 * Step 1 (filter, exact): with a segmented sieve of the odd numbers, P = primes,
 *   C[m] = 1 iff m - 2^b is prime for some 1 <= b <= 20,
 *   S[n] = 1 iff C[n - 2^a] = 0 for every 1 <= a <= 20   (n - 2^a <= 0 counts as C = 0).
 * Every n we are looking for has S[n] = 1 (it has no representation at all).
 * Step 2 (decision, exact): for each n with S[n] = 1, test n - 2^a - 2^b for EVERY a >= b >= 1 with
 * 2^a + 2^b < n by a deterministic Miller-Rabin test (first 12 prime bases: a proof below 3.3e24).
 * n is printed iff none is prime.
 *
 * usage: p9 LO HI      (LO, HI even, LO >= 0, HI <= 2^62).  Output lines:
 *   MEMBER n
 *   DONE LO HI primes=<number of odd primes in [LO,HI)> survivors=<#S> members=<count>
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
typedef unsigned long long u64; typedef unsigned __int128 u128;
#define NB 20                      /* shifts 2^1 .. 2^NB in the filter */
#define MARGIN (1ULL<<(NB+1))      /* numbers needed below LO */
#define SEGBITS (1ULL<<25)         /* odd numbers per segment */

static u64 mulmod(u64 a,u64 b,u64 m){ return (u64)((u128)a*b%m); }
static u64 powmod(u64 a,u64 e,u64 m){ u64 r=1; a%=m; while(e){ if(e&1) r=mulmod(r,a,m); a=mulmod(a,a,m); e>>=1; } return r; }
static int is_prime(u64 n){
    static const u64 B[12]={2,3,5,7,11,13,17,19,23,29,31,37};
    if(n<2) return 0;
    for(int i=0;i<12;i++){ if(n%B[i]==0) return n==B[i]; }
    u64 d=n-1; int s=0; while(!(d&1)){ d>>=1; s++; }
    for(int i=0;i<12;i++){
        u64 x=powmod(B[i],d,n); if(x==1||x==n-1) continue;
        int comp=1; for(int r=1;r<s;r++){ x=mulmod(x,x,n); if(x==n-1){ comp=0; break; } }
        if(comp) return 0;
    }
    return 1;
}
static int is_member(u64 n){        /* exact definition */
    for(int a=1;a<63 && (1ULL<<a)<n;a++) for(int b=1;b<=a;b++){
        u64 t=(1ULL<<a)+(1ULL<<b); if(t>=n) break;
        if(is_prime(n-t)) return 0;
    }
    return 1;
}
/* dst = src shifted towards higher indices by s bits (bit i of dst = bit i-s of src), fill = bit for i < s */
static void shift_up(u64 *dst,const u64 *src,u64 nw,u64 s,int fill){
    u64 ws=s>>6; int bs=(int)(s&63);
    for(u64 w=0;w<nw;w++){
        u64 v;
        if(w<ws) v=fill?~0ULL:0;
        else {
            u64 lo=src[w-ws]; u64 hi=(w-ws>=1)?src[w-ws-1]:(fill?~0ULL:0);
            v = bs? (lo<<bs)|(hi>>(64-bs)) : lo;
            if(w==ws && fill && bs) v|=((1ULL<<bs)-1);   /* already covered by hi fill; keep explicit */
        }
        dst[w]=v;
    }
}
int main(int argc,char**argv){
    if(argc<3){ fprintf(stderr,"usage: p9 LO HI\n"); return 2; }
    u64 LO=strtoull(argv[1],0,10), HI=strtoull(argv[2],0,10);
    if((LO&1)||(HI&1)||HI<=LO||HI>(1ULL<<62)){ fprintf(stderr,"bad range\n"); return 2; }
    u64 root=(u64)sqrtl((long double)HI)+2;
    char *sv=calloc(root+1,1); unsigned *pr=malloc(sizeof(unsigned)*(root/2+10)); u64 np=0;
    for(u64 i=3;i<=root;i+=2){ if(!sv[i]){ pr[np++]=(unsigned)i; for(u64 j=i*i;j<=root;j+=2*i) sv[j]=1; } }
    u64 nprimes=0,nsurv=0,nmem=0;
    u64 margin_idx=MARGIN/2;                      /* odd numbers in the margin */
    u64 nw_main=SEGBITS/64, nw_marg=margin_idx/64, nw=nw_main+nw_marg;
    u64 *P=malloc(8*nw),*C=malloc(8*nw),*S=malloc(8*nw),*T=malloc(8*nw);
    for(u64 lo=LO; lo<HI; lo+=2*SEGBITS){
        u64 hi=lo+2*SEGBITS; if(hi>HI) hi=HI;
        /* extended window: odd numbers base, base+2, ... ; base = lo - MARGIN + 1, or negative -> start flag */
        int start = (lo < MARGIN);                /* window reaches below 1 */
        long long base = (long long)lo - (long long)MARGIN + 1;    /* odd; may be negative */
        /* P: bit i <-> number base + 2i ; prime flag */
        for(u64 w=0;w<nw;w++) P[w]=~0ULL;
        u64 top=(u64)((long long)base+2*(long long)(nw*64));        /* exclusive upper number */
        for(u64 k=0;k<np;k++){
            u64 p=pr[k]; if(p*p>=top) break;
            long long first=(long long)(p*p);
            if(first<base){ long long r=(base - first)%(long long)(2*p); first = base + (r? (long long)(2*p)-r : 0); }
            for(u64 i=(u64)((first-base)/2); i<nw*64; i+=p) P[i>>6]&=~(1ULL<<(i&63));
        }
        if(start){ /* clear numbers < 3 (i.e. base+2i <= 1) */
            for(u64 i=0;i<nw*64;i++){ long long v=base+2*(long long)i; if(v>=3) break; P[i>>6]&=~(1ULL<<(i&63)); }
        }
        /* C = OR_b shift(P, 2^(b-1)) ;  fill 0 */
        memset(C,0,8*nw);
        for(int b=1;b<=NB;b++){ shift_up(T,P,nw,1ULL<<(b-1),0); for(u64 w=0;w<nw;w++) C[w]|=T[w]; }
        /* S = AND_a shift(~C, 2^(a-1)) ; fill 1 (numbers below the window: irrelevant unless start, where they are <= 0) */
        for(u64 w=0;w<nw;w++){ C[w]=~C[w]; S[w]=~0ULL; }
        if(start){ /* numbers <= 0 inside the window must count as "no representation": ~C = 1 there (C was 0: yes) */ }
        for(int a=1;a<=NB;a++){ shift_up(T,C,nw,1ULL<<(a-1),1); for(u64 w=0;w<nw;w++) S[w]&=T[w]; }
        /* scan the main part: indices margin_idx .. margin_idx + (hi-lo)/2 - 1  <-> odd numbers lo+1 .. hi-1 */
        u64 i0=margin_idx, i1=margin_idx+(hi-lo)/2;
        for(u64 i=i0;i<i1;i++){
            if(P[i>>6]>>(i&63)&1) nprimes++;
            if(S[i>>6]>>(i&63)&1){
                nsurv++;
                u64 n=(u64)(base+2*(long long)i);
                if(is_member(n)){ nmem++; printf("MEMBER %llu\n",n); }
            }
        }
    }
    printf("DONE %llu %llu primes=%llu survivors=%llu members=%llu\n",LO,HI,nprimes,nsurv,nmem);
    return 0;
}
