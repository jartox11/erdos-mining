# Erdős Problem #779 (Deaconescu): proved witnesses for every 2 ≤ n ≤ 600

**Status of this note: a partial result. The problem itself (all n > 1) remains open.**

## Statement

Let p_1 < p_2 < … be the primes and P = P_n = p_1 p_2 ⋯ p_n. Deaconescu asked whether for every n > 1 there is
a prime p with p_n < p < P such that P + p is prime.

**Theorem.** For every 2 ≤ n ≤ 600 there is a prime p with p_n < p < P_n such that P_n + p is prime.
For each such n the file `witnesses.jsonl` gives an explicit p together with primality *proofs* (not
probable-prime tests) of p and of P_n + p, and `verify779.py` (pure Python, standard library only) checks them.

## What was known

* Deaconescu checked n ≤ 1000 (as recorded with the problem); the tables behind OEIS A005235 (Fortunate
  numbers: the least m > 1 with P_n + m prime) reach n = 4600. Those computations take the *least* offset, so
  P_n + m is a number of thousands of digits with no special form, and they rely on probable-prime tests.
* The working report on erdosproblemaday.com (27 July 2026) certifies the least-offset witnesses with APRCL
  for 2 ≤ n ≤ 100 only, and notes that turning the larger probable primes into proved primes is expensive.

So, to our knowledge, the statement was *proved* only for n ≤ 100 and supported by probable primes beyond.

## The idea: do not take the least p

The problem allows any prime p below P. Fix j with Q = p_1 ⋯ p_j satisfying Q³ ≥ P, and look for k ≥ 1 with

    p = Q·k + 1 prime,    N = P + p prime,    p < P.

Then p − 1 = Q·k and N − 1 = Q·(P/Q + k) are both divisible by the completely factored number Q, and
Q ≥ P^{1/3} is large enough for the classical N − 1 primality test. Both primality proofs become a handful of
modular exponentiations. (The verifier checks p_n < p < P explicitly.) For n ≤ 12 the least prime offset is
used instead and both numbers (below 10^13) are proved prime by trial division.

## The primality theorem used

**Lemma A (Pocklington).** Let x > 1, let q be a prime with q^e ∥ x − 1, e ≥ 1, and let a satisfy
a^{x−1} ≡ 1 (mod x) and gcd(a^{(x−1)/q} − 1, x) = 1. Then every prime ℓ | x has ℓ ≡ 1 (mod q^e).

*Proof.* Let d be the order of a modulo ℓ. Then d | x − 1, and d ∤ (x − 1)/q since ℓ ∤ a^{(x−1)/q} − 1.
Hence q^e | d, and d | ℓ − 1. ∎

**Lemma B (Brillhart–Lehmer–Selfridge 1975, Theorem 5 with m = 1).** Let x > 1 be odd, x − 1 = F·R with F > 0 even,
gcd(F, R) = 1, and suppose the hypothesis of Lemma A holds for every prime q | F (with some a depending on q).
Write R = 2F·s + r with 0 ≤ r < 2F. If x ≤ 2F³ and either s = 0 or r² − 8s is not a perfect square, then x is
prime.

*Proof.* By Lemma A every prime factor of x is ≡ 1 (mod F). Suppose x is composite and let ℓ be a prime factor;
then ℓ = aF + 1 and x/ℓ = bF + 1 with integers a, b ≥ 1 (x/ℓ > 1 and x/ℓ ≡ 1 mod F). Expanding,
R = abF + a + b. Since F is even and gcd(F, R) = 1, R is odd, so a + b is odd, so ab is even and
abF ≡ 0 (mod 2F); hence a + b ≡ r (mod 2F). If a + b ≥ 2F then ab ≥ a + b − 1 ≥ 2F − 1 and
x = abF² + (a + b)F + 1 ≥ (2F − 1)F² + 2F² + 1 > 2F³, contrary to assumption. So a + b = r, hence ab = 2s,
so s ≥ 1 and r² − 8s = (a − b)² is a perfect square. ∎

In our application F is the full part of x − 1 supported on p_1, …, p_j (so F ≥ Q, F is even and
gcd(F, R) = 1), and x < 2P ≤ 2Q³ ≤ 2F³.

## Certificate format and what the verifier does

One JSON line per n. `{"n", "method":"bls", "j", "k", "cert_p", "cert_N"}`; each `cert` is a list of pairs
`[a, [q, …]]` whose prime lists together cover p_1, …, p_j. The verifier

1. builds the primes with its own sieve and P_n = p_1 ⋯ p_n;
2. sets Q = p_1 ⋯ p_j, p = Qk + 1, checks p_n < p < P_n;
3. for x = p and x = P_n + p: divides the primes p_1, …, p_j out of x − 1 to get F and R (each must divide),
   checks x ≤ 2F³ and the "s = 0 or r² − 8s non-square" condition, and for every pair `[a, group]` checks
   a^{(x−1)/q}: its q-th power is 1 mod x, and the gcd of x with the product of all (a^{(x−1)/q} − 1) is 1;
