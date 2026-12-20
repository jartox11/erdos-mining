// Erdős #475 — exhaustive check for one prime p on an NVIDIA GPU (CUDA), p ≤ 61.
//
// Same claim and same reductions as ../search.mjs:
//   * scaling: only sets A with 1 ∈ A (2^(p-2) of them);
//   * --sym (always on here): one representative per multiplicative orbit, namely the
//     smallest bitmask among {a⁻¹A : a ∈ A}; a representative accounts for |A|/|Stab(A)|
//     sets containing 1, and the run checks that these weights add up to exactly 2^(p-2).
//
// GPU: one thread per candidate set.  It runs the canonical test, then short randomized
// DFS attempts.  Every ordering it finds is re-checked on the GPU by an independent routine
// (verify_order).  Sets it cannot finish quickly are written to a "hard" buffer.
// CPU: decides every hard set with a COMPLETE DFS, re-verifies the ordering, and reports
// any set with no valid ordering as a counterexample.
//
// Bit convention: bit (e-1) of a 64-bit mask ⇔ element e ∈ {1..p-1}.
//
// Build:  nvcc -O3 -arch=native -o search475 search475.cu
// Run:    ./search475 <p> [--forbid-zero] [--cpu] [--batchbits B] [--out file.json]
//   --cpu          run everything on the CPU (reference path, for cross-checking small p)
//   --forbid-zero  control mode: partial sum 0 also forbidden (zero-sum sets must fail)

#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <string>
#include <chrono>
#include <ctime>

#ifdef __CUDACC__
#define HD __host__ __device__
#else
#define HD
#endif

typedef unsigned long long u64;

#define MAXP 64
#define GPU_RESTARTS 24
#define GPU_BUDGET_CAP 4096

struct Params {
  int p;
  int forbidZero;
  unsigned char mul[MAXP * MAXP];  // mul[a*MAXP+b] = a*b mod p
  unsigned char inv[MAXP];
};

#ifdef __CUDACC__
__constant__ Params dP;
#endif

// ---------------------------------------------------------------- shared logic

HD static inline int popc64(u64 x) {
#ifdef __CUDA_ARCH__
  return __popcll(x);
#else
  int c = 0; while (x) { x &= x - 1; c++; } return c;
#endif
}

HD static inline int ctz64(u64 x) {
#ifdef __CUDA_ARCH__
  return __ffsll((long long)x) - 1;
#else
  int i = 0; while (!(x & 1)) { x >>= 1; i++; } return i;
#endif
}

// Returns weight |A|/|Stab| if A (mask M, elements el[0..t-1]) is canonical, else 0.
HD static inline int canonical_weight(const Params& P, u64 M, const unsigned char* el, int t) {
  int stab = 1;
  for (int i = 0; i < t; i++) {
    int a = el[i];
    if (a == 1) continue;
    int c = P.inv[a];
    u64 S = 0;
    for (int j = 0; j < t; j++) S |= 1ull << (P.mul[c * MAXP + el[j]] - 1);
    if (S < M) return 0;
    if (S == M) stab++;
  }
  if (t % stab) return -1;           // impossible by group theory; flagged as an error
  return t / stab;
}

// Independent check: ord is a permutation of A (mask M) and its partial sums are distinct.
HD static inline bool verify_order(const Params& P, u64 M, const unsigned char* ord, int t) {
  u64 seenEl = 0, seenSum = 0;
  int s = 0;
  for (int i = 0; i < t; i++) {
    int a = ord[i];
    if (a < 1 || a >= P.p) return false;
    u64 b = 1ull << (a - 1);
    if (!(M & b) || (seenEl & b)) return false;
    seenEl |= b;
    s += a; if (s >= P.p) s -= P.p;
    if (P.forbidZero && s == 0) return false;
    if (seenSum & (1ull << s)) return false;
    seenSum |= 1ull << s;
  }
  return seenEl == M;
}

