/* Erdos #563 -- q(n,m) from a graph6 stream (nauty geng), n <= 12.
 *   q(n,m) = max over graphs G on n vertices of  min over m-subsets X of
 *            b_G(X) = min{ e_G(X), C(m,2) - e_G(X) }.
 * For every graph, e_G(X) is computed for all 2^n vertex subsets by the recurrence
 *   e(X) = e(X \ {v}) + |N(v) cap (X \ {v})|,  v = lowest vertex of X,
 * and the minimum of b over the subsets of each size m is taken.
 * Also accumulates n!/|Aut(G)| (|Aut| by plain backtracking): the total must be 2^C(n,2).
 * Output: for every m, q(n,m), the number of isomorphism classes attaining it, one witness and the
 * number of labelled graphs attaining it (sum of n!/|Aut| over the extremal classes);
 * the number of graphs read and the labelled total.
 * Build: gcc -O2 -o qtab_geng qtab_geng.c     Run: geng -q 9 | ./qtab_geng [noaut]
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#define MAXN 12
static int n; static uint16_t adj[MAXN];
static uint8_t ecount[1 << MAXN], psize[1 << MAXN];
static int img[MAXN]; static uint16_t usedm;
static unsigned long long autc(int i) {
    if (i == n) return 1;
    unsigned long long c = 0;
    for (int x = 0; x < n; x++) {
        if (usedm >> x & 1) continue;
        int ok = 1;
        for (int j = 0; j < i && ok; j++) if (((adj[i] >> j) & 1) != ((adj[x] >> img[j]) & 1)) ok = 0;
        if (!ok) continue;
        img[i] = x; usedm |= 1 << x; c += autc(i + 1); usedm &= ~(1 << x);
    }
    return c;
}
int main(int argc, char **argv) {
    int doaut = !(argc > 1 && !strcmp(argv[1], "noaut"));
    char line[64]; unsigned long long graphs = 0; unsigned __int128 lab = 0;
    int q[MAXN + 1]; unsigned long long cnt[MAXN + 1], labx[MAXN + 1]; char wit[MAXN + 1][32]; unsigned long long fact = 1; int init = 0;
    for (int m = 0; m <= MAXN; m++) { q[m] = -1; cnt[m] = 0; labx[m] = 0; wit[m][0] = 0; }
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == '>') continue;
        int nn = line[0] - 63;
        if (!init) { n = nn; if (n < 2 || n > MAXN) { fprintf(stderr, "bad n\n"); return 1; }
            for (int i = 2; i <= n; i++) fact *= i;
            for (int X = 0; X < (1 << n); X++) psize[X] = (uint8_t)__builtin_popcount(X);
            init = 1; }
        if (nn != n) { fprintf(stderr, "mixed orders\n"); return 1; }
        memset(adj, 0, sizeof adj);
        int bit = 0;
        for (int j = 1; j < n; j++) for (int i = 0; i < j; i++, bit++) {
            int ch = line[1 + bit / 6] - 63;
            if (ch < 0 || ch > 63) { fprintf(stderr, "bad graph6\n"); return 1; }
            if (ch >> (5 - bit % 6) & 1) { adj[i] |= 1 << j; adj[j] |= 1 << i; }
        }
        graphs++;
        unsigned long long orbit = 0;
        if (doaut) { usedm = 0; unsigned long long a = autc(0); if (fact % a) { fprintf(stderr, "aut\n"); return 1; } orbit = fact / a; lab += orbit; }
        int mn[MAXN + 1]; for (int m = 0; m <= n; m++) mn[m] = 1000;
        ecount[0] = 0;
        for (int X = 1; X < (1 << n); X++) {
            int v = __builtin_ctz(X); int Y = X & (X - 1);
            int e = ecount[Y] + __builtin_popcount(adj[v] & Y);
            ecount[X] = (uint8_t)e;
            int m = psize[X]; int b = m * (m - 1) / 2 - e; if (e < b) b = e;
            if (b < mn[m]) mn[m] = b;
        }
        for (int m = 2; m <= n; m++) {
            if (mn[m] > q[m]) { q[m] = mn[m]; cnt[m] = 0; labx[m] = 0; int L = 0; char *p = line; while (*p && *p != '\n' && *p != '\r') wit[m][L++] = *p++; wit[m][L] = 0; }
            if (mn[m] == q[m]) { cnt[m]++; labx[m] += orbit; }
        }
    }
    printf("n=%d graphs=%llu labelled_total_hi=%llu labelled_total_lo=%llu aut=%d\n", n, graphs,
           (unsigned long long)(lab >> 64), (unsigned long long)lab, doaut);
    for (int m = 2; m <= n; m++) printf("m=%d q=%d classes=%llu witness=%s labelled_extremal=%llu\n", m, q[m], cnt[m], wit[m], labx[m]);
    return 0;
}