4. requires the groups to cover every prime p_1, …, p_j.

The numbers a^{(x−1)/q} for all q in a group are obtained from a^{(x−1)/∏q} by a product tree, so a proof
costs about log₂ j full exponentiations instead of j.

`verify779.py --selftest` also runs negative controls: Carmichael numbers and other composites are never
accepted for any base a < 60; tampered or malformed records (a dropped prime, base 1, j − 1, swapped certificates, non-integer
fields, empty groups) are rejected. `trial` records are accepted only for n ≤ 12.

## Two implementations

* `search779.py` finds the witnesses (sieve on k, base-2 Fermat tests and the certificate bases computed with
  GMP through ctypes).
* `verify779.py` shares no code with it and uses only Python's built-in integers.

## Reproduce

    python verify779.py witnesses.jsonl 2 600 --selftest
    # expected last two lines:  checked n = 2..600: 0 failures  /  RESULT: ALL VERIFIED

## Remarks

* This does not address Erdős's expectation that the least such p is n^{O(1)}: our p is about P^{1/3}.
* The range stops at 600 only because of search time (roughly n^5; n = 600 takes a few CPU-minutes): each further n needs two primes of the special
  form, found after about (log p)(log N)/(e^{2γ} log p_j log p_n) trials.

## References

* M. Deaconescu, problem cited in R. K. Guy's column, Amer. Math. Monthly (see erdosproblems.com/779).
* J. Brillhart, D. H. Lehmer, J. L. Selfridge, New primality criteria and factorizations of 2^m ± 1,
  Math. Comp. 29 (1975), 620–647.
* H. C. Pocklington, Proc. Cambridge Philos. Soc. 18 (1914–16), 29–30.
* A. Čejchan, M. Křížek, L. Somer, J. Integer Seq. 25 (2022), Article 22.1.4; OEIS A005235.
* Erdős Problem a Day, working report on #779 (27 July 2026), erdosproblemaday.com/report/779.

## Addendum (21 December 2026): 2 ≤ n ≤ 700

The same search was continued. `witnesses700.jsonl` contains records for every 2 ≤ n ≤ 700; its first 599 lines
are identical to `witnesses.jsonl`. At n = 700, P + p has 2,249 digits and p has 756 (j = 275, k = 52513).

    python verify779.py witnesses700.jsonl 2 700 --selftest
    # expected last two lines:  checked n = 2..700: 0 failures  /  RESULT: ALL VERIFIED

So the Theorem holds with 700 in place of 600. The search was stopped there: around n = 716 one value of n
costs 20–40 CPU-minutes.

## Addendum (24 December 2026): 2 ≤ n ≤ 1000

The search was resumed with more parallel processes (14 instead of 4) and now covers the whole range that Deaconescu checked.
`witnesses1000.jsonl` contains records for every 2 ≤ n ≤ 1000; its first 699 lines are identical to
`witnesses700.jsonl`. So the Theorem holds with 1000 in place of 600.

    python verify779.py witnesses1000.jsonl 2 1000 --selftest
    # expected last two lines:  checked n = 2..1000: 0 failures  /  RESULT: ALL VERIFIED

**What is new here and what is not.** On 23 December 2026 backlands420 published proved witnesses for
701 ≤ n ≤ 800 (github.com/backlands420/erdos-779-proved-701-754), with the method of this note and code of their
own, before this addendum. Our records for 701 ≤ n ≤ 800 come from our own search (21 of them found on 21 December, the rest on the evening of
23 December); in
99 of these 100 cases both searches found the same pair (j, k), and for n = 795 we have k = 253410 where they have
k = 1515845. We verified our records only; we did not run their file or their checker. So for 701 ≤ n ≤ 800 this
addendum is an independent confirmation, and **the new range is 801 ≤ n ≤ 1000** (200 values).

**Sizes.** At n = 1000 (p_n = 7919), P + p has 3,393 digits and p has 1,138 (j = 389, k = 389862). In the new
range k goes from 291 (n = 808) to 1,354,673 (n = 989), with median about 10^5.

**Cost.** The 200 new records took about 67 CPU-hours with GMP (9.2 million sieve survivors k tested); the 300 records
for 701 ≤ n ≤ 1000, about 75 CPU-hours (12.1 million). In the new range one value of n costs from a few seconds (3 s, n = 808) to
2.8 CPU-hours (n = 835), with median 8 CPU-minutes: the cost depends on how soon a good k turns up.

**Checks.** See `RESULTADO.md` for what was run and on which machine.

Additional reference: backlands420, *Erdős #779 (Deaconescu): proved witnesses for every 701 ≤ n ≤ 800*,
github.com/backlands420/erdos-779-proved-701-754 (23 December 2026).
