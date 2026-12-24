import Erdos593.FCAdapter
/-!
# The remaining Formal Conjectures statements for Erdős Problem 593

`FormalConjectures/ErdosProblems/593.lean` (commit 5f2098d5) leaves three further statements with
`sorry`. They are derived here from S. Petkov's theorems
`isObligatory_iff_constructible_isolatedReduction` and `FCErdos593.erdos_593`.
The three statements and `commonPair` are copied verbatim.
-/
open Cardinal Set SimpleGraph Erdos593 Erdos593.FCAdapter

namespace Variants593

universe u v w x

/-- Proper 2-colourings pull back along embeddings. -/
theorem isTwoColorable_of_embedding {V : Type u} {E : Type v} {W : Type w} {D : Type x}
    {F : TripleSystem V E} {H : TripleSystem W D} (f : F.Embedding H) (h : H.IsTwoColorable) :
    F.IsTwoColorable := by
  obtain ⟨c, hc⟩ := h
  refine ⟨fun x => c (f.vertex x), fun e => ?_⟩
  obtain ⟨x, hx, y, hy, hxy⟩ := hc (f.edge e)
  have hm := f.map_edge e
  have hx' : x ∈ f.vertex '' F.edgeSet e := by rw [hm]; exact hx
  have hy' : y ∈ f.vertex '' F.edgeSet e := by rw [hm]; exact hy
  obtain ⟨a, ha, rfl⟩ := hx'
  obtain ⟨b, hb, rfl⟩ := hy'
  exact ⟨a, ha, b, hb, hxy⟩

/-- Every system in the constructive class has Property B. -/
theorem isTwoColorable_of_constructible {V E : Type u} {F : TripleSystem V E}
    (hF : TripleSystem.Constructible F) : F.IsTwoColorable := by
  induction hF with
  | ofEdgeless V => exact ⟨fun _ => 0, fun e => nomatch e.down⟩
  | ofExpansion G hG =>
    obtain ⟨c⟩ := hG
    refine ⟨Sum.elim c (fun _ => 0), ?_⟩
    rintro ⟨e, he⟩
    induction e using Sym2.ind with
    | _ a b =>
      exact ⟨.inl a, Sym2.mem_mk_left a b, .inl b, Sym2.mem_mk_right a b, c.valid he⟩
  | disjointUnion _ _ h₀ h₁ =>
    obtain ⟨c, hc⟩ := h₀
    obtain ⟨d, hd⟩ := h₁
    refine ⟨Sum.elim c d, ?_⟩
    rintro (e | e)
    · obtain ⟨x, hx, y, hy, h⟩ := hc e
      exact ⟨.inl x, hx, .inl y, hy, h⟩
    · obtain ⟨x, hx, y, hy, h⟩ := hd e
      exact ⟨.inr x, hx, .inr y, hy, h⟩
  | @amalgam V₀ E₀ V₁ E₁ F₀ F₁ _ _ r₀ r₁ h₀ h₁ =>
    obtain ⟨c, hc⟩ := h₀
    obtain ⟨d, hd⟩ := h₁
    -- Rename the colours of the second factor so that they agree at the root.
    let σ := Equiv.swap (d r₁) (c r₀)
    have hroot : c r₀ = σ (d r₁) := (Equiv.swap_apply_left _ _).symm
    refine ⟨TripleSystem.OnePointAmalgamation.lift r₀ r₁ c (fun y => σ (d y)) hroot, ?_⟩
    rintro (e | e)
    · obtain ⟨x, hx, y, hy, h⟩ := hc e
      exact ⟨_, (TripleSystem.OnePointAmalgamation.inc_left_left_iff F₀ F₁ r₀ r₁ x e).mpr hx,
        _, (TripleSystem.OnePointAmalgamation.inc_left_left_iff F₀ F₁ r₀ r₁ y e).mpr hy, h⟩
    · obtain ⟨x, hx, y, hy, h⟩ := hd e
      exact ⟨_, (TripleSystem.OnePointAmalgamation.inc_right_right_iff F₀ F₁ r₀ r₁ x e).mpr hx,
        _, (TripleSystem.OnePointAmalgamation.inc_right_right_iff F₀ F₁ r₀ r₁ y e).mpr hy,
        fun h' => h (σ.injective h')⟩
  | ofIso _ f h => exact isTwoColorable_of_embedding f.symm.toEmbedding h

