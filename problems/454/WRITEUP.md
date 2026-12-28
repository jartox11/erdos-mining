# Erdős Problem #454 — records of M_n up to n = 10¹²

**Label: PARTIAL, computational, finite range.** For n ≥ 2 let M_n = min over 0 < i < n of (p_{n+i} + p_{n−i} − 2p_n), where p_k is the k-th prime
(p_1 = 2). The problem asks whether lim sup M_n = ∞. We extend the table of strict records of M_n from n ≤ 2·10¹⁰ to **n ≤ 10¹²** and find four new
records: **394, 442, 460 and 484**. There is no further record up to 10¹², so max M_n = 484 there, first at n = 572,057,021,546. Nothing is proved about the lim sup.

*Versions.* The first version of this file (26 December 2026, submission PM4WKN) covered n ≤ 2·10¹¹ and had the records 394 and 442. This version adds 2·10¹¹ < n ≤ 10¹²
and the records 460 and 484 (submission EU6XXX). On 28 December 2026 only sections 5 and 6 were updated: the run of the second program to 10¹² has finished and agrees.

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

All records with M_n > 218 for 2 ≤ n ≤ 10¹² (i is the least offset where the minimum is attained):

| n | p_n | M_n | i | |
|---|---|---|---|---|
| 292,090,918 | 6,282,735,829 | 226 | 2 | known |
| 307,628,667 | 6,633,716,527 | 246 | 397,076 | known |
| 1,292,628,097 | 29,821,997,753 | 254 | 1 | known |
| 1,655,256,640 | 38,616,785,593 | 284 | 4 | known |
| 5,353,210,078 | 131,460,832,753 | 298 | 5 | known |
| 9,339,028,614 | 234,768,456,199 | 314 | 2 | known |
| 14,839,749,733 | 380,215,809,577 | 388 | 2 | known |
| 71,286,106,007 | 1,942,933,413,221 | **394** | 3 | ours, first version |
| 118,829,630,210 | 3,301,864,561,819 | **442** | 4 | ours, first version |
| 537,339,645,102 | 15,772,292,794,637 | **460** | 1 | **new here** |
| 572,057,021,546 | 16,828,465,527,443 | **484** | 2 | **new here** |

With the 22 known records up to 218 (the last at n = 27,355,651), this makes 33 records for n ≤ 10¹².

## 4. Method

Fix a threshold T and a window W. The main run used T = 218 and W = 4096; since 218 is itself a record value, reached at n = 27,355,651, every later record has M_n > T.

