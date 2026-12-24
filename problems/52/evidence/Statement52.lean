import Mathlib

/-! The statement of Formal Conjectures' `Erdos52.erdos_52`, commit 5f2098d5, copied verbatim as a
proposition in a file that imports only Mathlib, before the proof is loaded. -/

open scoped Pointwise

namespace FC52

def Statement : Prop :=
  ∀ (ε : ℝ), 0 < ε → ε < 1 → ∃ (C : ℝ), 0 < C ∧ ∀ (A : Finset ℤ),
    (max (A + A).card (A * A).card : ℝ) ≥ C * (A.card : ℝ) ^ (2 - ε)

/-- The same bound with every operation spelled out on sets of integers. -/
def Elementary : Prop :=
  ∀ ε : ℝ, 0 < ε → ε < 1 → ∃ C : ℝ, 0 < C ∧ ∀ A : Finset ℤ,
    C * Real.rpow (A.card : ℝ) (2 - ε) ≤ (Set.ncard {z : ℤ | ∃ a ∈ A, ∃ b ∈ A, z = Int.add a b} : ℝ) ∨
    C * Real.rpow (A.card : ℝ) (2 - ε) ≤ (Set.ncard {z : ℤ | ∃ a ∈ A, ∃ b ∈ A, z = Int.mul a b} : ℝ)

theorem elementary_of_statement (h : Statement) : Elementary := by
  intro ε h0 h1
  obtain ⟨C, hC, H⟩ := h ε h0 h1
  refine ⟨C, hC, fun A => ?_⟩
  have hs : {z : ℤ | ∃ a ∈ A, ∃ b ∈ A, z = Int.add a b} = ((A + A : Finset ℤ) : Set ℤ) := by
    ext z; simp only [Set.mem_setOf_eq, Finset.mem_coe, Finset.mem_add]
    exact ⟨fun ⟨a, ha, b, hb, e⟩ => ⟨a, ha, b, hb, e.symm⟩, fun ⟨a, ha, b, hb, e⟩ => ⟨a, ha, b, hb, e.symm⟩⟩
  have hm : {z : ℤ | ∃ a ∈ A, ∃ b ∈ A, z = Int.mul a b} = ((A * A : Finset ℤ) : Set ℤ) := by
    ext z; simp only [Set.mem_setOf_eq, Finset.mem_coe, Finset.mem_mul]
    exact ⟨fun ⟨a, ha, b, hb, e⟩ => ⟨a, ha, b, hb, e.symm⟩, fun ⟨a, ha, b, hb, e⟩ => ⟨a, ha, b, hb, e.symm⟩⟩
  rw [hs, hm, Set.ncard_coe_finset, Set.ncard_coe_finset]
  exact le_max_iff.mp (H A)

end FC52
