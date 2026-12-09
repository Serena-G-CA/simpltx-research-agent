-- Small core Lean 4 proof seeds. These are not formalizations of the entire theorem catalog.
theorem simpltx_union_indicator (a b : Prop) (h : a ∨ b) : b ∨ a := by
  cases h with
  | inl ha => exact Or.inr ha
  | inr hb => exact Or.inl hb

theorem simpltx_transitive_bound (a b c : Nat) (hab : a ≤ b) (hbc : b ≤ c) : a ≤ c :=
  Nat.le_trans hab hbc

theorem simpltx_sum_comm (a b : Nat) : a + b = b + a :=
  Nat.add_comm a b

#print axioms simpltx_union_indicator
#print axioms simpltx_transitive_bound
#print axioms simpltx_sum_comm
