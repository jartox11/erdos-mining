/* fkm_gpu2.cu -- GPU counter, pair-list variant: exact count of the integers in [1, X] that are a
 *               sum of m k-th powers of non-negative (mode 0) or positive (mode 1) integers.
 *
 * Same counting scheme as fkm2.c, organised differently.  All prefixes
 *     a_1 <= ... <= a_{m-2}   with   a_1^k + ... + a_{m-2}^k + 2 a_{m-2}^k <= X
 * are generated once on the host and sorted by that key.  The range is cut into windows of
 * W integers (jW, (j+1)W]; for a window with upper end hi the prefixes with key <= hi are
 * exactly those that can be completed.  The sums b^k + c^k (b <= c) of the last two variables
 * are also generated once and sorted; one GPU thread per prefix finds by binary search the
 * pair sums that land in the window, keeps those with b >= a_{m-2}, and sets the bit of each
 * resulting sum (atomic OR).  No roots are taken anywhere: only integer additions,
 * comparisons and the exact table of k-th powers.
 * A second kernel counts the set bits in chunks of 10^5 integers; f(x) is printed at every
 * multiple of SUB.
 *
 * Build:  nvcc -O3 -o fkm_gpu2 fkm_gpu2.cu
 * Run:    ./fkm_gpu2 k m X W SUB mode > counts.txt      (m >= 2; W multiple of SUB, SUB multiple of 100000)
 */
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <algorithm>
#include <ctime>
#include <cuda_runtime.h>

typedef uint64_t u64;
typedef uint32_t u32;
typedef unsigned __int128 u128;

#define CHBITS 100000ULL
#define CHWORDS 3125U

#define CK(x) do { cudaError_t e_ = (x); if (e_ != cudaSuccess) { fprintf(stderr, "CUDA error %s at line %d\n", cudaGetErrorString(e_), __LINE__); exit(1); } } while (0)

struct pref_t { u64 part; u64 amin; };                  /* a_1^k + ... + a_{m-2}^k and a_{m-2} */

__global__ void fill(const u64 *ps, const u32 *pb, u64 npair, const pref_t *pf, u64 n, u64 lo, u64 hi,
                     u32 *bm, unsigned long long *tuples) {
    u64 i = (u64)blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    u64 p = pf[i].part; u32 am = (u32)pf[i].amin;
    u64 smin = (p >= lo) ? 0 : lo - p, smax = hi - p;    /* pair sums wanted: smin <= s <= smax (p <= key <= hi) */
    u64 L = 0, R = npair;                                /* first pair with sum >= smin */
    while (L < R) { u64 mid = (L + R) >> 1; if (ps[mid] >= smin) R = mid; else L = mid + 1; }
    unsigned long long cnt = 0;
    for (u64 j = L; j < npair && ps[j] <= smax; j++) {
        if (pb[j] < am) continue;                        /* keep the tuple non-decreasing: a_{m-2} <= b */
        u64 idx = p + ps[j] - lo;
        atomicOr(&bm[idx >> 5], 1u << (idx & 31));
        cnt++;
    }
    if (cnt) atomicAdd(tuples, cnt);
}

__global__ void countk(const u32 *bm, u64 nchunks, u32 *out) {
    u64 i = (u64)blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= nchunks) return;
    const u32 *q = bm + i * CHWORDS; u32 s = 0;
    for (u32 w = 0; w < CHWORDS; w++) s += __popc(q[w]);
    out[i] = s;
}

static int K, M, MODE; static u64 X;
static std::vector<u64> pw; static u64 NB;
static std::vector<pref_t> prefs;
static inline u64 keyof(const pref_t &q) { return q.part + 2 * pw[q.amin]; }   /* least sum the prefix can be completed to */

static void gen(int d, u64 amin, u64 part) {            /* d variables chosen so far (d <= M-2) */
    if (d == M - 2) { pref_t q; q.part = part; q.amin = amin; prefs.push_back(q); return; }
    int rem = M - d;
    for (u64 a = amin; a <= NB; a++) {
        if ((u128)part + (u128)rem * pw[a] > (u128)X) break;
        gen(d + 1, a, part + pw[a]);
    }
}

