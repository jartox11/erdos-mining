# Erdős #52 (integers): rebuild and full kernel replay of a public Lean proof

**The proof is not ours.** It is `jxzd123452/erdos-52-lean`, release v11, which rests on 585 Lean modules by OpenAI.
Ours: a rebuild of that release on our own machine, a full kernel replay, and a check against the Formal Conjectures
statement written in a file that imports only Mathlib. We claim no new mathematics, no priority and no prize.

## 1. Statement

For every real ε with 0 < ε < 1 there is C > 0 such that every finite A ⊂ ℤ satisfies
max(|A+A|, |A·A|) ≥ C·|A|^(2−ε).

This is `Erdos52.erdos_52` in Formal Conjectures (commit `5f2098d5`), word for word. The range ε < 1 loses nothing for
non-empty A. Only integers are covered: the version for real numbers is false (Bloom, Sawin, Schildkraut, Zhelezov,
arXiv 2605.28781).

## 2. Checks

| Check | Result | File in `evidence/` |
|---|---|---|
| Build of v11 (commit `67a22bf6`), Lean 4.34.1, Mathlib `d13f23b7` | 617 of 617 modules, no errors | `build.log`, `ENVIRONMENT.txt` |
| The 585 OpenAI modules against `openai/math` at `0a7d702b` | all git blobs identical | `oai-blobs.txt` |
| Axioms of `Erdos52.erdos_52` and of our two targets | `propext`, `Classical.choice`, `Quot.sound` | `Target52.log`, `axioms.log` |
| Formal Conjectures statement, fixed in a Mathlib-only file | the proof is accepted | `Statement52.lean`, `Target52.lean` |
| The same bound with {a+b} and {ab} written with `Int.add`, `Int.mul` | proved | `Statement52.lean`, `Target52.lean` |
| `leanchecker --fresh Answer`, Mathlib included | passes (exit 0, 987 s) | `leanchecker-fresh.log` |
| Negative controls | a planted `sorry` shows `sorryAx`; exponent 2 and real sets are rejected | `NegativeControls52.log` |
| Source reading for `sorry`, `axiom`, `native_decide`, `unsafe`, `implemented_by`, `extern` and code that edits the environment | none; one custom tactic, OpenAI's `diag_bound`, whose output the kernel checks | sources at the commits above |

`NegativeControls52.lean` must fail with exactly two type mismatches.

## 3. What was already public

- Alpöge, an anonymous collaborator and Claude: a stronger number-field statement (7 December 2026), proofs released
  12 December.
- Rohit Kumar Jha: preprint and Lean proof of the integer theorem, a few hours before v11 (14 December).
- The Lean 4.35 port of the proof we rebuilt (commit `82bf06a5`) is registered as PALOMAR-2026-12-18-000108, checked
  there with two kernels, and was rebuilt and replayed by Plasma AI on 22 December.
- `teorth/erdosproblems` lists #52 as "open (Lean)": machine-checked, not yet digested by human readers.

Our run is a separate one, on the original v11 commit. We found no other third-party rebuild of v11.

## 4. Credit

- **jxzd123452**: author of the proof and of its Lean development, made with OpenAI Codex and an earlier Antigravity
  workspace, as the repository states.
- **OpenAI**: the 585 `OAI` modules.
- **D. Goel** (hexagonmath.org/2612.01634): proof ideas the author says were adapted.
- **P. Erdős and E. Szemerédi**: the problem.

## 5. Limits

- We checked the Lean, not the mathematics on paper. We have not reviewed the argument itself, and we know of no
  review of it by a human mathematician.
- The kernel replay uses Lean's own kernel, so it would not detect a bug in that kernel.
- v11 has no licence file for the author's own modules, so we link to them and copy none of them here.
