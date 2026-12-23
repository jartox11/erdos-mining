# Erdős #161: the threshold F^(t)(n, α) for fixed n as α → 1/2

**Status: small partial result.** It takes the wording "for fixed n, t" literally: n and t are fixed, and α is close to 1/2 or m close to n. The substantive question of Erdős is about orders of growth as n → ∞, in
particular the jump at α = 0 for t = 3. That question is not addressed here.

## Setting

For 0 < α < 1/2 and n > t ≥ 1, F(n, α) = F^(t)(n, α) is the least m for which the t-subsets of [n] = {1, …, n} can be coloured with two colours so that every X ⊆ [n] with
|X| ≥ m contains at least α·C(|X|, t) sets of each colour. The value m = n+1 (no condition) is allowed. (Erdős is reported to ask for "more than" instead of "at least"; with that
version the end points of the ranges below change sides, for instance α₀ ≤ α < 1/2 in Theorem 1(c).) Write a colouring as x: C([n], t) → {1, −1} and put
S(X) = Σ_{T⊆X} x(T). The smaller colour class inside X has (C(|X|, t) − |S(X)|)/2 members. Let a(n, m) be the largest a such that some colouring has at least a sets of each colour in every m-set.

*Averaging.* If every m-set has at least α·C(m, t) sets of each colour, so has every larger set. Hence a(n, m)/C(m, t) does not decrease with m, and **F(n, α) = min{m : a(n, m) ≥ α·C(m, t)}**.
Clearly a(n, t) = 0, so F(n, α) ≥ t+1.

For fixed n and t, F is a step function of α. The results determine its last step for all n when t = 2 or 3. For larger t they give a lower bound, the cases M ≥ n−2, and a reformulation.

## What was known

* As n → ∞ with α fixed, F has order (log n)^{1/(t−1)} for α near 1/2 (Erdős–Hajnal, Erdős–Spencer, Conlon–Fox–Sudakov), and for t ≥ 4 the only jump in order of growth is at α = 0
  (Mubayi, arXiv:2611.33108; Lean versions in `imperialsailren-netizen/erdos-161-lean` and `patators-commits/erdos-161-nikiforov-unconditional`). We have not checked these works and do not use them.
* The whole function for n = t+2: working report of erdosproblemaday.com on #161 (26 July 2026).
* The whole function for t = 3, 7 ≤ n ≤ 11: `backlands420/erdos-161-triples` (22 December 2026), with a SAT solver for one value. That work already uses the averaging
  reduction, the numbers a(n, m), and, for n = 11, the second-moment identity with the parity argument that we use for Theorem 3.
* Splitting all t-subsets into two r-designs with the same parameters (a *halving*) is a classical topic in design theory; see Theorem 1(d). A. Gyárfás (*Large sets of t-designs and a Ramsey-type problem*,
  Integers 18 (2018), A53) showed that a Ramsey-type number for more colours is governed by large sets of designs, also by passing to complements. We found no source that relates F to halvings. A search miss is not
  proof of novelty.

## Results

Let M = M(n, t) be the largest m ≤ n such that C(m, t) is odd (M exists, as C(t, t) = 1), and let α₀ = 1/2 − 1/(2·C(M, t)).

**Theorem 1.**
(a) For all n > t ≥ 1 and α₀ < α < 1/2: F(n, α) ≥ M+1.
(b) If M ≥ n−2, there is equality for all α < 1/2 sufficiently close to 1/2.
(c) If t = 2 or t = 3, then F(n, α) = M+1 **exactly for** α₀ < α < 1/2, and F(n, α) ≤ M for 0 < α ≤ α₀ (an empty range if M = t). Explicitly, M+1 is

| | n ≡ 0 | n ≡ 1 | n ≡ 2 | n ≡ 3 (mod 4) |
|---|---|---|---|---|
| t = 2 | n | n−1 | n+1 | n+1 |
| t = 3 | n | n−1 | n−2 | n+1 |

so M+1 = 4⌊(n+1)/4⌋ for t = 3.
(d) In general, for α close to 1/2, F(n, α) = n−r, where r is the largest number such that the t-subsets of [n] have a halving into two r-designs (r = −1 if C(n, t) is odd).

