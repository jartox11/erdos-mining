/* Erdos #563 -- q(n,m) by brute force over ALL labelled graphs on n <= 8 vertices.
 * Independent of qtab_geng.c: no generator, no isomorphism, and a different way of counting:
 * for every m and every m-subset X (precomputed as an edge mask), e_G(X) = popcount(G & mask(X)).
 * For every m it keeps the best value found so far; a graph is scanned for a given m until its
 * running minimum drops strictly below that best value (it can then neither improve nor tie it);
 * ties are counted.
 * Output: q(n,m) and the number of LABELLED graphs attaining it, for every m.
 * Build: gcc -O2 -o qtab_labelled qtab_labelled.c    Run: ./qtab_labelled 8
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
int main(int argc, char **argv) {
    int n = argc > 1 ? atoi(argv[1]) : 7;
    if (n < 3 || n > 8) { fprintf(stderr, "n must be 3..8\n"); return 1; }
    int N = n * (n - 1) / 2, eid[8][8], k = 0;
    for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) eid[i][j] = eid[j][i] = k++;
    static uint32_t mask[9][70]; int nm[9] = {0};
    for (int S = 0; S < (1 << n); S++) {
        int m = __builtin_popcount(S); if (m < 2) continue;
        uint32_t em = 0;
        for (int i = 0; i < n; i++) if (S >> i & 1) for (int j = i + 1; j < n; j++) if (S >> j & 1) em |= 1u << eid[i][j];
        mask[m][nm[m]++] = em;
    }
    int q[9]; unsigned long long cnt[9];
    for (int m = 0; m <= 8; m++) { q[m] = -1; cnt[m] = 0; }
    for (uint64_t g = 0; g < (1ull << N); g++) {
        uint32_t G = (uint32_t)g;
        for (int m = 2; m <= n; m++) {
            int full = m * (m - 1) / 2, mn = 1000;
            for (int t = 0; t < nm[m]; t++) {
                int e = __builtin_popcount(G & mask[m][t]); int b = full - e; if (e < b) b = e;
                if (b < mn) { mn = b; if (mn < q[m]) break; }
            }
            if (mn > q[m]) { q[m] = mn; cnt[m] = 1; } else if (mn == q[m]) cnt[m]++;
        }
    }
    printf("n=%d labelled graphs=%llu\n", n, 1ull << N);
    for (int m = 2; m <= n; m++) printf("m=%d q=%d labelled_extremal=%llu\n", m, q[m], cnt[m]);
    return 0;
}
