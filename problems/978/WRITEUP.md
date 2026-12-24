# Erdős #978, parts (ii) and (iii): rebuild of OpenAI's Lean proof, bridged to Formal Conjectures

**The theorem and its Lean proof are OpenAI's.** What is ours: a rebuild from source on our own machine, the axiom
and statement checks, and a short Lean bridge to the statements `erdos_978.parts.ii` and `erdos_978.parts.iii` of
Formal Conjectures. This is not a new solution. erdosproblemaday.com published the same replay and a stronger bridge on
22 October 2026 (section 5).

## 1. The problem

Let f ∈ ℤ[x] be irreducible of degree k > 2, k not a power of 2, with positive leading coefficient.

- **(i)** Do the n with f(n) (k−1)-power-free have positive density?
- **(ii)** If k > 3 and no prime p has p^(k−2) dividing every f(n), are there infinitely many n with f(n)
  (k−2)-power-free?
- **(iii)** Is n⁴ + 2 squarefree infinitely often?

| Part | Answer | Source | In this package |
|---|---|---|---|
| (i) | Yes, if f(n) has no fixed (k−1)-th power divisor | Hooley (1967) | Cited, **not formalised** |
| (ii) | Yes | OpenAI (September 2026) | Lean, rebuilt and bridged |
| (iii) | Yes | OpenAI (September 2026) | Lean, rebuilt and bridged |

**The condition in (ii) is needed.** Take f = x(x−1)(x−2)(x−3)(x−4)(x−5) + 32, of degree 6. It is irreducible (it has no
factor of degree 1 to 3 mod 5), and 16 = 2⁴ divides every value, because 720 divides any product of six consecutive
integers. So no value is 4-power-free. The point is not ours: Formal Conjectures records it
as `variants.allow_fixed_divisors`, disproved by DeepMind's prover agent.

## 2. What was rebuilt

`openai/math` at commit `adc7f1241b42e322a6451854ab7e4b4c146bf78a`, theorem `OAI.QuarticPowerFree.allDegrees`
(`lean/OAI/NumberTheory/PowerFree/Main.lean`, line 144): for f irreducible over ℚ of degree d ≥ 4 with no fixed prime
(d−2)-th power divisor, the number of n ≤ X with f(n) (d−2)-power-free is c·X + o(X), where c > 0 is the Euler product.

| Check | Result | File in `evidence/` |
|---|---|---|
| Import closure | 63 modules, 23,269 lines, only Mathlib outside it | `sources.sha256` |
| Build, Lean 4.34.1, Mathlib `d13f23b7` | 63 of 63, no errors | `build.log`, `ENVIRONMENT.txt` |
| Axioms of `allDegrees` and of both bridge theorems | `propext`, `Classical.choice`, `Quot.sound` | `Target978.log` |
| `pp.all` text of 7 definitions and the theorem type against OpenAI's challenge file | 8 of 8 identical | `SolutionProbe.log`, `ChallengeProbe.log` |
| `leanchecker`, one module at a time (not `--fresh`: Mathlib is trusted) | 63 of 63 pass | `leanchecker.log` |
| Text search for `sorry`, `axiom`, `native_decide`, `unsafe`, `implemented_by`, macros and similar | none | `source-scan.log` |
| Negative controls | a planted `sorry` shows `sorryAx`; our proof term is not accepted for exponent k−3 | `NegativeControls.log` |

## 3. The bridge (`evidence/Target978.lean`)

The two statements are copied verbatim from Formal Conjectures, commit
`5f2098d5aa4410777edbbc2d49b5b8671eec7835`; the definition `Powerfree` is theirs with its section variables written inline. They are checked under Lean 4.34.1, not compiled inside that repository,
which uses a later Lean.

1. *Primes suffice.* If x^k ∣ a with x not a unit, a prime p ∣ x gives p^k ∣ a. So OpenAI's prime version of
   power-freeness implies `Powerfree`.
2. *Local condition.* If p^k ∤ f(n), then p^k ∤ f(n mod p^k), so fewer than p^k residues are roots mod p^k.
3. *Density gives infinitude.* A finite set would keep the count bounded, against c·X + o(X) with c > 0.
4. *Gauss's lemma* passes from irreducible over ℤ to irreducible over ℚ. This gives part (ii).
5. *Part (iii).* x⁴ + 2 is irreducible by Eisenstein at 2. At p = 2 take n = 1 (the value 3); at odd p take n = 0
   (the value 2). It does not follow from (ii), because 4 is a power of 2; it follows from the common core, which does
   not need that hypothesis.

## 4. How to repeat it

Fetch the 63 files at the commit above, compare them with `sources.sha256`, compile them in import order with
`lean -DautoImplicit=false` against Mathlib `d13f23b7`, then compile `Target978`, `SolutionProbe`, `ChallengeProbe`
and `NegativeControls` in `evidence/`. `NegativeControls.lean` must fail with exactly one type mismatch, and
`ChallengeProbe.lean` gives one `sorry` warning because it is OpenAI's challenge file. `fc-978.lean` and
`fc-Powerfree.lean` are reference copies from Formal Conjectures (Apache-2.0) and are not meant to be compiled here.

## 5. Limits and credit

- The mathematics of (ii) and (iii) is OpenAI's; (i) is Hooley's.
- Not first. Earlier replays: `carlostoledo1891/cert-machine` (10 October 2026), `nealmcb/openai-math-lean-tooling`
  (11 October) and [erdosproblemaday.com](https://erdosproblemaday.com/day/978-openai-squarefree-quartics-refereed)
  (22 October). The last one also ran `leanchecker --fresh`, matched the same definitions under `pp.all`, and proved
  `parts.ii`, `parts.iii`, `variants.sub_two` and a density form. That is more than we do. Ours adds a repeat on
  another machine and a separately written bridge for `parts.ii` and `parts.iii`.
- `parts.i`, Hooley's density result, is not proved in Lean there or here.
- We checked the Lean, not the paper. AI agents reviewed the bridge; no human mathematician did.
