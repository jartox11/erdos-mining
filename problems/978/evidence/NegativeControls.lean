import OAI.NumberTheory.PowerFree.Main

open Polynomial Set Filter Asymptotics OAI.QuarticPowerFree
open scoped Topology

/-- Verbatim from Formal Conjectures (`FormalConjecturesForMathlib/Algebra/Powerfree.lean`). -/
def Powerfree {M : Type*} [Monoid M] (k : ℕ) (m : M) : Prop :=
  ∀ ⦃x : M⦄, x ^ k ∣ m → IsUnit x

namespace Erdos978

/-- Prime-power-freeness (OpenAI) gives power-freeness (Formal Conjectures) over `ℤ`. -/
theorem powerfree_of_powerFree {k : ℕ} {a : ℤ} (h : PowerFree k a) : Powerfree k a := by
  intro x hx
  by_contra hu
  have h1 : x.natAbs ≠ 1 := fun e => hu (Int.isUnit_iff_natAbs_eq.2 e)
  obtain ⟨p, hp, hpx⟩ := Nat.exists_prime_and_dvd h1
  exact h p hp ((pow_dvd_pow_of_dvd (Int.natCast_dvd.2 hpx) k).trans hx)

/-- A value not divisible by `p ^ k` gives a residue class missed by `rho`. -/
theorem locallyAdmissible_of {f : ℤ[X]} {k : ℕ}
    (h : ∀ p : ℕ, p.Prime → ∃ n : ℕ, ¬ (p : ℤ) ^ k ∣ f.eval (n : ℤ)) :
    LocallyAdmissible f k := by
  intro p hp
  obtain ⟨n, hn⟩ := h p hp
  have hq : 0 < p ^ k := pow_pos hp.pos k
  have hlt : ((Finset.range (p ^ k)).filter
      fun a : ℕ => ((p ^ k : ℕ) : ℤ) ∣ f.eval (a : ℤ)).card < (Finset.range (p ^ k)).card := by
    apply Finset.card_lt_card
    refine Finset.filter_ssubset.2 ⟨n % p ^ k, Finset.mem_range.2 (Nat.mod_lt _ hq), ?_⟩
    intro hd
    apply hn
    have hsub : ((p ^ k : ℕ) : ℤ) ∣ f.eval (n : ℤ) - f.eval ((n % p ^ k : ℕ) : ℤ) := by
      refine dvd_trans ?_ (Polynomial.sub_dvd_eval_sub (n : ℤ) ((n % p ^ k : ℕ) : ℤ) f)
      refine ⟨((n / p ^ k : ℕ) : ℤ), ?_⟩
      have := Nat.div_add_mod n (p ^ k)
      have h2 : (n : ℤ) = ((p ^ k : ℕ) : ℤ) * ((n / p ^ k : ℕ) : ℤ) + ((n % p ^ k : ℕ) : ℤ) := by
        exact_mod_cast this.symm
      linarith
    have := (dvd_sub_left hd).1 (by simpa using hsub)
    simpa using this
  simpa [rho] using hlt

/-- Positive density forces infinitely many good `n`. -/
theorem infinite_of_density {f : ℤ[X]} {k : ℕ} (h : DensityStatement f k) :
    {n : ℕ | PowerFree k (f.eval (n : ℤ))}.Infinite := by
  classical
  obtain ⟨-, hpos, ho⟩ := h
  intro hfin
  set c := densityConstant f k
  have hb : ∀ X : ℝ, (count f k X : ℝ) ≤ hfin.toFinset.card := by
    intro X
    unfold count
    exact_mod_cast Finset.card_le_card (by
      intro n hn
      simpa using (Finset.mem_filter.1 hn).2)
  have h1 := ho.bound (half_pos hpos)
  obtain ⟨X, hX, hX1, hX2⟩ := (h1.and ((eventually_gt_atTop (0 : ℝ)).and
    (eventually_gt_atTop (2 * (hfin.toFinset.card : ℝ) / c)))).exists
  rw [Real.norm_eq_abs, Real.norm_eq_abs, abs_of_pos hX1] at hX
  have h3 := (abs_le.1 hX).1
  have h4 := hb X
  rw [div_lt_iff₀ hpos] at hX2
  nlinarith

