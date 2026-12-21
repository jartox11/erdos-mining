/* Erdos #80 -- M_k(n) by brute force over ALL labelled graphs on n <= 8 vertices.
 * Independent of mk_geng.c: no generator, no isomorphism; edges are bits of a mask, the triangles
 * through an edge are precomputed as pairs of other edge bits, and the codegree of an edge is the
 * number of third vertices whose two connecting edges are both present.
 * Output per exact booksize b: number of admissible labelled graphs, max edges, number of labelled
 * graphs attaining it.
 * Build: gcc -O2 -o mk_labelled mk_labelled.c     Run: ./mk_labelled 8
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
int main(int argc, char **argv) {
    int n = argc > 1 ? atoi(argv[1]) : 7;
    if (n < 3 || n > 8) { fprintf(stderr, "n must be 3..8\n"); return 1; }
    int N = n * (n - 1) / 2, eid[8][8], eu[28], ev[28], k = 0;
    for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) { eu[k] = i; ev[k] = j; eid[i][j] = eid[j][i] = k++; }
    uint32_t tri[28][6]; 
    for (int e = 0; e < N; e++) { int t = 0; for (int w = 0; w < n; w++) if (w != eu[e] && w != ev[e]) tri[e][t++] = (1u << eid[eu[e]][w]) | (1u << eid[ev[e]][w]); }
    unsigned long long cnt[8] = {0}, ext[8] = {0}; int best[8];
    for (int b = 0; b < 8; b++) best[b] = -1;
    for (uint64_t g = 0; g < (1ull << N); g++) {
        uint32_t G = (uint32_t)g, r = G; int b = 0, ok = 1;
        while (r) { int e = __builtin_ctz(r); r &= r - 1; int c = 0;
            for (int t = 0; t < n - 2; t++) if ((G & tri[e][t]) == tri[e][t]) c++;
            if (!c) { ok = 0; break; } if (c > b) b = c; }
        if (!ok) continue;
        cnt[b]++; int e = __builtin_popcount(G);
        if (e > best[b]) { best[b] = e; ext[b] = 0; }
        if (e == best[b]) ext[b]++;
    }
    printf("n=%d labelled graphs=%llu\n", n, 1ull << N);
    for (int b = 0; b <= n - 2; b++) printf("b=%d labelled=%llu maxedges=%d labelled_extremal=%llu\n", b, cnt[b], best[b], ext[b]);
    return 0;
}