HD static inline unsigned xs32(unsigned& r) { r ^= r << 13; r ^= r >> 17; r ^= r << 5; return r; }

// Randomized DFS with node budget; iterative.  Returns true and fills ord on success.
HD static bool dfs_budget(const Params& P, const unsigned char* el, int t, int budget,
                          unsigned& rng, unsigned char* ord) {
  unsigned char choice[MAXP], kk[MAXP], off[MAXP], sumAt[MAXP + 1];
  u64 used = 0, seen = P.forbidZero ? 1ull : 0ull;
  int depth = 0, nodes = 0;
  sumAt[0] = 0; kk[0] = 0; off[0] = (unsigned char)(xs32(rng) % t);
  while (true) {
    if (depth == t) {
      for (int d = 0; d < t; d++) ord[d] = el[choice[d]];
      return true;
    }
    if (kk[depth] == t) {                       // exhausted this level: backtrack
      if (depth == 0) return false;
      depth--;
      int i = choice[depth];
      used &= ~(1ull << i);
      seen &= ~(1ull << sumAt[depth + 1]);
      kk[depth]++;
      continue;
    }
    int i = kk[depth] + off[depth]; if (i >= t) i -= t;
    if (used & (1ull << i)) { kk[depth]++; continue; }
    int s = sumAt[depth] + el[i]; if (s >= P.p) s -= P.p;
    if (seen & (1ull << s)) { kk[depth]++; continue; }
    choice[depth] = (unsigned char)i;
    used |= 1ull << i; seen |= 1ull << s;
    depth++;
    sumAt[depth] = (unsigned char)s;
    if (++nodes > budget) return false;
    if (depth < t) { kk[depth] = 0; off[depth] = (unsigned char)(xs32(rng) % t); }
  }
}

HD static inline int expand(u64 M, unsigned char* el) {
  int t = 0;
  while (M) { int b = ctz64(M); el[t++] = (unsigned char)(b + 1); M &= M - 1; }
  return t;
}

// ---------------------------------------------------------------- GPU kernel

#ifdef __CUDACC__
struct DevOut {
  u64 weight[MAXP];     // sets containing 1 accounted for, by size (GPU-solved only)
  u64 searched[MAXP];   // canonical sets solved on the GPU, by size
  u64 nHard;            // number of hard masks written
  u64 nBad;             // verifier rejections or stabiliser errors (must stay 0)
};

__global__ void kernel(u64 base, u64 count, DevOut* out, u64* hard, u64 hardCap) {
  __shared__ unsigned long long sW[MAXP], sS[MAXP];
  for (int i = threadIdx.x; i < MAXP; i += blockDim.x) { sW[i] = 0; sS[i] = 0; }
  __syncthreads();
  u64 idx = (u64)blockIdx.x * blockDim.x + threadIdx.x;
  if (idx < count) {
    const Params& P = dP;
    u64 M = 1ull | ((base + idx) << 1);            // element 1 always present
    unsigned char el[MAXP], ord[MAXP];
    int t = expand(M, el);
    int w = canonical_weight(P, M, el, t);
    if (w < 0) atomicAdd(&out->nBad, 1ull);
    else if (w > 0) {
      unsigned rng = (unsigned)(M * 0x9E3779B97F4A7C15ull >> 32) | 1u;
      bool ok = false;
      for (int r = 0; r < GPU_RESTARTS && !ok; r++) {
        int budget = (2 * t + 8) << (r >> 2);
        if (budget > GPU_BUDGET_CAP) budget = GPU_BUDGET_CAP;
        ok = dfs_budget(P, el, t, budget, rng, ord);
      }
      if (ok) {
        if (!verify_order(P, M, ord, t)) atomicAdd(&out->nBad, 1ull);
        else { atomicAdd(&sW[t], (unsigned long long)w); atomicAdd(&sS[t], 1ull); }
      } else {
        u64 slot = atomicAdd(&out->nHard, 1ull);
        if (slot < hardCap) hard[slot] = M;
      }
    }
  }
  __syncthreads();
  for (int i = threadIdx.x; i < MAXP; i += blockDim.x) {
    if (sW[i]) atomicAdd(&out->weight[i], sW[i]);
    if (sS[i]) atomicAdd(&out->searched[i], sS[i]);
  }
}