theorem infinite_core {f : ℤ[X]} (hi : Irreducible f) (hd : 3 < f.natDegree)
    (hp : ∀ p : ℕ, p.Prime → ∃ n : ℕ, ¬ (p : ℤ) ^ (f.natDegree - 2) ∣ f.eval (n : ℤ)) :
    {n : ℕ | Powerfree (f.natDegree - 2) (f.eval (n : ℤ))}.Infinite := by
  have hprim : f.IsPrimitive := hi.isPrimitive (by omega)
  have hirr : Irreducible (f.map (Int.castRingHom ℚ)) :=
    (Polynomial.IsPrimitive.Int.irreducible_iff_irreducible_map_cast hprim).1 hi
  exact (infinite_of_density (allDegrees f hirr (by omega) (locallyAdmissible_of hp))).mono
    fun n hn => powerfree_of_powerFree hn

/-- Formal Conjectures, `erdos_978.parts.ii`, statement verbatim. -/
theorem erdos_978.parts.ii :
    ∀ {f : ℤ[X]}, Irreducible f → f.natDegree > 3 →
    (¬ ∃ l : ℕ, f.natDegree = 2 ^ l) → 0 < f.leadingCoeff →
    (∀ (p : ℕ), p.Prime → ∃ n : ℕ, ¬ (p : ℤ) ^ (f.natDegree - 2) ∣ f.eval (n : ℤ)) →
    {n : ℕ | Powerfree (f.natDegree - 2) (f.eval (n : ℤ))}.Infinite := by
  intro f hi hd _ _ hp
  exact infinite_core hi hd hp

/-- Formal Conjectures, `erdos_978.parts.iii`, statement verbatim. -/
theorem erdos_978.parts.iii : {n : ℕ | Squarefree (n ^ 4 + 2)}.Infinite := by
  have hdeg : (X ^ 4 + C 2 : ℤ[X]).natDegree = 4 := natDegree_X_pow_add_C
  have hmon : (X ^ 4 + C 2 : ℤ[X]).Monic := monic_X_pow_add_C 2 (by norm_num)
  have hirr : Irreducible (X ^ 4 + C 2 : ℤ[X]) := by
    have hP : (Ideal.span {(2 : ℤ)}).IsPrime :=
      (Ideal.span_singleton_prime (by norm_num)).2 Int.prime_two
    refine Polynomial.irreducible_of_eisenstein_criterion hP ?_ ?_ ?_ ?_ hmon.isPrimitive
    · rw [hmon.leadingCoeff, Ideal.mem_span_singleton]; norm_num
    · intro n hn
      have hn4 : n < 4 := by
        have := hn; rw [degree_eq_natDegree hmon.ne_zero, hdeg] at this; exact_mod_cast this
      rw [Ideal.mem_span_singleton]
      interval_cases n <;> simp [coeff_X_pow]
    · rw [degree_eq_natDegree hmon.ne_zero, hdeg]; norm_num
    · rw [Ideal.span_singleton_pow, Ideal.mem_span_singleton]
      simp [coeff_X_pow]
  have h := infinite_core hirr (by rw [hdeg]; norm_num) (by
    intro p hp
    rw [hdeg]
    by_cases h2 : p = 2
    · subst h2; exact ⟨1, by norm_num⟩
    · refine ⟨0, ?_⟩
      intro hd
      have h3 : (p : ℤ) ^ 2 ∣ 2 := by simpa using hd
      have h4 : p ^ 2 ∣ 2 := by exact_mod_cast h3
      have h5 := Nat.le_of_dvd (by norm_num) h4
      have := hp.two_le
      nlinarith)
  rw [hdeg] at h
  refine h.mono fun n hn => ?_
  have hn' : Powerfree 2 ((n : ℤ) ^ 4 + 2) := by simpa using hn
  intro x hx
  have h1 : ((x : ℤ)) ^ 2 ∣ (n : ℤ) ^ 4 + 2 := by
    have : ((x * x : ℕ) : ℤ) ∣ ((n ^ 4 + 2 : ℕ) : ℤ) := Int.natCast_dvd_natCast.2 hx
    simpa [sq] using this
  exact Int.ofNat_isUnit.1 (hn' h1)

end Erdos978

theorem planted : {n : ℕ | Squarefree (n ^ 4 + 2)}.Infinite := by sorry
#print axioms planted
/-- error: must not typecheck: exponent `natDegree - 3` is not what is proved -/
example {f : ℤ[X]} (hi : Irreducible f) (hd : 3 < f.natDegree)
    (hp : ∀ p : ℕ, p.Prime → ∃ n : ℕ, ¬ (p : ℤ) ^ (f.natDegree - 2) ∣ f.eval (n : ℤ)) :
    {n : ℕ | Powerfree (f.natDegree - 3) (f.eval (n : ℤ))}.Infinite :=
  Erdos978.infinite_core hi hd hp
