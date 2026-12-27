import OAI.Combinatorics.Progressions.Results.Conclusions

/-- Verbatim from Formal Conjectures (`FormalConjecturesForMathlib/Combinatorics/AP/Basic.lean`). -/
def Set.IsAPOfLengthWith {α : Type*} [AddCommMonoid α] (s : Set α) (l : ℕ∞) (a d : α) : Prop :=
  ENat.card s = l ∧ s = {a + n • d | (n : ℕ) (_ : n < l)}

/-- Verbatim from Formal Conjectures (`FormalConjecturesForMathlib/Combinatorics/AP/Basic.lean`). -/
def Set.IsAPOfLength {α : Type*} [AddCommMonoid α] (s : Set α) (l : ℕ∞) : Prop :=
  ∃ a d : α, s.IsAPOfLengthWith l a d

namespace Erdos3

/-- A progression in OpenAI's sense gives one in the sense of Formal Conjectures. -/
theorem exists_isAPOfLength {A : Set ℕ} {k : ℕ} (h : OAI.Erdos3.HasAP A k) :
    ∃ S ⊆ A, S.IsAPOfLength k := by
  obtain ⟨a, d, hd, hA⟩ := h
  have hinj : Function.Injective fun i : ℕ => a + i * d := by
    intro i j hij
    exact Nat.eq_of_mul_eq_mul_right hd (Nat.add_left_cancel hij)
  refine ⟨(fun i : ℕ => a + i * d) '' (Finset.range k : Set ℕ), ?_, a, d, ?_, ?_⟩
  · rintro _ ⟨i, hi, rfl⟩
    exact hA i (by simpa using hi)
  · change Set.encard _ = _
    rw [hinj.encard_image, Set.encard_coe_eq_coe_finsetCard, Finset.card_range]
  · ext x
    simp [eq_comm]

/-- The two ways of writing the reciprocal sum over `A` have the same summability. -/
theorem summable_reciprocalTerm_iff (A : Set ℕ) :
    Summable (OAI.Erdos3.reciprocalTerm A) ↔ Summable fun a : A ↦ 1 / (a : ℝ) := by
  classical
  have h : OAI.Erdos3.reciprocalTerm A = A.indicator fun n : ℕ => (1 : ℝ) / (n : ℝ) := by
    funext n
    simp [OAI.Erdos3.reciprocalTerm, Set.indicator_apply]
  rw [h]
  exact (summable_subtype_iff_indicator (f := fun n : ℕ => (1 : ℝ) / (n : ℝ)) (s := A)).symm

/-- Formal Conjectures, `erdos_3`, statement verbatim. -/
theorem erdos_3 : ∀ A : Set ℕ,
    (¬ Summable fun a : A ↦ 1 / (a : ℝ)) →
    ∃ᶠ (k : ℕ) in Filter.atTop, ∃ S ⊆ A, S.IsAPOfLength k := by
  intro A hA
  refine (Filter.Eventually.of_forall fun k => ?_).frequently
  exact exists_isAPOfLength (OAI.Erdos3.manuscriptReciprocalProgressionTheorem A
    (fun h => hA ((summable_reciprocalTerm_iff A).1 h)) k)

end Erdos3

#print axioms OAI.Erdos3.manuscriptReciprocalProgressionTheorem
#print axioms Erdos3.erdos_3
