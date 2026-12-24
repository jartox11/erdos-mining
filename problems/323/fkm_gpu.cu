/* fkm_gpu.cu -- GPU version of fkm2.c: exact count of the integers in [1, X] that are a
 *               sum of m k-th powers of non-negative (mode 0) or positive (mode 1) integers.
 *
 * Same counting scheme as fkm2.c, organised differently.  All prefixes
 *     a_1 <= ... <= a_{m-2}   with   a_1^k + ... + a_{m-2}^k + 2 a_{m-2}^k <= X
 * are generated once on the host and sorted by that key.  The range is cut into windows of
 * W integers (jW, (j+1)W]; for a window with upper end hi the prefixes with key <= hi are
 * exactly those that can be completed, and one GPU thread per prefix runs over the last two
 * variables b <= c and sets the bit of every sum that falls in the window (atomic OR).
 * The k-th roots are exact: binary search and stepping in the table of k-th powers.
 * A second kernel counts the set bits in chunks of 10^5 integers; f(x) is printed at every
 * multiple of SUB.
 *
 * Build:  nvcc -O3 -o fkm_gpu fkm_gpu.cu
 * Run:    ./fkm_gpu k m X W SUB mode > counts.txt      (m >= 2; W multiple of SUB, SUB multiple of 100000)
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

__global__ void fill(const u64 *pw, u32 NB, const u64 *part, const u32 *amin, u64 n, u64 lo, u64 hi,
                     u32 *bm, unsigned long long *tuples) {
    u64 i = (u64)blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    u64 p = part[i];
    u64 clo = 0; bool have = false; unsigned long long cnt = 0;
    for (u64 b = amin[i]; b <= NB; b++) {
        u64 pb = pw[b];
        if (p + 2 * pb > hi) break;
        u64 p2 = p + pb;
        u64 need = (p2 >= lo) ? 0 : lo - p2;             /* c^k >= need */
        if (!have) {
            u64 L = 0, R = (u64)NB + 1;                  /* least c with pw[c] >= need; pw[NB+1] > X >= need */
            while (L < R) { u64 mid = (L + R) >> 1; if (pw[mid] >= need) R = mid; else L = mid + 1; }
            clo = L; have = true;
        } else {
            while (clo > 0 && pw[clo - 1] >= need) clo--;
        }
        u64 c = clo < b ? b : clo;
        u64 room = hi - p2, base = lo - p2;              /* index = pw[c] - base (mod 2^64) */
        for (; pw[c] <= room; c++) {
            u64 idx = pw[c] - base;
            atomicOr(&bm[idx >> 5], 1u << (idx & 31));
            cnt++;
        }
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
struct pref_t { u64 key, part; u32 amin; };
static std::vector<pref_t> prefs;

static void gen(int d, u64 amin, u64 part) {            /* d variables chosen so far (d <= M-2) */
    if (d == M - 2) { pref_t q; q.part = part; q.amin = (u32)amin; q.key = part + 2 * pw[amin]; prefs.push_back(q); return; }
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
    if (M == 2) { pref_t q; q.part = 0; q.amin = (u32)MODE; q.key = 2 * pw[MODE]; prefs.push_back(q); }
    else {
        /* the key of a prefix is part + 2 a_{M-2}^k; gen() needs part + rem*a^k <= X with rem counting the remaining variables */
        gen(0, (u64)MODE, 0);
    }
    std::sort(prefs.begin(), prefs.end(), [](const pref_t &a, const pref_t &b) { return a.key < b.key; });
    u64 NP = prefs.size();
    std::vector<u64> hkey(NP), hpart(NP); std::vector<u32> hamin(NP);
    for (u64 i = 0; i < NP; i++) { hkey[i] = prefs[i].key; hpart[i] = prefs[i].part; hamin[i] = prefs[i].amin; }
    prefs.clear(); prefs.shrink_to_fit();
    fprintf(stderr, "k=%d m=%d X=%llu W=%llu SUB=%llu mode=%d max base=%llu prefixes=%llu (%.0f s)\n", K, M,
            (unsigned long long)X, (unsigned long long)W, (unsigned long long)SUB, MODE, (unsigned long long)NB, (unsigned long long)NP, now() - t0);

    u64 nwords = W / 32, nchunks = W / CHBITS, cps = SUB / CHBITS;     /* chunks per SUB block */
    u64 *d_pw, *d_part; u32 *d_amin, *d_bm, *d_out; unsigned long long *d_tup;
    CK(cudaMalloc(&d_pw, pw.size() * 8)); CK(cudaMemcpy(d_pw, pw.data(), pw.size() * 8, cudaMemcpyHostToDevice));
    CK(cudaMalloc(&d_part, (NP + 1) * 8)); CK(cudaMemcpy(d_part, hpart.data(), NP * 8, cudaMemcpyHostToDevice));
    CK(cudaMalloc(&d_amin, (NP + 1) * 4)); CK(cudaMemcpy(d_amin, hamin.data(), NP * 4, cudaMemcpyHostToDevice));
    CK(cudaMalloc(&d_bm, nwords * 4)); CK(cudaMalloc(&d_out, nchunks * 4)); CK(cudaMalloc(&d_tup, 8));
    CK(cudaMemset(d_tup, 0, 8));
    std::vector<u32> out(nchunks);

    u64 nwin = (X + W - 1) / W, f = 0;
    printf("# k=%d m=%d mode=%d X=%llu : x  f(x)  (f = number of n in [1,x] that are sums of %d %s %d-th powers)\n", K, M, MODE,
           (unsigned long long)X, M, MODE ? "positive" : "non-negative", K);
    double tl = now();
    for (u64 j = 0; j < nwin; j++) {
        u64 lo = j * W + 1, hi = (j + 1) * W; if (hi > X) hi = X;
        u64 n = std::upper_bound(hkey.begin(), hkey.end(), hi) - hkey.begin();
        CK(cudaMemset(d_bm, 0, nwords * 4));
        if (n) {
            u32 bs = 256; u64 nblk = (n + bs - 1) / bs;
            fill<<<(u32)nblk, bs>>>(d_pw, (u32)NB, d_part, d_amin, n, lo, hi, d_bm, d_tup);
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
