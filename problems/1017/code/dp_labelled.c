/* Erdos #1017 -- exhaustive labelled dynamic programme.
 * cp(E) = minimum number of cliques in a partition of the edge set E.
 * For every one of the 2^C(n,2) labelled graphs on n vertices (n <= 8):
 *   cp(E) = 1 + min over cliques Q with a in E(Q) subseteq E of cp(E \ E(Q)),
 * where a is the lowest edge of E.  No graph generator, no isomorphism.
 * Output: histogram of labelled graphs by (edges, cp) and F(n,e) = max cp.
 * Build: gcc -O2 -o dp_labelled dp_labelled.c     Run: ./dp_labelled 8
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

int main(int argc, char **argv) {
    int n = argc > 1 ? atoi(argv[1]) : 8;
    if (n < 2 || n > 8) { fprintf(stderr, "n must be 2..8\n"); return 1; }
    int N = n * (n - 1) / 2;
    int eu[28], ev[28], eid[8][8], m = 0;
    for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) { eu[m] = i; ev[m] = j; eid[i][j] = eid[j][i] = m; m++; }
    /* cliques (>= 3 vertices) grouped by each edge they contain */
    static uint32_t cl[28][64]; int ncl[28] = {0};
    for (int S = 0; S < (1 << n); S++) {
        if (__builtin_popcount(S) < 3) continue;
        uint32_t em = 0;
        for (int i = 0; i < n; i++) if (S >> i & 1) for (int j = i + 1; j < n; j++) if (S >> j & 1) em |= 1u << eid[i][j];
        for (int e = 0; e < N; e++) if (em >> e & 1) cl[e][ncl[e]++] = em;
    }
    uint64_t total = 1ull << N;
    uint8_t *cp = malloc(total);
    if (!cp) { fprintf(stderr, "malloc\n"); return 1; }
    static uint64_t hist[29][29];
    cp[0] = 0; hist[0][0] = 1;
    for (uint64_t g = 1; g < total; g++) {
        uint32_t G = (uint32_t)g;
        int a = __builtin_ctz(G);
        int best = 1 + cp[G ^ (1u << a)];
        for (int t = 0; t < ncl[a]; t++) {
            uint32_t q = cl[a][t];
            if ((G & q) == q) { int c = 1 + cp[G ^ q]; if (c < best) best = c; }
        }
        cp[g] = (uint8_t)best;
        hist[__builtin_popcount(G)][best]++;
    }
    printf("n=%d labelled graphs=%llu\n", n, (unsigned long long)total);
    for (int e = 0; e <= N; e++) {
        int mx = 0; uint64_t s = 0;
        for (int c = 0; c <= N; c++) if (hist[e][c]) { mx = c; s += hist[e][c]; }
        printf("e=%d F=%d total=%llu hist:", e, mx, (unsigned long long)s);
        for (int c = 0; c <= N; c++) if (hist[e][c]) printf(" %d:%llu", c, (unsigned long long)hist[e][c]);
        printf("\n");
    }
    return 0;
}