Parts (a)–(c) are proved below from first principles. By (d), the statement "F = M+1 near 1/2 for all n and t" is equivalent to the conjecture of Hartman (1987): a halving of the t-subsets of [n] into two r-designs exists if (and only if)
C(n−i, t−i) is even for 0 ≤ i ≤ r. Indeed C(n−i, t) = Σ_{j≤i} (−1)^j C(i, j) C(n−j, t−j), a triangular system with diagonal ±1, so these numbers are even for all i ≤ r exactly when C(m, t) is even for n−r ≤ m ≤ n, that is, when
r ≤ n−M−1. For r = 2 the conjecture is a theorem of Ajoodani-Namini (1998). Granting it, there is equality in (b) also for M = n−3. His thesis announces further results for r = 3 and for t = r+1. We know these works only from
abstracts and citations and do not use them.

**Theorem 2.** For all n > t ≥ 1, with E = ⌊C(n, t)/2⌋: a(n, n) = E and a(n, n−1) = E − ⌈tE/n⌉. So F(n, α) = n+1 exactly for α > E/C(n, t), and F(n, α) = n exactly for
a(n, n−1)/C(n−1, t) < α ≤ E/C(n, t).

**Theorem 3.** Let n ≥ 2t and t ≤ m ≤ n, and let I be the set of i ∈ {0, …, t} with C(n−i, t−i) odd (so t ∈ I). Then every colouring has an m-set X with

 S(X)² ≥ Q(n, m) := (1/C(n, m))·Σ_{i∈I} C(n, i)·C(n−2t, m−2t+i).

So F(n, α) > m whenever α > 1/2 − √Q(n, m)/(2·C(m, t)). For m ≤ n−t the term i = t alone gives F(n, α) > m whenever

 α > 1/2 − ½·√( C(n−m, t) / (C(m, t)·C(n−t, t)) ).

(Binomials with a negative lower entry are 0.) For t = 3, n = 11 and m = 4, …, 11, Theorem 3 and integrality give a(11, m) ≤ 1, 3, 8, 16, 27, 41, 59, 82. According to `backlands420` the true
values are 1, 3, 8, 16, 26, 41, 59, 82 (26 rests on a SAT solver without a proof certificate), so the bound is sharp except at m = 8. The method for this case is theirs; Theorem 3 states it for all n, t, m and adds the closed form.

## Proofs

**Lemma 1.** Let t ≤ m ≤ n and r = n−m. Then S(X) = 0 for all m-sets X if and only if x(J) := Σ_{T⊇J} x(T) = 0 for all J with |J| ≤ r. In that case r ≤ t−1.

*Proof.* For R ⊆ [n] let A(R) = S([n]∖R). Inclusion–exclusion gives A(R) = Σ_{J⊆R} (−1)^{|J|} x(J) and x(J) = Σ_{R⊆J} (−1)^{|R|} A(R). The first formula gives "if". For "only if", let |R| ≤ r. Summing S
over the m-subsets of Y = [n]∖R counts every T ⊆ Y exactly C(|Y|−t, m−t) ≥ 1 times, so A(R) = 0, and the second formula applies. If r ≥ t, then x(T) = 0 for a t-set T, impossible. ∎

The condition x(J) = 0 for |J| ≤ r says that each colour class is an r-design and that both have the same parameters. This proves (d): for α close enough to 1/2, a(n, m) ≥ α·C(m, t) means a(n, m) = C(m, t)/2,
that is, some colouring has S = 0 on all m-sets.

**Proof of (a).** C(M, t) is odd, so a(n, M) ≤ (C(M, t)−1)/2 = α₀·C(M, t) < α·C(M, t). By averaging the same holds in density for every m ≤ M. ∎

**Lemma 2.** For 0 ≤ e ≤ C(n, t) there is a family of e t-subsets of [n] whose degrees differ by at most 1.

*Proof.* Take a family H of e sets with Σ_v d(v)² least. If d(u) ≥ d(v)+2, then more members of H contain u and not v than v and not u. So for some T ∈ H with u ∈ T, v ∉ T the set T−u+v is not in H.
Exchanging them lowers the sum of squares. ∎

