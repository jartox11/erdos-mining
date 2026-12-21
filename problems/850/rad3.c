/* Erdos #850: exhaustive search for y <= Y with rad(y(y+1)(y+2)) < K*y.
 *
 * Completeness: if rho = rad(y(y+1)(y+2)) < K*y then, with R_i = rad(y+i),
 * R_0 R_1 R_2 <= 2 rho < 2 K y, so some m in {y, y+1, y+2} has rad(m)^3 < 2KY.
 * We enumerate every m <= Y+2 with rad(m) <= B, where B is the least integer with B^3 >= 2KY (see main),
 * and for each m examine y = m, m-1, m-2.
 *
 * Radical of a neighbour n: trial division by every prime <= PMAX gives n = s*c, where every prime
 * factor of c exceeds PMAX.  Since n <= Y+2 < (PMAX+1)^4, c has at most 3 prime factors, so:
 *   c == 1               rad(n) = rad(s)                       (exact)
 *   c <= PMAX^2+2*PMAX   c is prime, rad(n) = rad(s)*c         (exact)
 *   c = q^2 or q^3       q is prime, rad(n) = rad(s)*q         (exact)
 *   otherwise            c is prime, pq, pqr (rad = c) or p^2 q (rad = pq >= sqrt(c*(PMAX+1)))
 *                        so rad(n) >= rad(s)*floor(sqrt(c))*LSQ, LSQ = floor(sqrt(PMAX+1))   (lower bound)
 * A triple is rejected when the product of the (lower bounds of the) three radicals, halved if y is
 * even, is >= K*y.  Anything not rejected is printed: HIT (all radicals exact) or UNRESOLVED.
 *
 * usage: rad3 Y K workers worker_id
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
typedef unsigned long long u64;
typedef unsigned __int128 u128;

#define PMAX 31699
static u64 Y, K, B;
static int W, WID;
static unsigned *bp; static int nbp;            /* primes <= B */
static unsigned tp[4000]; static u64 tinv[4000], tlim[4000]; static int ntp;   /* odd primes <= PMAX */
static u64 n_tested, n_triples, n_hit, n_unres, chk;
static u64 task;

static u64 isqrt64(u64 n){ u64 r=(u64)sqrtl((long double)n); while(r*r>n) r--; while((r+1)*(r+1)<=n) r++; return r; }
static u64 icbrt64(u64 n){ u64 r=(u64)cbrtl((long double)n); while(r*r*r>n) r--; while((r+1)*(r+1)*(r+1)<=n) r++; return r; }

/* returns a lower bound of rad(n); *exact = 1 if it is rad(n) */
static u64 radlb(u64 n, int *exact){
    u64 r=1;
    if(!(n&1)){ r=2; n>>=__builtin_ctzll(n); }
    for(int i=0;i<ntp && n>1;i++){
        u64 q=n*tinv[i];
        if(q<=tlim[i]){ r*=tp[i]; n=q; for(;;){ q=n*tinv[i]; if(q>tlim[i]) break; n=q; } }
        else if((u64)tp[i]*tp[i]>n) break;       /* n is prime */
    }
    *exact=1;
    if(n==1) return r;
    if(n<=(u64)PMAX*PMAX+2ULL*PMAX) return r*n;   /* n < (PMAX+1)^2 with no prime factor <= PMAX: prime */
    u64 s=isqrt64(n); if(s*s==n) return r*s;
    u64 c=icbrt64(n); if(c*c*c==n) return r*c;
    *exact=0;
    return r*s*178;                               /* floor(sqrt(31700)) = 178 */
}

static void triple(u64 y, u64 ra, int ea, u64 rb, int eb, u64 rc, int ec){
    /* ra,rb,rc lower bounds for rad(y), rad(y+1), rad(y+2) */
    n_triples++;
    u128 lim=(u128)K*y; if(!(y&1)) lim*=2;        /* need ra*rb*rc < lim */
    u128 p=(u128)ra*rb;
    if(p>=lim) return;
    p*=rc;                                         /* no overflow: p < lim <= 2*K*Y < 2^64 (K <= 8, Y < 2^60) and rc < 2^64 */
    if(p>=lim) return;
    if(ea&&eb&&ec){ n_hit++; printf("HIT %llu %llu %llu %llu\n", y, ra, rb, rc); }
    else { n_unres++; printf("UNRESOLVED %llu\n", y); }
}