*Phase 1.* A segmented sieve lists all primes up to a bound above p_{2N}, N = 10¹² (Dusart's upper bound for p_k; the program then checks that enough primes were found). For each n, the
values p_{n+i} + p_{n−i} − 2p_n are computed for i ≤ min(W, n − 1), and n is dropped as soon as one of them is ≤ T. This loses nothing, because M_n > T needs
all of them to be > T. The primes are counted exactly, chunk by chunk, which gives the index n, and every 8192nd prime of each chunk is stored.

*Phase 2.* For each n kept, the remaining offsets W < i < n are cut into blocks L ≤ i ≤ U. Since p_k is increasing,
p_{n+i} + p_{n−i} − 2p_n ≥ p_{n+L} + p_{n−U} − 2p_n ≥ q + q' − 2p_n on the block, where q and q' are the stored primes at or below the indices n + L and n − U. A block is skipped
only if this bound is at least the current minimum; otherwise its primes are sieved again and every i is evaluated. The n are processed in increasing order, in batches; the
evaluation of an n stops only when its minimum is no longer above T or a record already found at a smaller index. No heuristic about prime gaps is used.

Main run: 2,000,359,029,085 primes below 61,439,238,733,824; 2,185,874 values of n went to phase 2. Phase 1 is cut into 228,879 chunks of length 2²⁸ and is resumable. The first
228,143 chunks were done by the C port on a laptop (22 threads, about 5 hours: 43,291 of them in the run to 2·10¹¹, the rest afterwards). The last 736 chunks and all of phase 2
were done by `m454a.cpp` itself on a desktop (6 threads, 107 s and 490 s), after checking that the file of chunks had the same SHA-256 on both machines.

## 5. Verification

| run | range | outcome |
|---|---|---|
| engine A (phase 1 mostly by the C port, phase 2 by `m454a.cpp`) | n ≤ 10¹², T = 218 | the eleven records above (`results/records_1e12.txt`) |
| engine A, C port (`m454a_win_2e11.c`) | n ≤ 2·10¹¹, T = 218 | the first nine records (`results/records_2e11.txt`) |
| engine A, original (`m454a.cpp`), another machine | n ≤ 1.2·10¹¹ | the first nine records |
| engine B (`m454b.cpp`), another machine | n ≤ 1.2·10¹¹, T = 300 | 314, 388, 394, 442 at the same n, p_n and i |
| engine B (`m454b.cpp`), the same other machine | n ≤ 10¹², T = 300 | 314, 388, 394, 442, 460, 484 at the same n, p_n and i (`results/crossrun_b_1e12.txt`) |

- Engine B was designed separately: it reads the primes as one ordered stream with a ring buffer, counts the index directly and uses another sieve and another table. It is not formally
  independent work: both engines were written by AI agents of the same project.
- **The two engines agree on all records above 300 for n ≤ 10¹².** The run of engine B to 10¹² finished on 28 December 2026 (10 threads, 107,661 s). Since the record 314 is already
  reached at n = 9,339,028,614, every later record is above 300, so both programs cover the whole range after that n. The records up to 300 rest on engine A and on the published
  tables of section 2.
- The index: from the chunk counts of the main run we recomputed p_{10¹¹} = 2,760,727,302,517 and p_{10¹²} = 29,996,224,275,833, the known values (OEIS A006988), and the
  positions n of the records 460 and 484.
- The output of the runs on the other machine is in `results/crossruns.txt` (to 1.2·10¹¹) and `results/crossrun_b_1e12.txt` (engine B to 10¹²), without progress lines.
- The first seven rows agree with the published tables of section 2, found by other people's programs.
- `python verify454.py` (standard library, a few seconds) tests the five largest records with Miller–Rabin on every integer around p_n: the minimum over i ≤ 1000 and its position are as stated. We also ran
  it for i ≤ 3000. It does not check the index n or larger i.

## 6. Reproduce

```
g++ -O3 -march=native -fopenmp -std=c++17 m454a.cpp -o m454a
./m454a 1000000000000 218 4096 12 .       # N, T, W, threads, folder; resumable; a few GB of memory and disk
g++ -O3 -march=native -fopenmp -std=c++17 m454b.cpp -o m454b
./m454b 1000000000000 300 2048 10         # N, T, W, threads; about 30 hours, not resumable
python verify454.py
```

`m454a_win_2e11.c` (chunks up to 2·10¹¹) and `m454a_win.c` (the others), with `win_min.h`, are the ports used on the laptop (Windows threads instead of OpenMP, same algorithm; the second
also pauses on battery during phase 2). `SHA256SUMS` lists the files.
Small test: `./m454a 1000000000 218 4096 12 .` must print exactly the first two rows of the table in section 3.

## 7. Novelty and limits

Searched on 26 and 27 December 2026: the page of erdosproblemaday.com for #454 and its four reader submissions, the repositories they link, GitHub, OEIS and Zenodo. Apart from our own
first version, no table beyond n = 2·10¹⁰ and none of the values 394, 442, 460 and 484 was found. We did not read erdosproblems.com or its forum.

The records keep growing slowly, which is compatible with lim sup M_n = ∞ but is no evidence of it. The programs, the runs and the text are the work of an AI system; no human mathematician reviewed them, and nothing
is formalised in Lean.