**Proof of Theorem 2.** a(n, n) = E is clear. Let H be one colour class and e = |H| ≤ E (choose the smaller one). An (n−1)-set [n]∖v contains e−d(v) members of H, and some v has d(v) ≥ ⌈te/n⌉. The function
e − ⌈te/n⌉ does not decrease in e, because t < n. So a(n, n−1) ≤ E−⌈tE/n⌉. Conversely take H from Lemma 2 with e = E. All degrees are ⌊tE/n⌋ or ⌈tE/n⌉, so [n]∖v contains at least
E−⌈tE/n⌉ sets of H. For the other class, with E′ = C(n, t)−E ∈ {E, E+1} members, the degrees also differ by at most 1, so the same argument gives at least E′−⌈tE′/n⌉ ≥ E−⌈tE/n⌉. The statement on F follows. ∎

**Proof of (b).** If M = n, the lower bound (a) is n+1, the largest possible value. If M = n−1, then C(n, t) is even and a(n, n) = C(n, t)/2, so F ≤ n. If M = n−2, then C(n, t) and C(n−1, t) are even, hence also
C(n−1, t−1) = C(n, t)−C(n−1, t) = tC(n, t)/n. So tE/n = C(n−1, t−1)/2 is an integer, a(n, n−1) = (C(n, t)−C(n−1, t−1))/2 = C(n−1, t)/2, and F ≤ n−1. ∎

**Lemma 3.** For every n ≡ 2 (mod 4) there is x: C([n], 3) → {1, −1} with x({p, q}) = 0 for every pair {p, q} (sum over the triples that contain it).

*Proof.* For n = 2 there are no triples. Let n = 4k+2 and let x be given on V, |V| = n. We extend it to V ∪ {1, 2, 3, 4} (four new points).
By Lemma 2 there is a graph G on V with k(4k+3) edges in which 2k vertices have degree 2k+1 and 2k+2 vertices have degree 2k. Let s(pq) = 1 for edges of G and −1 for the other pairs, and
σ(p) = Σ_q s(pq). As p has 4k+1 partners, σ(p) = 1 if its degree is 2k+1 and σ(p) = −1 if it is 2k. So Σ_p σ(p) = −2. Choose h: V → {1, −1} with Σ_p h(p) = 0, and let (c₁, c₂, c₃, c₄) = (1, −1, −1, 1). Define

* x(p, q, j) = c_j·s(pq) for p, q ∈ V;
* x(p, 2, 3) = σ(p), x(p, 1, 4) = −σ(p), x(p, 1, 2) = x(p, 3, 4) = h(p), x(p, 1, 3) = x(p, 2, 4) = −h(p) for p ∈ V;
* x({1, 2, 3, 4}∖{j}) = c_j.

Pairs in V: the old triples give 0, the new ones s(pq)·Σc_j = 0. Pairs {p, j}: the triples with a second old point give c_jσ(p). Those with two new points give, for j = 1, h−h−σ = −σ; for j = 4,
−σ+h−h = −σ; for j = 2, σ+h−h = σ; for j = 3, σ−h+h = σ. This is −c_jσ(p) each time. Pairs of new points: {2, 3} gets Σσ(p)+c₁+c₄ = −2+2 = 0, and {1, 4} gets −Σσ(p)+c₂+c₃ = 2−2 = 0. Each of the other four gets
±Σh(p) = 0 and one of c₁, c₄ plus one of c₂, c₃, which is 0. ∎

**Proof of (c).** C(m, 2) is odd exactly for m ≡ 2, 3 and C(m, 3) exactly for m ≡ 3 (mod 4). This gives the table. It remains to find colourings that show F(n, α) ≤ M+1 for α < 1/2 and F(n, α) ≤ M for α ≤ α₀.

*t = 3.* Let N ≡ 2 (mod 4) be the least such number with N ≥ n if n ≢ 3 (mod 4). Then M = N−3 ≤ n ≤ N. Take x on [N] from Lemma 3. All pair sums are 0, so the sums at single points and the total are 0 too. By the formula for A(R),
S(X) = 0 for |X| ≥ N−2 and S([N]∖R) = −x(R) = ±1 for |R| = 3. Restrict x to [n]. All sets with N−2 = M+1 or more elements are balanced (such sets exist: n ≥ M+1, because n ≢ 3), and those with M elements have
(C(M, 3)−1)/2 = α₀C(M, 3) sets of the smaller colour. If n ≡ 3, then M = n, and a(n, n) = (C(n, 3)−1)/2 by Theorem 2.