#define CK(x) do { cudaError_t e = (x); if (e != cudaSuccess) { \
  fprintf(stderr, "CUDA error %s at %s:%d\n", cudaGetErrorString(e), __FILE__, __LINE__); exit(1); } } while (0)
#endif

// ---------------------------------------------------------------- CPU complete search

static bool dfs_full(const Params& P, const unsigned char* el, int t, int depth, int sum,
                     u64 used, u64 seen, unsigned char* ord) {
  if (depth == t) return true;
  for (int i = 0; i < t; i++) {
    if (used & (1ull << i)) continue;
    int s = sum + el[i]; if (s >= P.p) s -= P.p;
    if (seen & (1ull << s)) continue;
    ord[depth] = el[i];
    if (dfs_full(P, el, t, depth + 1, s, used | (1ull << i), seen | (1ull << s), ord)) return true;
  }
  return false;
}

struct Totals {
  u64 weight[MAXP] = {0}, searched[MAXP] = {0};
  u64 hard = 0, bad = 0, failW = 0, failN = 0;
  std::vector<std::vector<int>> counterexamples;
};

// Handles one canonical set on the CPU: budgeted attempts, then complete DFS.
static void cpu_handle(const Params& P, u64 M, Totals& T, bool alreadyCanonicalChecked) {
  unsigned char el[MAXP], ord[MAXP];
  int t = expand(M, el);
  int w = canonical_weight(P, M, el, t);
  if (w < 0) { T.bad++; return; }
  if (w == 0) { if (alreadyCanonicalChecked) T.bad++; return; }
  unsigned rng = (unsigned)(M * 0x9E3779B97F4A7C15ull >> 32) | 1u;
  bool ok = false;
  for (int r = 0; r < 64 && !ok; r++) {
    int budget = (2 * t + 8) << (r >> 3); if (budget > 20000) budget = 20000;
    ok = dfs_budget(P, el, t, budget, rng, ord);
  }
  if (!ok) ok = dfs_full(P, el, t, 0, 0, 0, P.forbidZero ? 1ull : 0ull, ord);
  if (ok) {
    if (!verify_order(P, M, ord, t)) { T.bad++; return; }
  } else {
    T.failW += w; T.failN++;
    if (T.counterexamples.size() < 100) {
      std::vector<int> v(el, el + t); T.counterexamples.push_back(v);
    }
  }
  T.weight[t] += w; T.searched[t]++;
}

// ---------------------------------------------------------------- main

static bool is_prime(int n) { if (n < 2) return false; for (int d = 2; d * d <= n; d++) if (n % d == 0) return false; return true; }

