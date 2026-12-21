/* Erdos #563 -- q(n,m) from a graph6 stream, pruned version for n = 10, 11 (n <= 12).
 * Independent of qtab_geng.c in how subsets are handled: for every m the m-subsets are listed
 * explicitly (as vertex masks, in increasing numeric order) and
 *     e_G(X) = (1/2) * sum_{v in X} |N(v) cap X|.
 * For a fixed m a graph is abandoned as soon as some m-subset has b_G(X) strictly below the best
 * value best[m] found so far in this stream (it can then neither improve nor tie it).
 * Without seeds this prunes poorly (a graph is only abandoned once a better one has been seen); with
 * seeds equal to known lower bounds it is fast.
 * Output: number of graphs read, and for every m: best[m], number of graphs in this stream
 * attaining it, one witness.  Streams (geng res/mod parts) are merged by taking the maximum.
 * Build: gcc -O2 -o qfast qfast.c      Run: geng -q 10 3/60 | ./qfast [m:seed ...]
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#define MAXN 12
static uint16_t *subs[MAXN + 1]; static int nsub[MAXN + 1];
int main(int argc, char **argv) {
    char line[64]; int n = 0; unsigned long long graphs = 0; uint16_t adj[MAXN];
    int best[MAXN + 1]; unsigned long long cnt[MAXN + 1]; char wit[MAXN + 1][32];
    for (int m = 0; m <= MAXN; m++) { best[m] = -1; cnt[m] = 0; wit[m][0] = 0; }
    /* optional seeds "m:value": start from best[m] = value.  Sound whenever some graph of this order
       (not necessarily in this stream) attains the value, i.e. value <= q(n,m); if no graph of the
       stream reaches a seed, the output shows it with classes=0 and an empty witness. */
    for (int a = 1; a < argc; a++) { int m, v; if (sscanf(argv[a], "%d:%d", &m, &v) == 2 && m >= 3 && m <= MAXN) best[m] = v; }
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == '>') continue;
        int nn = line[0] - 63;
        if (!n) {
            n = nn; if (n < 3 || n > MAXN) { fprintf(stderr, "bad n\n"); return 1; }
            for (int m = 3; m <= n; m++) { subs[m] = malloc(sizeof(uint16_t) << n); nsub[m] = 0; }
            for (int X = 0; X < (1 << n); X++) { int m = __builtin_popcount(X); if (m >= 3) subs[m][nsub[m]++] = (uint16_t)X; }
        }
        if (nn != n) { fprintf(stderr, "mixed orders\n"); return 1; }
        memset(adj, 0, sizeof adj);
        int bit = 0;
        for (int j = 1; j < n; j++) for (int i = 0; i < j; i++, bit++)
            if ((line[1 + bit / 6] - 63) >> (5 - bit % 6) & 1) { adj[i] |= 1 << j; adj[j] |= 1 << i; }
        graphs++;
        for (int m = 3; m <= n; m++) {
            int full = m * (m - 1) / 2, mn = 1000, dead = 0;
            for (int t = 0; t < nsub[m]; t++) {
                unsigned X = subs[m][t], Y = X; int e2 = 0;
                while (Y) { int v = __builtin_ctz(Y); Y &= Y - 1; e2 += __builtin_popcount(adj[v] & X); }
                int e = e2 >> 1, b = full - e; if (e < b) b = e;
                if (b < mn) { mn = b; if (mn < best[m]) { dead = 1; break; } }
            }
            if (dead) continue;
            if (mn > best[m]) { best[m] = mn; cnt[m] = 0; }
            if (cnt[m] == 0) { int L = 0; char *p = line; while (*p && *p != '\n' && *p != '\r') wit[m][L++] = *p++; wit[m][L] = 0; }
            cnt[m]++;
        }
    }
    printf("n=%d graphs=%llu\n", n, graphs);
    for (int m = 3; m <= n; m++) printf("m=%d q=%d classes=%llu witness=%s\n", m, best[m], cnt[m], wit[m]);
    return 0;
}
