/* Erdos #917 -- checker A: keep the edge-K-critical graphs of a graph6 stream (K = 6 by default).
 * G is kept iff G is not (K-1)-colourable and G - e is (K-1)-colourable for every edge e
 * (then chi(G) = K and, G being connected, deleting a vertex also lowers chi).
 * Colourability: exact backtracking, vertices in order of decreasing degree, colour symmetry
 * broken by allowing at most one new colour per step.
 * stdout: critical graphs (graph6).  stderr: "n total not_colourable critical" and a histogram
 * of critical graphs by number of edges.
 * Build: gcc -O2 -o critA critA.c     Run: geng -q -c -d5 12 47:66 | ./critA 6
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#define MAXN 16
static int n, K1; static uint32_t adj[MAXN]; static int ord[MAXN], col[MAXN];

static int rec(int i, int used) {
    if (i == n) return 1;
    int v = ord[i], forb = 0;
    for (int j = 0; j < i; j++) if (adj[v] >> ord[j] & 1) forb |= 1 << col[ord[j]];
    int lim = used < K1 ? used + 1 : K1;
    for (int c = 0; c < lim; c++) if (!(forb >> c & 1)) { col[v] = c; if (rec(i + 1, c == used ? used + 1 : used)) return 1; }
    return 0;
}
static int colourable(void) { return rec(0, 0); }

int main(int argc, char **argv) {
    int K = argc > 1 ? atoi(argv[1]) : 6; K1 = K - 1;
    char line[128]; unsigned long long total = 0, notcol = 0, crit = 0, hist[128] = {0}; int n0 = 0;
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == '>') continue;
        n = line[0] - 63; n0 = n; memset(adj, 0, sizeof adj);
        int bit = 0, m = 0;
        for (int j = 1; j < n; j++) for (int i = 0; i < j; i++, bit++)
            if ((line[1 + bit / 6] - 63) >> (5 - bit % 6) & 1) { adj[i] |= 1u << j; adj[j] |= 1u << i; m++; }
        for (int i = 0; i < n; i++) ord[i] = i;
        for (int i = 1; i < n; i++) for (int j = i; j > 0 && __builtin_popcount(adj[ord[j]]) > __builtin_popcount(adj[ord[j - 1]]); j--) { int t = ord[j]; ord[j] = ord[j - 1]; ord[j - 1] = t; }
        total++;
        if (colourable()) continue;
        notcol++;
        int ok = 1;
        for (int i = 0; i < n && ok; i++) for (int j = i + 1; j < n && ok; j++) if (adj[i] >> j & 1) {
            adj[i] ^= 1u << j; adj[j] ^= 1u << i;
            if (!colourable()) ok = 0;
            adj[i] ^= 1u << j; adj[j] ^= 1u << i;
        }
        if (ok) { crit++; hist[m]++; fputs(line, stdout); }
    }
    fprintf(stderr, "%d %llu %llu %llu\n", n0, total, notcol, crit);
    for (int m = 0; m < 128; m++) if (hist[m]) fprintf(stderr, "edges %d: %llu\n", m, hist[m]);
    return 0;
}
