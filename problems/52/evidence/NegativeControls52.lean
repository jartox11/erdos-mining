import Statement52
import Answer

/-! Expected: `planted` depends on sorryAx, and the two examples below fail. -/

theorem planted : FC52.Statement := by sorry
#print axioms planted

-- Exponent 2 instead of 2 - ε: the proof must not be accepted.
example : ∀ (ε : ℝ), 0 < ε → ε < 1 → ∃ (C : ℝ), 0 < C ∧ ∀ (A : Finset ℤ),
    open scoped Pointwise in
    (max (A + A).card (A * A).card : ℝ) ≥ C * (A.card : ℝ) ^ (2 : ℝ) := Erdos52.erdos_52

-- Real sets instead of integer sets: the proof must not be accepted.
example : ∀ (ε : ℝ), 0 < ε → ε < 1 → ∃ (C : ℝ), 0 < C ∧ ∀ (A : Finset ℝ),
    open scoped Pointwise Classical in
    (max (A + A).card (A * A).card : ℝ) ≥ C * (A.card : ℝ) ^ (2 - ε) := Erdos52.erdos_52
