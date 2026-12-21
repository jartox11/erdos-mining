# Erdős #1206 — independent verification report

Checker written from the specification only; no `.py` file of the parent directory was opened or imported.
Python 3.14, standard library. Run finished 2026-12-21 14:43 (local); last directory listing of `certs\` at 14:43:26.

Files in this directory:

- `indep_check.py` — witness checker and certificate checker (`python -X utf8 indep_check.py`; writes `results.json`).
- `negative_controls.py` — negative controls (mutations in memory only).
- `chain.py` — derives the established range from `results.json`.
- `results.json` — machine-readable results.

## Result

**N1 = 383.** For every N in [375, 383] both a(N) >= N - tau_N (witness) and a(N) <= N - tau_N (valid unconditional
certificate at some J <= N with T = tau_N) are established:

| N | 375 | 376 | 377 | 378 | 379 | 380 | 381 | 382 | 383 |
|---|---|---|---|---|---|---|---|---|---|
| tau(N) | 74 | 74 | 74 | 75 | 75 | 75 | 75 | 75 | 75 |
| a(N) | 301 | 302 | 303 | 303 | 304 | 305 | 306 | 307 | 308 |

The chain stops at N = 384: the witness gives tau(384) <= 76, but no certificate `lower_N384_T76*.json` existed
when I ran (only `log_N384*.txt` were present, still being written). Beyond the chain, the verified files also settle
a(N) exactly for N = 393..400 (tau = 77, a = 316..323) and N = 425 (tau = 84, a = 341), but these are not part of
[375, N1] because 384..392 and 401..424 are open.

No conditional (`_cond`) certificate existed at any time during the run, so none was checked or used.

## 1. Witness files `data\tau_<N>.json`, N = 375..460

All 86 files: every element of `hitting_set` lies in [1, N], no repeated elements, and S = [1,N] \ hitting_set is
cube-Sidon (checked directly: all sums x^3+y^3, x <= y in S, pairwise distinct). The `tau`, `a`, `edges` fields of
every file agree with what I computed (|H|, |S|, number of quadruples). Verified |S| (= lower bound for a(N)):

| N | \|S\| | N | \|S\| | N | \|S\| | N | \|S\| | N | \|S\| | N | \|S\| |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 375 | 301 | 390 | 314 | 405 | 326 | 420 | 337 | 435 | 348 | 450 | 358 |
| 376 | 302 | 391 | 315 | 406 | 327 | 421 | 338 | 436 | 349 | 451 | 359 |
| 377 | 303 | 392 | 316 | 407 | 328 | 422 | 339 | 437 | 350 | 452 | 359 |
| 378 | 303 | 393 | 316 | 408 | 328 | 423 | 340 | 438 | 350 | 453 | 360 |
| 379 | 304 | 394 | 317 | 409 | 329 | 424 | 341 | 439 | 351 | 454 | 361 |
| 380 | 305 | 395 | 318 | 410 | 329 | 425 | 341 | 440 | 351 | 455 | 362 |
| 381 | 306 | 396 | 319 | 411 | 330 | 426 | 341 | 441 | 352 | 456 | 362 |
| 382 | 307 | 397 | 320 | 412 | 331 | 427 | 342 | 442 | 353 | 457 | 363 |
| 383 | 308 | 398 | 321 | 413 | 332 | 428 | 343 | 443 | 354 | 458 | 364 |
| 384 | 308 | 399 | 322 | 414 | 332 | 429 | 343 | 444 | 354 | 459 | 364 |
| 385 | 309 | 400 | 323 | 415 | 333 | 430 | 343 | 445 | 355 | 460 | 365 |
| 386 | 310 | 401 | 323 | 416 | 334 | 431 | 344 | 446 | 355 | | |
| 387 | 311 | 402 | 324 | 417 | 334 | 432 | 345 | 447 | 356 | | |
| 388 | 312 | 403 | 325 | 418 | 335 | 433 | 346 | 448 | 357 | | |
| 389 | 313 | 404 | 326 | 419 | 336 | 434 | 347 | 449 | 358 | | |

Witness tau_N = N - |S|: 74 (375–377), 75 (378–383), 76 (384–392), 77 (393–400), 78 (401–404), 79 (405–407),
80 (408–409), 81 (410–413), 82 (414–416), 83 (417–424), 84 (425), 85 (426–428), 86 (429), 87 (430–437),
88 (438–439), 89 (440–443), 90 (444–445), 91 (446–449), 92 (450–451), 93 (452–455), 94 (456–458), 95 (459–460).

## 2. Lower-bound certificates

All files matching `certs\lower_N<J>_T<T>.json` / `..._cond.json` present (all older than 2 minutes; the directory
was re-listed at the end, about 7 minutes after the first pass, with no new file):

| file | claim | verdict | nodes | leaves (c / i / l) | branch nodes | max depth | edges = len(E) |
|---|---|---|---|---|---|---|---|
| `lower_N300_T56.json` | tau(300) >= 56 | VALID | 1135 | 568 (0 / 0 / 568) | 567 | 23 | 258 ok |
| `lower_N375_T74.json` | tau(375) >= 74 | VALID | 23759 | 11880 (0 / 0 / 11880) | 11879 | 32 | 362 ok |
| `lower_N378_T75.json` | tau(378) >= 75 | VALID | 21727 | 10864 (0 / 0 / 10864) | 10863 | 30 | 366 ok |
| `lower_N393_T77.json` | tau(393) >= 77 | VALID | 15755 | 7878 (0 / 0 / 7878) | 7877 | 32 | 388 ok |
| `lower_N425_T84.json` | tau(425) >= 84 | VALID | 8379 | 4190 (0 / 0 / 4190) | 4189 | 35 | 434 ok |

All have DEN = 10^6 and `assume_out_N` false/absent. `lower_N300_T56.json` matches the name pattern and is valid, but
is irrelevant to the range 375..460.

What the checker enforces beyond the bare specification (all stricter, none looser): N and T fields must equal the
file name; JSON objects with duplicate keys are rejected; dual values must be genuine JSON integers > 0 (no floats,
no booleans); index keys must be canonical decimal strings in range; branch variable must be an integer in [1,N]
outside D and K; arithmetic is exact integer arithmetic throughout.

The quadruple list E is built by grouping all a^3+b^3 with a <= b <= N by value (a = b allowed, as in the
definition) and taking every pair of representations; the program asserts each resulting 4-set has four distinct
elements, which re-confirms the quoted theorem computationally for every N used.

### Soundness of a valid certificate

Invariant to prove for a node with state (D, K): *there is no hitting set H for N with |H| <= T-1, D ⊆ H and
H ∩ K = ∅* (call such an H "admissible at (D,K)").

- Leaf `c`: |D| > T-1 and D ⊆ H give |H| > T-1.
- Leaf `i`: some quadruple lies inside K, so it is disjoint from H; H is not a hitting set.
- Leaf `l`: let Q be the listed quadruples with weights y_k > 0. By (i) each is disjoint from D, so an admissible H
  must hit each of them with H' = H \ D. Hence
  sum_k y_k <= sum_k y_k·|E_k ∩ H'| = sum_{v in H'} load(v) <= |H'|·DEN,
  the last step by (ii), since every v in H' is outside K. So |H|·DEN = (|D| + |H'|)·DEN >= |D|·DEN + sum y_k
  > (T-1)·DEN by (iii), i.e. |H| > T-1. (Weak LP duality for the fractional matching / cover pair; exact integers,
  no rounding issue.)
- Branch `b` on v (v not in D ∪ K): an admissible H at (D,K) either contains v, and is then admissible at
  (D ∪ {v}, K), or does not, and is then admissible at (D, K ∪ {v}). If neither child admits one, neither does the
  parent. D and K stay disjoint.

By induction over the tree (the preorder list being consumed exactly guarantees the tree is complete and every
branch has both children), the root admits no admissible H.

- Unconditional root (∅, ∅): no hitting set of size <= T-1 exists at all, so tau(N) >= T.
- Conditional root (∅, {N}): no hitting set of size <= T-1 avoiding N exists. Suppose tau(N-1) >= T-1 and H is a
  hitting set for N with |H| <= T-1. Then N ∈ H. Every quadruple for N-1 is a quadruple for N not containing N,
  so it is hit by H \ {N}; thus H \ {N} is a hitting set for N-1 of size <= T-2, contradicting tau(N-1) >= T-1.
  Hence tau(N) >= T. So K = {N} at the root is legitimate under the hypothesis, and only under it.

## 3. Monotonicity

The quadruples for N are exactly the quadruples for N+1 contained in [1,N]. If H is a hitting set for N+1, then
H ∩ [1,N] meets every quadruple for N (such a quadruple is met by H, and all its elements are <= N), so
tau(N) <= |H ∩ [1,N]| <= tau(N+1). Thus tau is non-decreasing and tau(J) >= T implies tau(N) >= T for all N >= J.
(Also tau(N+1) <= tau(N) + 1, by adding N+1 to a hitting set for N — this is the inequality behind the conditional
argument.)

## 4. Negative controls (`negative_controls.py`)

- (a) Witness with one hitting-set element removed: for N = 375, 420 and 460, **every** single-element removal
  (74/74, 83/83, 95/95) is rejected, e.g. N = 375 minus element 2:
  `not cube-Sidon: (2, 34) and (15, 33) both give 39312`. Out-of-range element (N+1) also rejected.
- (b) Certificate with one dual value increased by DEN: rejected, e.g. `lower_N425_T84.json`, leaf at position 23,
  y[3] += 10^6: `load 1999999 > DEN on vertex 1 not in K`; same for `lower_N300_T56.json` (leaf at position 12).
- (c) Certificate with its last node deleted: rejected (`tree truncated: 8 open branch(es) at end of list` for
  N425; 7 for N300).
- Extra controls, all rejected: last node duplicated (`extra nodes after the tree is complete`), T raised by 1
  (`dual bound too weak`), `edges` field off by one.

## 5. Discrepancies, malformed files, doubts

- No malformed file, no discrepancy between claimed fields and my recomputation.
- No `_cond` certificate was available, so the conditional code path was exercised only by reasoning, not on real
  data; a conditional file should be re-run through `indep_check.py --certs-only` when it appears.
- Certificates for the gaps (T = 76 at J = 384; 78 at 401; 79 at 405; 80 at 408; 81 at 410; 82 at 414; 83 at 417;
  and everything from 426 on) did not exist at the time of the run. Log files for N = 384, 401, 405, 408, 410, 414,
  417, 426, 429, 430 show those jobs were still in progress. Until `lower_N384_T76` (or a usable conditional
  version) is verified, N1 stays at 383.
- `results.json` is cumulative: re-running `indep_check.py --certs-only` checks only new or changed certificate
  files, and `chain.py` then recomputes N1.