*t = 2.* If n ≡ 2, 3, then M = n and Theorem 2 applies as before. If n ≡ 0 or 1, let N ∈ {n, n+1} be ≡ 1 (mod 4), and take a graph on [N] that is regular of degree (N−1)/2 (Lemma 2 with N(N−1)/4 edges). Its ±1 colouring
has point sums 0 and total 0, so S(X) = 0 for |X| ≥ N−1 and S([N]∖R) = x(R) = ±1 for |R| = 2. Here M = N−2. Restrict to [n] as before. ∎

**Proof of Theorem 3.** Let |T∩T′| = s for t-sets T, T′. The number of m-sets that contain both is C(n−2t+s, m−2t+s) = Σ_i C(s, i)·C(n−2t, m−2t+i) (Vandermonde), and C(s, i) is the number of i-sets in T∩T′. Therefore

 Σ_{|X|=m} S(X)² = Σ_{T,T′} x(T)x(T′)·#{X ⊇ T∪T′} = Σ_{i=0}^{t} C(n−2t, m−2t+i)·Σ_{|J|=i} x(J)².

x(J) is a sum of C(n−|J|, t−|J|) signs. If that number is odd, x(J)² ≥ 1. This gives the first claim. If F(n, α) ≤ m, some colouring has |S(X)| ≤ (1−2α)C(m, t) for all m-sets, which gives the
condition on α. The closed form is the identity C(n, t)·C(n−2t, m−t)·C(n−t, t) = C(n, m)·C(m, t)·C(n−m, t). ∎

## Check

`python3 verify_161.py` (standard library, a few seconds) checks: the parity statements for t ≤ 12, n < 80; the construction of Lemma 3 for n = 6, 10, …, 42, with all pair sums, and S([n]∖R) = −x(R) for n ≤ 18; the value
a(n, n−1) on explicit colourings for t ≤ 4, n ≤ 11; **all** colourings for t = 2, n ≤ 7; t = 3, n ≤ 6; (t, n) = (4, 6), (5, 7), from which it computes every a(n, m) and compares with Theorems 1 to 3; and the identity in the proof of Theorem 3 on random
colourings. It also checks the stored halvings in `certs/halvings.json`. One of them splits the 4-subsets of an 11-set into two 3-designs. With (a) it gives one more exact case: F^(4)(n, α) = 8 for 8 ≤ n ≤ 11 exactly
when 17/35 < α < 1/2. (Restrict the colouring as in the proof of (c); here S([11]∖R) = x(R) for |R| = 4, and M = 7.) The theorems themselves are proved by hand.

## Not claimed

Nothing about orders of growth for fixed α as n → ∞, nor about the prize question. Theorem 3 is a standard second-moment argument, already used by `backlands420` for t = 3, n = 11. For n → ∞ and m of order n, results of Erdős–Spencer type give discrepancies of a larger
order; the point here is an explicit inequality for every n and m. Halvings of triples for n ≡ 2 (mod 4) were known in design theory (see arXiv:1901.10179 for several constructions); Lemma 3 is included to keep the proof self-contained. No formal proof.

## References

* P. Erdős, *Problems and results on graphs and hypergraphs: similarities and differences*, in: Mathematics of Ramsey Theory (1990), 12–28 (not read directly).
* A. Hartman, *Halving the complete design*, Ann. Discrete Math. 34 (1987) 207–224 (not read directly).
* S. Ajoodani-Namini, *All block designs with b = C(v,k)/2 exist*, Discrete Math. 179 (1998) 27–35 (not read directly).
* A. Gyárfás, *Large sets of t-designs and a Ramsey-type problem*, Integers 18 (2018), A53 (not read in full).
* D. Mubayi, *Large blow-ups of uniform hypergraphs*, arXiv:2611.33108 (2026).
