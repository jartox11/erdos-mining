/* fkm2.c -- exact count of the integers in [1, X] that are a sum of m k-th powers
 *          of non-negative integers (mode 0) or of positive integers (mode 1).
 *          Same counting as fkm.c; the lower limit of the last variable is updated
 *          incrementally, which makes small cache-sized windows cheap.
 *
 * The range is cut into windows of W consecutive integers (jW, (j+1)W].  For each window a
 * fresh bitmap of W bits is filled by enumerating every non-decreasing tuple
 *     a_1 <= a_2 <= ... <= a_m,   lo <= a_1^k + ... + a_m^k <= hi,
 * the last variable being confined to the window by an exact integer k-th root
 * (table of k-th powers; the float guess is only a starting point).  The program
 * prints the number of set bits in each sub-block of SUB integers, so f(x) is exact at
 * every multiple of SUB.
 *
 * Build:  gcc -O3 -march=native -fopenmp -o fkm2 fkm2.c -lm
 * Run:    ./fkm2 k m X W SUB threads mode > counts.txt
 *         (W a multiple of SUB, SUB a multiple of 64)
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <omp.h>

typedef uint64_t u64;
typedef unsigned __int128 u128;

static int K, M, MODE;
static u64 X, W, SUB;
static u64 *pw; static u64 NB;          /* pw[i] = i^k for 0 <= i <= NB+1 (pw[NB+1] > X) */

static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }

/* least a with a^k >= y (y >= 0), by a float guess corrected with the exact table */
static inline u64 root_up(u64 y) {
    if (y == 0) return 0;
    u64 a = (u64)pow((double)y, 1.0 / K);
    if (a > NB + 1) a = NB + 1;
    while (a > 0 && pw[a - 1] >= y) a--;
    while (pw[a] < y) a++;               /* pw[NB+1] > X >= y stops this */
    return a;
}

typedef struct { u64 *bm; u64 lo, hi; u64 tuples; } ctx_t;

/* innermost two variables: b = a_{m-1} >= amin and c = a_m >= b, with
 * lo <= part + b^k + c^k <= hi.  The lower limit of c decreases as b grows, so it is
 * updated by steps instead of taking a root for every b. */
static void last_two(ctx_t *c, u64 amin, u64 part) {
    u64 *bm = c->bm; u64 cnt = 0;
    u64 clo = 0; int have = 0;
    for (u64 b = amin; b <= NB; b++) {
        u128 least = (u128)part + (u128)2 * pw[b];
        if (least > c->hi) break;
        u64 p2 = part + pw[b];
        u64 need = (p2 >= c->lo) ? 0 : c->lo - p2;      /* c^k >= need */
        if (!have) { clo = root_up(need); have = 1; }
        else { while (clo > 0 && pw[clo - 1] >= need) clo--; }
        u64 a = clo < b ? b : clo;
        u64 room = c->hi - p2, base = c->lo - p2;      /* index = pw[a] - base (mod 2^64) */
        for (; pw[a] <= room; a++) { u64 idx = pw[a] - base; bm[idx >> 6] |= (u64)1 << (idx & 63); cnt++; }
    }
    c->tuples += cnt;
}

/* depth d (0-based) chooses a_{d+1} >= amin; part = sum of the chosen powers */
static void rec(ctx_t *c, int d, u64 amin, u64 part) {
    if (d == M - 2) { last_two(c, amin, part); return; }
    if (d == M - 1) {                      /* only reached when M == 1 */
        u64 need = (part >= c->lo) ? 0 : c->lo - part;
        u64 a = root_up(need);
        if (a < amin) a = amin;
        u64 room = c->hi - part, base = c->lo - part;
        u64 *bm = c->bm; u64 cnt = 0;
        for (; pw[a] <= room; a++) { u64 idx = pw[a] - base; bm[idx >> 6] |= (u64)1 << (idx & 63); cnt++; }
        c->tuples += cnt;
        return;
    }
    int rem = M - d;                     /* variables still to choose, all >= a */
    for (u64 a = amin; a <= NB; a++) {
        u128 least = (u128)part + (u128)rem * pw[a];
        if (least > c->hi) break;
        rec(c, d + 1, a, part + pw[a]);
    }
}