static double now() { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage: %s k m X W SUB mode(0 nonneg,1 positive)\n", argv[0]); return 2; }
    K = atoi(argv[1]); M = atoi(argv[2]); X = strtoull(argv[3], 0, 10);
    u64 W = strtoull(argv[4], 0, 10), SUB = strtoull(argv[5], 0, 10); MODE = atoi(argv[6]);
    if (M < 2 || W % SUB || SUB % CHBITS) { fprintf(stderr, "need m >= 2, W multiple of SUB, SUB multiple of %llu\n", CHBITS); return 2; }
    for (u64 i = 0;; i++) {
        u128 p = 1; for (int e = 0; e < K; e++) p *= i;
        if (p > (u128)X) { pw.push_back((u64)(p > (u128)1 << 63 ? (u64)1 << 63 : (u64)p)); NB = i - 1; break; }
        pw.push_back((u64)p);
    }
    if ((u128)X * 4 > ((u128)1 << 63)) { fprintf(stderr, "X too large for 64-bit sums\n"); return 2; }
    double t0 = now();
    /* prefixes: gen(0, MODE, 0) chooses a_1..a_{M-2}; for M == 2 the empty prefix */
    if (M == 2) { pref_t q; q.part = 0; q.amin = (u64)MODE; prefs.push_back(q); }
    else {
        /* the key of a prefix is part + 2 a_{M-2}^k; gen() needs part + rem*a^k <= X with rem counting the remaining variables */
        gen(0, (u64)MODE, 0);
    }
    std::sort(prefs.begin(), prefs.end(), [](const pref_t &a, const pref_t &b) { return keyof(a) < keyof(b); });
    u64 NP = prefs.size();
    fprintf(stderr, "k=%d m=%d X=%llu W=%llu SUB=%llu mode=%d max base=%llu prefixes=%llu (%.0f s)\n", K, M,
            (unsigned long long)X, (unsigned long long)W, (unsigned long long)SUB, MODE, (unsigned long long)NB, (unsigned long long)NP, now() - t0);

    /* sorted sums of the last two variables */
    std::vector<std::pair<u64, u32> > pairs;
    for (u64 b = (u64)MODE; b <= NB; b++) for (u64 c = b; c <= NB; c++) { u64 s2 = pw[b] + pw[c]; if (s2 > X) break; pairs.push_back(std::make_pair(s2, (u32)b)); }
    std::sort(pairs.begin(), pairs.end());
    u64 NPAIR = pairs.size();
    std::vector<u64> hps(NPAIR); std::vector<u32> hpb(NPAIR);
    for (u64 i = 0; i < NPAIR; i++) { hps[i] = pairs[i].first; hpb[i] = pairs[i].second; }
    pairs.clear(); pairs.shrink_to_fit();
    fprintf(stderr, "pair sums = %llu\n", (unsigned long long)NPAIR);
    u64 *d_ps; u32 *d_pb;
    CK(cudaMalloc(&d_ps, (NPAIR + 1) * 8)); CK(cudaMemcpy(d_ps, hps.data(), NPAIR * 8, cudaMemcpyHostToDevice));
    CK(cudaMalloc(&d_pb, (NPAIR + 1) * 4)); CK(cudaMemcpy(d_pb, hpb.data(), NPAIR * 4, cudaMemcpyHostToDevice));

    u64 nwords = W / 32, nchunks = W / CHBITS, cps = SUB / CHBITS;     /* chunks per SUB block */
    pref_t *d_pf; u32 *d_bm, *d_out; unsigned long long *d_tup;
    CK(cudaMalloc(&d_pf, (NP + 1) * sizeof(pref_t))); CK(cudaMemcpy(d_pf, prefs.data(), NP * sizeof(pref_t), cudaMemcpyHostToDevice));
    CK(cudaMalloc(&d_bm, nwords * 4)); CK(cudaMalloc(&d_out, nchunks * 4)); CK(cudaMalloc(&d_tup, 8));
    CK(cudaMemset(d_tup, 0, 8));
    std::vector<u32> out(nchunks);

    u64 nwin = (X + W - 1) / W, f = 0;
    printf("# k=%d m=%d mode=%d X=%llu : x  f(x)  (f = number of n in [1,x] that are sums of %d %s %d-th powers)\n", K, M, MODE,
           (unsigned long long)X, M, MODE ? "positive" : "non-negative", K);
    double tl = now();
    for (u64 j = 0; j < nwin; j++) {
        u64 lo = j * W + 1, hi = (j + 1) * W; if (hi > X) hi = X;
        u64 n; { u64 L = 0, R = NP; while (L < R) { u64 mid = (L + R) >> 1; if (keyof(prefs[mid]) <= hi) L = mid + 1; else R = mid; } n = L; }   /* prefixes with key <= hi */
        CK(cudaMemset(d_bm, 0, nwords * 4));
        if (n) {
            u32 bs = 256; u64 nblk = (n + bs - 1) / bs;
            fill<<<(u32)nblk, bs>>>(d_ps, d_pb, NPAIR, d_pf, n, lo, hi, d_bm, d_tup);
            CK(cudaGetLastError());
        }
        { u32 bs = 256; u64 nblk = (nchunks + bs - 1) / bs; countk<<<(u32)nblk, bs>>>(d_bm, nchunks, d_out); CK(cudaGetLastError()); }
        CK(cudaMemcpy(out.data(), d_out, nchunks * 4, cudaMemcpyDeviceToHost));
        for (u64 s = 0; s * cps < nchunks; s++) {
            u64 c = 0; for (u64 i = 0; i < cps; i++) c += out[s * cps + i];
            f += c;
            u64 x = j * W + (s + 1) * SUB;
            if (x >= X) { printf("%llu %llu\n", (unsigned long long)X, (unsigned long long)f); break; }
            printf("%llu %llu\n", (unsigned long long)x, (unsigned long long)f);
        }
        if (now() - tl > 60 || j + 1 == nwin) { fprintf(stderr, "windows %llu/%llu  f=%llu  %.0f s\n", (unsigned long long)(j + 1), (unsigned long long)nwin, (unsigned long long)f, now() - t0); tl = now(); fflush(stdout); }
    }
    unsigned long long tup = 0; CK(cudaMemcpy(&tup, d_tup, 8, cudaMemcpyDeviceToHost));
    printf("# tuples visited (non-decreasing, sum in [1,X]) = %llu ; total f(X) = %llu ; %.0f s\n", tup, (unsigned long long)f, now() - t0);
    return 0;
}
