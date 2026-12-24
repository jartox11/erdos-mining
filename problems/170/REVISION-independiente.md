# Independent review of the note on Problem 170

Reviewer: an AI system, asked to act as a hostile referee. No human mathematician took part. Date: 24 December 2026.

**Verdict: the mathematics (Proposition 1, Theorem 2, Lemma 4, Corollary 3) is correct as far as I can see. One sentence of the
introduction is not justified and must be changed (objection 1). The rest is wording.**

## What was checked

| Item | How | Result |
|---|---|---|
| U from the certificate | `revision_independiente_170.py`, exact integers, written from section 4 before reading `check.py` | U ≤ 2.434928041864, U < 2.434929 |
| U again | floating point: autocorrelation of the 16384 unit cells by FFT, same-cell atom terms removed (scratch script, not kept) | 2.43492804186 |
| K₀ | numerical maximum | 2.434467256 |
| Proposition 1 | by hand: dual LP, sign of t from A = ∅, strong duality, kernels via w_d = 2(1 − k(d)) ≥ 0 | correct |
| Section 3 | by hand | correct |
| Lemma 4 | by hand: scaling, independence, union of rules, end blocks, windows, order of errors | correct, small gaps below |
| Lemma 4, main estimate | simulation, toy certificate (3 cells, 2 components, masses on every rule), N = 4000, 40000, 400000 | see below |
| Lemma 4, window correction | exhaustive, all N < 60, 1 ≤ D ≤ N, W ≤ N + 1 | no failure |
| Corollary 3 | by hand; 2.4362 − 2.434929 = 0.001271 | correct; (ii) is properly conditional |
| Section 5, one vector is not enough | all real spectral factors, floating point, N = 3, …, 16 | nonnegative factor for N = 3, 4, 5; none for N = 6, …, 16 |
| Section 5, φ_w = L_N | ran `discrete_experiment.py` for N = 6 and 12 only | relative gap about 10⁻¹⁰ |

The two exact checkers turned out to use the same method (sum over components first, then one-sided limits at the nodes). They were
written separately, but the FFT computation is the check that differs in structure.

Simulation: E|A₀|²/N was 3.523, 3.555, 3.542 against the predicted 3.543. For lags above 3/8 of N the mean of r(d) agreed with T·f within
sampling noise (at most about 0.05). For smaller lags it was larger than T·f, by the amount of the dropped terms 2 d_i m_i. This is the safe direction.

Points of Lemma 4 that I tried to break and that hold: κ² = LN cancels the factor 1/L in both the size and the pair count; f_ℓ counts each
ordered pair (x, x + d) once; P(x chosen) ≥ (p + b)(1 − O(N^{-1/2})) for a union of independent rules; pairs that use an end block twice
over cost O(√N · N^{-1/2} · N^{-1/2}); pairs with both points in end blocks occur only for d near N, which is excluded; f is positive up to
s → T because of the end atoms.

## Objections

### 1. Must be corrected: "That value is below the published lower bounds" (introduction)

This is not proved. The value lim φ(N)/N is only known to lie in [2.434467, 2.434929]. Two of the lower bounds quoted in section 7, 2.43470 and
2.43471, lie inside that interval. Only 2.4362 is above U. Nothing here excludes that an inequality (1) gives 2.43470 or 2.43471.
Replacement: "That value is below the largest published lower bound, 2.4362 (a preprint, not verified here); the note does not decide
whether it is below the other two, 2.43470 and 2.43471."
If the conjecture of section 5 holds, the original sentence becomes true, but it is a conjecture.

### 2. Minor gaps in the proof of Lemma 4

* Correction step: the window should be taken with D ≥ 1. With D ≤ 0 (the window around lag 0) the set {N − jg : D ≤ N − jg < …} can contain
  negative integers, so A ⊄ {0,…,N}. Add: "we may take D ≥ 1".
* Size step: "independent indicators plus a constant" should read "plus a deterministic quantity"; the blocks have total size of order √N.
* End blocks: x + d must also be at distance ≥ C√N from the cell ends for the formula for b_i. This follows by taking C larger than the
  constant for the block lengths; say so.

### 3. Minor: Corollary 3(i) speaks of a *family* of inequalities

Proposition 1 treats one inequality. The step to a family is true and needs one line: an optimal random set satisfies, in expectation, every
inequality (1) and also E r_A(d) ≥ 1, so no set of such inequalities, used together, gives more than φ(N).

### 4. Minor: section 5

The experiment concerns φ_w, and φ(N) ≥ φ_w(N). So φ_w(N) = L_N does not by itself bound φ(N) from above. Say that passing from φ_w to φ in the
limit needs an argument like Lemma 4. The text is otherwise clearly marked as numerical.

### 5. Minor: attribution of K₀

According to search summaries of the literature, Rédei and Rényi had 2 + 4/(3π) = 2.4244…, and Leech optimised the parameter to get K₀.
"The Rédei–Rényi–Leech constant" is fine as a name, but section 7 could say this.

## Novelty (short search, 24 December 2026)

Zenodo, arXiv and GitHub searches for sparse ruler(s), difference basis/bases, autocorrelation constant, and these with fractional, random,
mixture or duality; web searches on Barnard–Steinerberger, Cloninger–Steinerberger and White. I found no fractional or random version of the problem
and no statement like Theorem 2. This was a search of titles, abstracts and summaries, not of full texts, so it is weak evidence.

* The abstracts of zenodo.25395960, 25162109, 24852178 and 25358315 confirm the values 2.4362, 2.43471, 2.43470 and 2.4367766 quoted in the note.
* Worth a look and perhaps a citation: linear programming bounds for the packing analogue (Golomb rulers and difference triangle sets;
  Lorentzen–Nilsen, Shearer, Meyer–Jaumard). They came up in a search summary; I did not read them.

## Not checked

* The proofs in the cited preprints, including the bound 2.4362 on which Corollary 3(ii) depends.
* The statement that two of those preprints discuss the limits of spectral arguments (full texts not read).
* `check2.c`, `generate.c` and `simulate.c` were not compiled or run (no C compiler available), and `generate.c` and `simulate.c` were not read.
* Section 5 for N = 17, …, 28 (spectral factors) and for the other values of N in the φ_w table, including N = 40.
