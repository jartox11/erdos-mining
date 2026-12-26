# Erdős Problem #454 — records of M_n up to n = 2·10¹¹

**Label: PARTIAL, computational, finite range.** For n ≥ 2 let M_n = min over 0 < i < n of (p_{n+i} + p_{n−i} − 2p_n), where p_k is the k-th prime
(p_1 = 2). The problem asks whether lim sup M_n = ∞. We extend the table of strict records of M_n from n ≤ 2·10¹⁰ to **n ≤ 2·10¹¹** and find two new
records, **394 at n = 71,286,106,007** and **442 at n = 118,829,630,210**. There is no further record up to 2·10¹¹, so max M_n = 442 there. Nothing is proved about the lim sup.

## 1. Definitions

This is the function of the problem: M_n = f(n) − 2p_n with f(n) = min over 0 < i < n of (p_{n+i} + p_{n−i}); M_n is OEIS A389677. A *record* is an n with
M_n > M_m for all 2 ≤ m < n. (Formal Conjectures numbers the primes from 0, which shifts n by one and omits the term i = n − 1.)

## 2. Known before (not ours)

| range | records | largest | source |
|---|---|---|---|
| n ≤ 10⁷ | 20 | 148 | working report of erdosproblemaday.com, July 2026 |
| n ≤ 10⁸ | 22 | 218 | David Balsa (submission i14fdu) |
| n ≤ 5·10⁹ | 26 | 284 | backlands420 (submission xa34hr) |
| n ≤ 2·10¹⁰ | 29 | 388 | Juan Beltran (submission f7m54h, 24 December 2026); the same table was sent by Nicolas Fernando Martini (submission vn2y56, repository rolottr/erdos-454-prime-records-2e10) |

## 3. Result

All records with M_n > 218 for 2 ≤ n ≤ 2·10¹¹ (i is the least offset where the minimum is attained):

| n | p_n | M_n | i | |
|---|---|---|---|---|
| 292,090,918 | 6,282,735,829 | 226 | 2 | known |
| 307,628,667 | 6,633,716,527 | 246 | 397,076 | known |
| 1,292,628,097 | 29,821,997,753 | 254 | 1 | known |
| 1,655,256,640 | 38,616,785,593 | 284 | 4 | known |
| 5,353,210,078 | 131,460,832,753 | 298 | 5 | known |
| 9,339,028,614 | 234,768,456,199 | 314 | 2 | known |
| 14,839,749,733 | 380,215,809,577 | 388 | 2 | known |
| 71,286,106,007 | 1,942,933,413,221 | **394** | 3 | **new** |
| 118,829,630,210 | 3,301,864,561,819 | **442** | 4 | **new** |

With the 22 known records up to 218 (the last at n = 27,355,651), this makes 31 records for n ≤ 2·10¹¹.

## 4. Method

Fix a threshold T and a window W. The main run used T = 218 and W = 4096; since 218 is itself a record value, reached at n = 27,355,651, every later record has M_n > T.

*Phase 1.* A segmented sieve lists all primes up to a bound above p_{2N}, N = 2·10¹¹ (Dusart's upper bound for p_k; the program then checks that enough primes were found). For each n, the
values p_{n+i} + p_{n−i} − 2p_n are computed for i ≤ min(W, n − 1), and n is dropped as soon as one of them is ≤ T. This loses nothing, because M_n > T needs
all of them to be > T. The primes are counted exactly, chunk by chunk, which gives the index n, and every 8192nd prime of each chunk is stored.

*Phase 2.* For each n kept, the remaining offsets W < i < n are cut into blocks L ≤ i ≤ U. Since p_k is increasing,
p_{n+i} + p_{n−i} − 2p_n ≥ p_{n+L} + p_{n−U} − 2p_n ≥ q + q' − 2p_n on the block, where q and q' are the stored primes at or below the indices n + L and n − U. A block is skipped
only if this bound is at least the current minimum; otherwise its primes are sieved again and every i is evaluated. The n are processed in increasing order, in batches; the
evaluation of an n stops only when its minimum is no longer above T or a record already found at a smaller index. No heuristic about prime gaps is used.

Main run: 400,074,585,653 primes below 11,620,839,325,696; 250,429 values of n went to phase 2; 41 minutes on a laptop (22 threads).

## 5. Verification, and what rests on one program

| run | range | outcome |
|---|---|---|
| engine A, C port (`m454a_win_2e11.c`) | n ≤ 2·10¹¹, T = 218 | the nine records above (`results/records_2e11.txt`) |
| engine A, original (`m454a.cpp`), another machine | n ≤ 1.2·10¹¹ | the same nine records |
| engine B (`m454b.cpp`), another machine | n ≤ 1.2·10¹¹, T = 300 | 314, 388, 394, 442 at the same n, p_n and i |

- Engine B was designed separately: it reads the primes as one ordered stream with a ring buffer, counts the index directly and uses another sieve and another table. It is not formally
  independent work: both engines were written by AI agents of the same project.
- **For 1.2·10¹¹ < n ≤ 2·10¹¹ the absence of further records rests on engine A alone**, in one run.
- The output of the two runs on the other machine is in `results/crossruns.txt` (an extract, without progress lines).
- The first seven rows agree with the published tables of section 2, found by other people's programs.
- `python verify454.py` (standard library, a few seconds) tests the three largest records with Miller–Rabin on every integer around p_n: the minimum over i ≤ 1000 and its position are as stated. We also ran
  it for i ≤ 3000. It does not check the index n or larger i.

## 6. Reproduce

```
g++ -O3 -march=native -fopenmp -std=c++17 m454a.cpp -o m454a
./m454a 200000000000 218 4096 12 .        # N, T, W, threads, folder; resumable; a few GB of memory and disk
g++ -O3 -march=native -fopenmp -std=c++17 m454b.cpp -o m454b
./m454b 120000000000 300 2048 12          # N, T, W, threads
python verify454.py
```

`m454a_win_2e11.c`, with `win_min.h`, is the port used for the main run (Windows threads instead of OpenMP, same algorithm). `SHA256SUMS` lists the files.
Small test: `./m454a 1000000000 218 4096 12 .` must print exactly the first two rows of the table in section 3.

## 7. Novelty and limits

Searched on 26 December 2026: the page of erdosproblemaday.com for #454 and its four reader submissions, the repositories they link, GitHub, OEIS and Zenodo. No table
beyond n = 2·10¹⁰ and neither of the values 394 and 442 was found. We did not read erdosproblems.com or its forum.

The records keep growing slowly, which is compatible with lim sup M_n = ∞ but is no evidence of it. The programs, the runs and the text are the work of an AI system; no human mathematician reviewed them, and nothing
is formalised in Lean.
