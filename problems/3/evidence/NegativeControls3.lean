import OAI.Combinatorics.Progressions.Results.Conclusions

-- Control 1: a planted sorry must show up as sorryAx.
theorem planted : OAI.Erdos3.ReciprocalProgressionTheorem := by sorry
#print axioms planted

-- Control 2 (must fail): the same proof term does not prove the statement without the divergence hypothesis.
theorem control_no_hypothesis : ∀ A : Set ℕ, ∀ k : ℕ, OAI.Erdos3.HasAP A k :=
  OAI.Erdos3.manuscriptReciprocalProgressionTheorem
