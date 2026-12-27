# Erdős #3: independent rebuild of OpenAI's Lean proof of the reciprocal-sum statement

**The theorem and its Lean proof are OpenAI's** (`openai/math`, family "Quasipolynomial Bounds for Arithmetic
Progressions", 2026). Ours: a rebuild on our own machine, a Lean bridge to the Formal Conjectures statement, and checks.
No new mathematics, no priority and no prize are claimed.

## 1. Statement

If A ⊂ ℕ has Σ_{a∈A} 1/a = ∞, then A contains arithmetic progressions of every finite length.

OpenAI's theorem is `OAI.Erdos3.manuscriptReciprocalProgressionTheorem`: for every A ⊆ ℕ whose reciprocal sum is not
summable and every k there are a and d > 0 with a, a+d, …, a+(k−1)d in A.

## 2. Earlier replays

erdosproblemaday.com already rebuilt this same proof and reported it on its
[page for #3](https://erdosproblemaday.com/problem/3) (October 2026). It reports `--trust=0`, a sorry control and
`leanchecker --fresh` over the whole import closure, which goes further than ours. On 26 December 2026
Javi Lopez's [submission](https://erdosproblemaday.com/submission/bvfzdb) also rebuilt it, with public CI, a fresh replay of all
imports, a bridge to Formal Conjectures and a small extra theorem. We saw it after our checks and before sending this.
Ours is one more repeat, on another machine, with a separately written bridge.

## 3. Checks

| Check | Result | File in `evidence/` |
|---|---|---|
| Import closure of `Results/Conclusions.lean` at commit `adc7f124` | 4,136 modules, 1,021,060 lines, only Mathlib outside it | `sources.sha256` |
| Hashes against a fresh git fetch of that commit | 4,136 of 4,136 match | `source-scan.log` |
| Build, Lean 4.34.1, Mathlib `d13f23b7` | 4,136 of 4,136, no errors, 12,355 s | `build.log`, `build.py`, `ENVIRONMENT.txt` |
| Axioms of OpenAI's theorem and of the bridge theorem | `propext`, `Classical.choice`, `Quot.sound` | `Target3.log` |
| Formal Conjectures statement `erdos_3`, copied verbatim, derived from OpenAI's theorem | accepted | `Target3.lean`, `fc-3.lean`, `fc-AP-Basic.lean` |
| Kernel replay with `leanchecker`'s own function, module by module (Mathlib trusted) | 4,136 of 4,136 accepted, in two parts: a power cut stopped the run after 2,308 and it was resumed two days later | `Replay3.lean`, `run_replay3.sh`, `replay.log` |
| Text search for `sorry`, `axiom`, `native_decide`, `unsafe`, `implemented_by`, macros and similar | none | `source-scan.log` |
| Controls | a planted `sorry` shows `sorryAx`; the proof is rejected for the statement without the divergence hypothesis | `NegativeControls3.lean`, `.log` |

## 4. The bridge (`evidence/Target3.lean`)

1. A progression in OpenAI's sense (start a, difference d > 0, k terms in A) is a subset S ⊆ A with `S.IsAPOfLength k`;
   since d > 0 the k terms are distinct, so S has exactly k elements.
2. OpenAI sums 1/n over all n with value 0 off A; Formal Conjectures sums over the subtype A. The two are summable together.
3. Formal Conjectures asks for infinitely many k ("frequently"); OpenAI's theorem gives every k.

## 5. Limits

- We checked the Lean, not the paper. The paper's quasipolynomial Theorem 1.1 is not what this Lean proves, and we did not check it.
- Mathlib's compiled files come from its official cache and were trusted.
- The statement is checked under Lean 4.34.1 in a separate file, not inside the Formal Conjectures repository.
- There is no public CI run: the build log comes from our machine.
- No human mathematician reviewed this package.

## 6. How to repeat it

`python3 build.py OAI.Combinatorics.Progressions.Results.Conclusions adc7f1241b42e322a6451854ab7e4b4c146bf78a <jobs>`,
next to a folder `ws` with Mathlib at the commit above, downloads and compiles the modules into `out/`. Then run `lean` on `Target3.lean` and
`NegativeControls3.lean` (which must fail with one type mismatch), and `run_replay3.sh` (its paths are those of our machine).