int main(int argc, char **argv) {
    if (argc < 8) { fprintf(stderr, "usage: %s k m X W SUB threads mode(0 nonneg,1 positive)\n", argv[0]); return 2; }
    K = atoi(argv[1]); M = atoi(argv[2]);
    X = strtoull(argv[3], 0, 10); W = strtoull(argv[4], 0, 10); SUB = strtoull(argv[5], 0, 10);
    int T = atoi(argv[6]); MODE = atoi(argv[7]);
    if (W % SUB || SUB % 64) { fprintf(stderr, "W must be a multiple of SUB and SUB a multiple of 64\n"); return 2; }
    omp_set_num_threads(T);

    /* table of k-th powers up to the first one exceeding X */
    size_t cap = 1024; pw = malloc(cap * 8); NB = 0;
    for (u64 i = 0;; i++) {
        u128 p = 1; int over = 0;
        for (int e = 0; e < K; e++) { p *= i; if (p > ((u128)1 << 100)) { over = 1; break; } }
        if (i + 2 > cap) { cap *= 2; pw = realloc(pw, cap * 8); }
        if (over || p > (u128)X) { pw[i] = (p > (u128)UINT64_MAX || over) ? UINT64_MAX : (u64)p; NB = i - 1; break; }
        pw[i] = (u64)p;
    }
    u64 nwin = (X + W - 1) / W, nsub = W / SUB;
    u64 *cnt = calloc(nwin * nsub, 8), *tup = calloc(nwin, 8);
    fprintf(stderr, "k=%d m=%d X=%llu W=%llu SUB=%llu mode=%d max base=%llu windows=%llu threads=%d\n", K, M,
            (unsigned long long)X, (unsigned long long)W, (unsigned long long)SUB, MODE, (unsigned long long)NB, (unsigned long long)nwin, T);
    double t0 = now(); u64 done = 0;
    #pragma omp parallel
    {
        u64 *bm = malloc(W / 8);
        #pragma omp for schedule(dynamic, 1)
        for (u64 jj = 0; jj < nwin; jj++) {
            u64 j = nwin - 1 - jj;       /* heaviest windows first */
            ctx_t c; c.bm = bm; c.lo = j * W + 1; c.hi = (j + 1) * W; if (c.hi > X) c.hi = X; c.tuples = 0;
            memset(bm, 0, W / 8);
            rec(&c, 0, (u64)MODE, 0);
            tup[j] = c.tuples;
            for (u64 s = 0; s < nsub; s++) {
                u64 pc = 0; const u64 *q = bm + s * (SUB / 64);
                for (u64 i = 0; i < SUB / 64; i++) pc += (u64)__builtin_popcountll(q[i]);
                cnt[j * nsub + s] = pc;
            }
            #pragma omp critical
            { done++; if (done % 16 == 0 || done == nwin) fprintf(stderr, "windows %llu/%llu  %.0f s\n", (unsigned long long)done, (unsigned long long)nwin, now() - t0); }
        }
        free(bm);
    }
    u64 f = 0, tt = 0;
    printf("# k=%d m=%d mode=%d X=%llu : x  f(x)  (f = number of n in [1,x] that are sums of %d %s %d-th powers)\n", K, M, MODE,
           (unsigned long long)X, M, MODE ? "positive" : "non-negative", K);
    for (u64 j = 0; j < nwin; j++) {
        tt += tup[j];
        for (u64 s = 0; s < nsub; s++) {
            f += cnt[j * nsub + s];
            u64 x = j * W + (s + 1) * SUB;
            if (x > X) { x = X; printf("%llu %llu\n", (unsigned long long)x, (unsigned long long)f); break; }
            printf("%llu %llu\n", (unsigned long long)x, (unsigned long long)f);
        }
    }
    printf("# tuples visited (non-decreasing, sum in [1,X]) = %llu ; total f(X) = %llu ; %.0f s\n", (unsigned long long)tt, (unsigned long long)f, now() - t0);
    return 0;
}
