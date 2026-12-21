/* Erdos #917 -- checker B (independent of critA.c).
 * chi(G) <= k  iff  the vertex set can be partitioned into at most k independent sets.
 * Decided by a different recursion: take the lowest uncovered vertex v and try every
 * independent set of uncovered vertices that contains v (enumerated by include/exclude over
 * bitmasks); recurse with k-1.  No vertex ordering by degree, no colour arrays.
 * Same output format as critA.c.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#define MAXN 16
static int n; static uint32_t adj[MAXN];

static int cover(uint32_t U, int k);
/* extend independent set S (contains v) with vertices of C (candidates, all > last tried) */
static int ext(uint32_t U, uint32_t S, uint32_t C, int k) {
    if (!C) return cover(U & ~S, k - 1);
    int w = __builtin_ctz(C); C &= C - 1;
    if (ext(U, S | 1u << w, C & ~adj[w], k)) return 1;      /* include w */
    return ext(U, S, C, k);                                   /* exclude w */
}
static int cover(uint32_t U, int k) {
    if (!U) return 1;
    if (k == 0) return 0;
    int v = __builtin_ctz(U);
    return ext(U, 1u << v, U & ~(1u << v) & ~adj[v], k);
}
int main(int argc, char **argv) {
    int K = argc > 1 ? atoi(argv[1]) : 6;
    char line[128]; unsigned long long total = 0, notcol = 0, crit = 0, hist[128] = {0}; int n0 = 0;
    while (fgets(line, sizeof line, stdin)) {
        if (line[0] == '>') continue;
        n = line[0] - 63; n0 = n; memset(adj, 0, sizeof adj);
        int bit = 0, m = 0;
        for (int j = 1; j < n; j++) for (int i = 0; i < j; i++, bit++)
            if ((line[1 + bit / 6] - 63) >> (5 - bit % 6) & 1) { adj[i] |= 1u << j; adj[j] |= 1u << i; m++; }
        uint32_t ALL = (1u << n) - 1;
        total++;
        if (cover(ALL, K - 1)) continue;
        notcol++;
        int ok = 1;
        for (int i = 0; i < n && ok; i++) for (int j = i + 1; j < n && ok; j++) if (adj[i] >> j & 1) {
            adj[i] ^= 1u << j; adj[j] ^= 1u << i;
            if (!cover(ALL, K - 1)) ok = 0;
            adj[i] ^= 1u << j; adj[j] ^= 1u << i;
        }
        if (ok) { crit++; hist[m]++; fputs(line, stdout); }
    }
    fprintf(stderr, "%d %llu %llu %llu\n", n0, total, notcol, crit);
    for (int m = 0; m < 128; m++) if (hist[m]) fprintf(stderr, "edges %d: %llu\n", m, hist[m]);
    return 0;
}