/-- Isolated points may be coloured arbitrarily. -/
theorem isTwoColorable_of_isolatedReduction {V : Type u} {E : Type v} {F : TripleSystem V E}
    (h : F.isolatedReduction.IsTwoColorable) : F.IsTwoColorable := by
  classical
  obtain ⟨c, hc⟩ := h
  refine ⟨fun x => if hx : ¬F.IsIsolated x then c ⟨x, hx⟩ else 0, fun e => ?_⟩
  obtain ⟨x, hx, y, hy, hxy⟩ := hc e
  refine ⟨x.1, hx, y.1, hy, ?_⟩
  simpa only [dite_eq_left x.2, dite_eq_left y.2] using hxy

end Variants593

namespace FCErdos593

/- ### Verbatim Formal Conjectures statements -/

theorem erdos_593.variants.obligatory_implies_two_colorable :
    ∀ (W : Type) [Fintype W] (F : UniformHypergraph W 3),
      F.IsObligatory → F.IsNColorable 2 := by
  intro W _ F hF
  have : Fintype F.edgeSet := Fintype.ofFinite _
  have h := (TripleSystem.isObligatory_iff_constructible_isolatedReduction _).mp
    ((isObligatory_iff F).mp hF)
  obtain ⟨c, hc⟩ := Variants593.isTwoColorable_of_isolatedReduction
    (Variants593.isTwoColorable_of_constructible h)
  exact ⟨c, (isProperColoring_toTriple F c).mp hc⟩

/-- The 3-uniform hypergraph on four vertices consisting of two triples sharing a pair,
$\{0,1,2\}$ and $\{0,1,3\}$. -/
def commonPair : UniformHypergraph (Fin 4) 3 :=
  UniformHypergraph.ofFinset {{0, 1, 2}, {0, 1, 3}} (by unfold Finset.IsUniform; decide)

theorem erdos_593.variants.commonPair_isTwoColorable : commonPair.IsNColorable 2 :=
  ⟨fun i => if i.val < 2 then 0 else 1, by
    exact (UniformHypergraph.isProperColoring_ofFinset_iff
      ({{0, 1, 2}, {0, 1, 3}} : Finset (Finset (Fin 4)))
      (by unfold Finset.IsUniform; decide) _).mpr (by unfold Finset.IsProperHypergraphColoring; decide)⟩

theorem erdos_593.variants.common_pair_not_obligatory : ¬ commonPair.IsObligatory := by
  intro h
  have hmem : (⟨4, commonPair⟩ : (n : ℕ) × UniformHypergraph (Fin n) 3) ∈ erdos_593.answer := by
    rw [← erdos_593]; exact h
  have h₁ : (({0, 1, 2} : Finset (Fin 4)) : Set (Fin 4)) ∈ commonPair.edgeSet :=
    UniformHypergraph.mem_edgeSet_ofFinset.mpr (by decide)
  have h₂ : (({0, 1, 3} : Finset (Fin 4)) : Set (Fin 4)) ∈ commonPair.edgeSet :=
    UniformHypergraph.mem_edgeSet_ofFinset.mpr (by decide)
  have hne : (({0, 1, 2} : Finset (Fin 4)) : Set (Fin 4)) ≠ (({0, 1, 3} : Finset (Fin 4)) : Set (Fin 4)) :=
    fun h => absurd (Finset.coe_injective h) (by decide)
  have h01 : (0 : Fin 4) = 1 := hmem.1 h₁ h₂ hne (by simp) (by simp)
  exact absurd h01 (by decide)

theorem erdos_593.variants.two_colorable_implies_obligatory :
    ¬ ∀ (W : Type) [Fintype W] (F : UniformHypergraph W 3),
      F.IsNColorable 2 → F.IsObligatory := fun h =>
  erdos_593.variants.common_pair_not_obligatory
    (h (Fin 4) commonPair erdos_593.variants.commonPair_isTwoColorable)

end FCErdos593

#print axioms FCErdos593.erdos_593.variants.obligatory_implies_two_colorable
#print axioms FCErdos593.erdos_593.variants.common_pair_not_obligatory
#print axioms FCErdos593.erdos_593.variants.two_colorable_implies_obligatory
