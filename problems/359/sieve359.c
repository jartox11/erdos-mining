/* Erdős #359 — MacMahon's segmented numbers (OEIS A002048), exact census below 2^LOG.
 *
 * C/OpenMP version of sieve359.mjs (same lemmas, WRITEUP sections 2 and 3; 64-bit integers).
 *   S = {1} ∪ {N >= 2 : N is not the sum of two or more consecutive terms of S}.
 *   Bitmap G: bit N set  <=>  N is the sum of a block.  Terms are the zero bits.
 *   Frontier lemma: if S is known below T and P is its largest term below T, every block containing a term >= T
 *   has sum >= T + P, so [T, T + P) is decided by blocks of terms < T.
 * For every block length m the current block (first term, last term, sum) is kept for the whole run and slid
 * one term at a time.  In a stage the lengths are shared out among the threads; bits are set with atomic OR.
 *
 * build:  gcc -O2 -fopenmp -o sieve359 sieve359.c -lm
 * usage:  ./sieve359 <log2 limit> <threads> <output prefix>
 * output: <prefix>_log.txt (one line per stage), <prefix>_census.txt, <prefix>_first_100000_terms.txt
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <omp.h>

typedef uint64_t u64;
static uint32_t *G;

static inline uint32_t word(u64 i) { return __atomic_load_n(&G[i], __ATOMIC_RELAXED); }

/* least y > x with bit y clear and y < T; returns T if there is none */
static inline u64 next_term(u64 x, u64 T) {
    u64 y = x + 1;
    if (y >= T) return T;
    u64 i = y >> 5; unsigned b = (unsigned)(y & 31);
    uint32_t z = (~word(i)) >> b;
    if (z) { y = (i << 5) + b + (u64)__builtin_ctz(z); return y < T ? y : T; }
    u64 iend = (T - 1) >> 5;
    for (i++; i <= iend; i++) {
        z = ~word(i);
        if (z) { y = (i << 5) + (u64)__builtin_ctz(z); return y < T ? y : T; }
    }
    return T;
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: %s <log2 limit> <threads> <prefix>\n", argv[0]); return 1; }
    int LOG = atoi(argv[1]), NW = atoi(argv[2]);
    const char *prefix = argv[3];
    u64 LIMIT = (u64)1 << LOG;
    omp_set_num_threads(NW);
    G = calloc(LIMIT / 32 + 2, sizeof(uint32_t));
    u64 MCAP = (u64)ceil(sqrt(2.0 * (double)LIMIT)) + 8;
    u64 *U = malloc(MCAP * sizeof(u64)), *W = malloc(MCAP * sizeof(u64)), *SS = malloc(MCAP * sizeof(u64));
    if (!G || !U || !W || !SS) { perror("alloc"); return 1; }
    G[0] = 1;                                   /* 0 is not a positive integer */

    /* start: dense sieve below T0 by last term */
    const u64 T0 = 4096;
    {
        unsigned char *is = calloc(T0 + 1, 1); u64 *terms = malloc(T0 * sizeof(u64)); long nt = 0;
        for (u64 v = 1; v < T0; v++) {
            if (is[v]) continue;
            u64 s = v;
            for (long i = nt - 1; i >= 0; i--) { s += terms[i]; if (s >= T0) break; is[s] = 1; }
            terms[nt++] = v;
        }
        for (u64 v = 1; v < T0; v++) if (is[v]) G[v >> 5] |= (uint32_t)1 << (v & 31);
        free(is); free(terms);
    }
    char name[512];
    snprintf(name, sizeof name, "%s_log.txt", prefix);
    FILE *lg = fopen(name, "w");

    u64 T = T0, mmax = 1;
    u64 firstCount = 1, firstLast = 1, firstSum = 1;   /* the first firstCount terms end at firstLast, sum firstSum */
    /* census */
    u64 count = 0, scanned = 1, nextPow = 1, nextTen = 1;
    u64 powk[64], powc[64], tenn[32], tent[32]; int np = 0, nten = 0;

    while (T < LIMIT) {
        u64 P = T - 1; while ((G[P >> 5] >> (P & 31)) & 1) P--;
        u64 Tnext = T + P < LIMIT ? T + P : LIMIT;
        for (;;) {                                     /* new block lengths */
            u64 t = next_term(firstLast, T);
            if (t >= T) break;                         /* the next first term is not known yet */
            if (firstSum + t >= Tnext) break;
            firstCount++; firstLast = t; firstSum += t;
            u64 m = firstCount;
            if (m > mmax) { if (m >= MCAP) { fprintf(stderr, "MCAP\n"); return 1; } U[m] = 1; W[m] = t; SS[m] = firstSum; mmax = m; }
        }
        double t0 = omp_get_wtime();
        u64 marks = 0;
        #pragma omp parallel for schedule(dynamic, 1) reduction(+:marks)
        for (u64 m = 2; m <= mmax; m++) {
            u64 u = U[m], w = W[m], S = SS[m];
            while (S < Tnext) {
                __atomic_fetch_or(&G[S >> 5], (uint32_t)1 << (S & 31), __ATOMIC_RELAXED);
                marks++;
                u64 w2 = next_term(w, T);
                if (w2 >= T) break;                    /* the next block needs a term that is not known yet */
                u64 u2 = next_term(u, T);
                S += w2 - u; u = u2; w = w2;
            }
            U[m] = u; W[m] = w; SS[m] = S;
        }
        /* census of [scanned, Tnext) */
        for (u64 v = scanned; v < Tnext; v++) {
            if ((v & 31) == 0 && v + 32 <= Tnext && G[v >> 5] == 0xFFFFFFFFu) { v += 31; continue; }
            if ((G[v >> 5] >> (v & 31)) & 1) continue;
            count++;
            if (count == nextTen) { tenn[nten] = count; tent[nten++] = v; nextTen *= 10; }
            while (nextPow <= v) { powk[np] = nextPow; powc[np++] = count - (nextPow == v ? 0 : 1); nextPow *= 2; }
        }
        scanned = Tnext;
        char line[512];
        snprintf(line, sizeof line, "stage [%llu, %llu): P=%llu mmax=%llu marks=%llu terms_below=%llu sec=%.1f",
                 (unsigned long long)T, (unsigned long long)Tnext, (unsigned long long)P, (unsigned long long)mmax,
                 (unsigned long long)marks, (unsigned long long)count, omp_get_wtime() - t0);
        puts(line); fflush(stdout); fprintf(lg, "%s\n", line); fflush(lg);
        T = Tnext;
    }
    fclose(lg);
    snprintf(name, sizeof name, "%s_census.txt", prefix);
    FILE *f = fopen(name, "w");
    fprintf(f, "# A002048 below 2^%d: A(x) = number of terms <= x\nk  A(2^k)\n", LOG);
    for (int i = 0; i < np; i++) fprintf(f, "%d  %llu\n", (int)llround(log2((double)powk[i])), (unsigned long long)powc[i]);
    fprintf(f, "terms below 2^%d: %llu\n\nn  a(n)\n", LOG, (unsigned long long)count);
    for (int i = 0; i < nten; i++) fprintf(f, "%llu  %llu\n", (unsigned long long)tenn[i], (unsigned long long)tent[i]);
    fclose(f);
    snprintf(name, sizeof name, "%s_first_100000_terms.txt", prefix);
    f = fopen(name, "w");
    { long c = 0; for (u64 v = 1; c < 100000 && v < LIMIT; v++) if (!((G[v >> 5] >> (v & 31)) & 1)) { fprintf(f, "%llu\n", (unsigned long long)v); c++; } }
    fclose(f);
    return 0;
}