int main(int argc, char** argv) {
  if (argc < 2) { fprintf(stderr, "usage: %s <p> [--cpu] [--forbid-zero] [--batchbits B] [--out f]\n", argv[0]); return 2; }
  int p = atoi(argv[1]);
#ifdef __CUDACC__
  bool cpu = false;
#else
  bool cpu = true;                             // plain C++ build: CPU reference path only
#endif
  int batchBits = 26; const char* outFile = nullptr;
  Params P; memset(&P, 0, sizeof P); P.p = p;
  for (int i = 2; i < argc; i++) {
    if (!strcmp(argv[i], "--cpu")) cpu = true;
    else if (!strcmp(argv[i], "--forbid-zero")) P.forbidZero = 1;
    else if (!strcmp(argv[i], "--batchbits") && i + 1 < argc) batchBits = atoi(argv[++i]);
    else if (!strcmp(argv[i], "--out") && i + 1 < argc) outFile = argv[++i];
  }
  if (!is_prime(p) || p < 3 || p > 61) { fprintf(stderr, "p must be a prime, 3 <= p <= 61\n"); return 2; }
  if (batchBits < 8 || batchBits > 30) { fprintf(stderr, "--batchbits must be in 8..30\n"); return 2; }
  for (int a = 0; a < p; a++) for (int b = 0; b < p; b++) P.mul[a * MAXP + b] = (unsigned char)((a * b) % p);
  for (int a = 1; a < p; a++) for (int b = 1; b < p; b++) if ((a * b) % p == 1) P.inv[a] = (unsigned char)b;

  const int freeBits = p - 2;
  const u64 total = 1ull << freeBits;          // masks with element 1 present
  Totals T;
  auto t0 = std::chrono::steady_clock::now();
  auto secs = [&]() { return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(); };
  printf("p=%d sets=2^%d mode=%s forbidZero=%d\n", p, freeBits, cpu ? "cpu" : "gpu", P.forbidZero);
  fflush(stdout);

  if (cpu) {
    for (u64 x = 0; x < total; x++) cpu_handle(P, 1ull | (x << 1), T, false);
  } else {
#ifdef __CUDACC__
    CK(cudaMemcpyToSymbol(dP, &P, sizeof P));
    if (batchBits > freeBits) batchBits = freeBits;
    const u64 batch = 1ull << batchBits;
    const u64 hardCap = 1ull << 22;
    DevOut* dOut; u64* dHard;
    CK(cudaMalloc(&dOut, sizeof(DevOut)));
    CK(cudaMalloc(&dHard, hardCap * sizeof(u64)));
    std::vector<u64> hHard(hardCap);
    const int threads = 256;
    const u64 nBatches = total / batch;
    for (u64 bi = 0; bi < nBatches; bi++) {
      DevOut h; CK(cudaMemset(dOut, 0, sizeof(DevOut)));
      u64 blocks = (batch + threads - 1) / threads;
      kernel<<<(unsigned)blocks, threads>>>(bi * batch, batch, dOut, dHard, hardCap);
      CK(cudaGetLastError());
      CK(cudaMemcpy(&h, dOut, sizeof h, cudaMemcpyDeviceToHost));
      if (h.nHard > hardCap) { fprintf(stderr, "hard buffer overflow (%llu); lower --batchbits\n", h.nHard); return 1; }
      if (h.nHard) CK(cudaMemcpy(hHard.data(), dHard, h.nHard * sizeof(u64), cudaMemcpyDeviceToHost));
      for (int i = 0; i < MAXP; i++) { T.weight[i] += h.weight[i]; T.searched[i] += h.searched[i]; }
      T.bad += h.nBad; T.hard += h.nHard;
      for (u64 k = 0; k < h.nHard; k++) cpu_handle(P, hHard[k], T, true);
      if (nBatches <= 50 || (bi + 1) % (nBatches / 50) == 0 || bi + 1 == nBatches) {
        double s = secs();
        printf("  %llu/%llu batches  %.0f s  ETA %.0f s  hard=%llu  bad=%llu  failures=%zu\n",
               bi + 1, nBatches, s, s / (bi + 1) * (nBatches - bi - 1), T.hard, T.bad, T.counterexamples.size());
        fflush(stdout);
      }
    }
    cudaFree(dOut); cudaFree(dHard);
#else
    fprintf(stderr, "built without CUDA: use --cpu\n"); return 2;
#endif
  }

  u64 covered = 0, searched = 0;
  for (int i = 0; i < MAXP; i++) { covered += T.weight[i]; searched += T.searched[i]; }
  // Independent coverage checks: sizes must be binomial C(p-2, t-1); the number of representatives
  // must equal the number of orbits of nonempty subsets of F_p^* under multiplication (Burnside).
  bool bySizeOk = T.weight[0] == 0;
  for (int t = 1; t < p; t++) {
    u64 c = 1; for (int i = 0; i < t - 1; i++) c = c * (u64)(p - 2 - i) / (u64)(i + 1);
    if (T.weight[t] != c) bySizeOk = false;
  }
  for (int t = p; t < MAXP; t++) if (T.weight[t]) bySizeOk = false;
  u64 burn = 0;
  for (int d = 1; d <= p - 1; d++) if ((p - 1) % d == 0) {
    int ph = 0; for (int k = 1; k <= d; k++) { int a = k, b = d; while (b) { int r = a % b; a = b; b = r; } if (a == 1) ph++; }
    burn += (u64)ph << ((p - 1) / d);
  }
  u64 orbits = burn / (u64)(p - 1) - 1;
  bool orbitsOk = searched == orbits;
  std::string gpuName = "none";
#ifdef __CUDACC__
  if (!cpu) { cudaDeviceProp prop; if (cudaGetDeviceProperties(&prop, 0) == cudaSuccess) gpuName = prop.name; }
  std::string compiler = "nvcc " + std::to_string(__CUDACC_VER_MAJOR__) + "." + std::to_string(__CUDACC_VER_MINOR__);
#else
  std::string compiler = "c++ " + std::to_string(__cplusplus);
#endif
  double s = secs();
  std::string js = "{\"problem\":475,\"p\":" + std::to_string(p) + ",\"mode\":\"" + (cpu ? "cpu" : "gpu") +
    "\",\"forbidZero\":" + (P.forbidZero ? "true" : "false") + ",\"symmetry\":true" +
    ",\"setsChecked\":" + std::to_string(covered) + ",\"expected\":" + std::to_string(total) +
    ",\"setsSearched\":" + std::to_string(searched) + ",\"hardOnCpu\":" + std::to_string(T.hard) +
    ",\"verifierOrStabErrors\":" + std::to_string(T.bad) +
    ",\"orbitsBurnside\":" + std::to_string(orbits) + ",\"orbitCountOk\":" + (orbitsOk ? "true" : "false") +
    ",\"bySizeBinomialOk\":" + (bySizeOk ? "true" : "false") +
    ",\"batchBits\":" + std::to_string(batchBits) + ",\"gpu\":\"" + gpuName + "\",\"compiler\":\"" + compiler + "\"" +
    ",\"failures\":" + std::to_string(T.failN) +
    ",\"failingSetsContaining1\":" + std::to_string(T.failW) + ",\"bySize\":{";
  bool first = true;
  for (int i = 0; i < MAXP; i++) if (T.weight[i]) { js += (first ? "" : ",") + std::string("\"") + std::to_string(i) + "\":" + std::to_string(T.weight[i]); first = false; }
  js += "},\"counterexamples\":[";
  for (size_t k = 0; k < T.counterexamples.size() && k < 20; k++) {
    js += k ? ",[" : "[";
    for (size_t j = 0; j < T.counterexamples[k].size(); j++) js += (j ? "," : "") + std::to_string(T.counterexamples[k][j]);
    js += "]";
  }
  char tbuf[64]; std::time_t now = std::time(nullptr); std::strftime(tbuf, sizeof tbuf, "%Y-%m-%dT%H:%M:%SZ", std::gmtime(&now));
  js += "],\"seconds\":" + std::to_string(s) + ",\"date\":\"" + tbuf + "\"}";
  printf("%s\n", js.c_str());
  if (outFile) {
    FILE* f = fopen(outFile, "w");
    if (!f) { fprintf(stderr, "cannot write %s\n", outFile); return 6; }
    fputs(js.c_str(), f); fclose(f);
  }
  if (covered != total) { fprintf(stderr, "COUNT MISMATCH\n"); return 3; }
  if (T.bad) { fprintf(stderr, "VERIFIER/STABILISER ERRORS\n"); return 4; }
  if (!bySizeOk || !orbitsOk) { fprintf(stderr, "COVERAGE CHECK FAILED\n"); return 3; }
  if (T.failN && !P.forbidZero) { fprintf(stderr, "COUNTEREXAMPLES FOUND\n"); return 5; }
  return 0;
}