static void test(u64 m, u64 r){
    n_tested++; chk+=m*0x9E3779B97F4A7C15ULL^r;
    int e[5]; u64 v[5];                            /* index j <-> m-2+j */
    for(int j=0;j<5;j++){
        if(j==2){ v[j]=r; e[j]=1; continue; }
        u64 n=m-2+j;
        if(m+j<3 || n>Y+2){ v[j]=0; e[j]=0; continue; }   /* n < 1 or out of range */
        v[j]=radlb(n,&e[j]);
    }
    for(int off=0;off<3;off++){                    /* y = m-off, numbers y,y+1,y+2 <-> j = 2-off .. 4-off */
        if(m<=(u64)off) continue;
        u64 y=m-off; if(y>Y) continue;
        int j=2-off;
        triple(y, v[j],e[j], v[j+1],e[j+1], v[j+2],e[j+2]);
    }
}

/* Work split: a "task" is either a depth-0 node p^e (tested alone) or a whole subtree hanging from a
 * depth-0 node through one second prime q.  Every worker walks depths 0 and 1 identically, so the task
 * counter is the same in all of them; worker WID handles tasks with number = WID mod W. */
static void dfs(int idx, u64 r, u64 m, int depth, int own){
    for(int i=idx;i<nbp;i++){
        u64 p=bp[i];
        if(r*p>B) break;
        if(depth==1) own=((task++)%(u64)W==(u64)WID);
        u64 lim=(Y+2)/p;
        u64 mm=m;
        while(mm<=lim){
            mm*=p;
            if(depth==0){
                if((task++)%(u64)W==(u64)WID) test(mm,r*p);
                dfs(i+1,r*p,mm,1,0);
            } else if(own){
                test(mm,r*p);
                dfs(i+1,r*p,mm,depth+1,1);
            }
        }
    }
}

int main(int argc,char**argv){
    if(argc<5){ fprintf(stderr,"usage: rad3 Y K workers id\n"); return 2; }
    Y=strtoull(argv[1],0,10); K=strtoull(argv[2],0,10); W=atoi(argv[3]); WID=atoi(argv[4]);
    if(W<1 || WID<0 || WID>=W){ fprintf(stderr,"need 0 <= id < workers\n"); return 2; }
    if(K<1 || K>64 || (K>8 && Y>=(1ULL<<57))){ fprintf(stderr,"need 1 <= K <= 8 (K <= 64 allowed for Y < 2^57)\n"); return 2; }
    if(Y+2 >= 1009803912100000000ULL){ fprintf(stderr,"Y too large for PMAX (need Y+2 < 31700^4)\n"); return 2; }
    /* B = smallest integer with B^3 >= 2*K*Y  (then rad_min^3 < 2KY implies rad_min <= B) */
    u128 t=(u128)2*K*Y; B=(u64)cbrtl((long double)t); while((u128)B*B*B<t) B++; while(B>1 && (u128)(B-1)*(B-1)*(B-1)>=t) B--;
    u64 S = B>PMAX? B: PMAX;
    char *sv=calloc(S+1,1); bp=malloc(sizeof(unsigned)*(S/2+10));
    for(u64 i=2;i<=S;i++){ if(!sv[i]){ if(i<=B) bp[nbp++]=(unsigned)i;
            if(i>2 && i<=PMAX){ tp[ntp]=(unsigned)i; u64 inv=i; for(int k=0;k<6;k++) inv*=2-i*inv; tinv[ntp]=inv; tlim[ntp]=~0ULL/i; ntp++; }
            for(u64 j=i*i;j<=S;j+=i) sv[j]=1; } }
    if(WID==0){ /* m = 1 (rad 1) */ test(1,1); }
    dfs(0,1,1,0,0);
    printf("DONE Y=%llu K=%llu B=%llu W=%d id=%d tested=%llu triples=%llu hits=%llu unresolved=%llu chk=%llu\n",
           Y,K,B,W,WID,n_tested,n_triples,n_hit,n_unres,chk);
    return 0;
}
