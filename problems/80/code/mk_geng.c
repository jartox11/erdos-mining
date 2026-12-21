/* Erdos #80 -- M_k(n) from a graph6 stream (nauty geng), n <= 12.
 *   M_k(n) = max e(G) over n-vertex graphs G in which every edge lies in at least one triangle
 *            and in at most k triangles (booksize b(G) <= k).
 * For every graph: codegree |N(u) cap N(v)| of every edge by bitmasks; the graph is admissible iff
 * all codegrees are >= 1; b(G) = max codegree.  Records, for every exact booksize b:
 *   the number of admissible classes, max edges, number of classes attaining it, one witness,
 *   and (unless "noaut") the number of admissible LABELLED graphs (sum of n!/|Aut|).
 * M_k(n) = max over b <= k of the max edges (b = 0 is the empty graph).
 * Build: gcc -O2 -o mk_geng mk_geng.c      Run: geng -q 9 | ./mk_geng [noaut]
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#define MAXN 12
static int n; static uint16_t adj[MAXN];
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
    char line[64]; unsigned long long graphs = 0, fact = 1; int init = 0;
    unsigned long long cls[MAXN], ext[MAXN], lab[MAXN]; int best[MAXN]; char wit[MAXN][32];
    for (int b = 0; b < MAXN; b++) { cls[b] = ext[b] = lab[b] = 0; best[b] = -1; wit[b][0] = 0; }
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == '>') continue;
        int nn = line[0] - 63;
        if (!init) { n = nn; if (n < 2 || n > MAXN) { fprintf(stderr, "bad n\n"); return 1; } for (int i = 2; i <= n; i++) fact *= i; init = 1; }
        if (nn != n) { fprintf(stderr, "mixed orders\n"); return 1; }
        memset(adj, 0, sizeof adj);
        int bit = 0, e = 0;
        for (int j = 1; j < n; j++) for (int i = 0; i < j; i++, bit++) {
            int ch = line[1 + bit / 6] - 63;
            if (ch < 0 || ch > 63) { fprintf(stderr, "bad graph6\n"); return 1; }
            if (ch >> (5 - bit % 6) & 1) { adj[i] |= 1 << j; adj[j] |= 1 << i; e++; }
        }
        graphs++;
        int b = 0, ok = 1;
        for (int u = 0; u < n && ok; u++) { unsigned nb = adj[u] >> (u + 1) << (u + 1);
            while (nb) { int v = __builtin_ctz(nb); nb &= nb - 1; int c = __builtin_popcount(adj[u] & adj[v]); if (!c) { ok = 0; break; } if (c > b) b = c; } }
        if (!ok) continue;
        cls[b]++;
        if (doaut) { usedm = 0; unsigned long long a = autc(0); if (fact % a) { fprintf(stderr, "aut\n"); return 1; } lab[b] += fact / a; }
        if (e > best[b]) { best[b] = e; ext[b] = 0; int L = 0; char *p = line; while (*p && *p != '\n' && *p != '\r') wit[b][L++] = *p++; wit[b][L] = 0; }
        if (e == best[b]) ext[b]++;
    }
    printf("n=%d graphs=%llu aut=%d\n", n, graphs, doaut);
    for (int b = 0; b <= n - 2; b++)
        printf("b=%d admissible_classes=%llu labelled=%llu maxedges=%d classes=%llu witness=%s\n", b, cls[b], lab[b], best[b], ext[b], wit[b]);
    return 0;
}
