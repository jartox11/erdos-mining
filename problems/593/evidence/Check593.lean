import Erdos593.FCAdapter
/-! Statement restated independently of the adapter's own theorem header, plus axioms. -/
open Cardinal Set SimpleGraph

example : {p : Σ n : ℕ, UniformHypergraph (Fin n) 3 | p.2.IsObligatory} =
    {p : (n : ℕ) × UniformHypergraph (Fin n) 3 |
      p.2.edgeSet.Pairwise (fun e f ↦ (e ∩ f).Subsingleton) ∧
      (∀ e : p.2.edgeSet, ∃ x ∈ (e : Set (Fin p.1)),
        (FCErdos593.leviGraph p.2).IsBridge s(.inl x, .inr e)) ∧
      ∀ (z : Fin p.1 ⊕ p.2.edgeSet) (c : (FCErdos593.leviGraph p.2).Walk z z),
        c.IsCycle → 4 ∣ c.length} := FCErdos593.erdos_593

#check @FCErdos593.erdos_593
#print axioms FCErdos593.erdos_593
#print axioms Erdos593.TripleSystem.isObligatory_iff_isolatedReduction_intrinsic
theorem planted : (1 : ℕ) = 2 := by sorry
#print axioms planted
