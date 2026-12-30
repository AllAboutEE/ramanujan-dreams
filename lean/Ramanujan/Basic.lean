import Mathlib

/-! The few definitions that translated claims need beyond Mathlib. -/

open Filter Topology

namespace Ramanujan

/-- Catalan's constant, 1 - 1/9 + 1/25 - ... -/
noncomputable def catalan : ℝ := ∑' n : ℕ, (-1 : ℝ) ^ n / (2 * (n : ℝ) + 1) ^ 2

/-- `tail a b d k` is `a k / (b k + a (k+1) / (b (k+1) + ...))`, stopped after `d` levels. -/
noncomputable def tail (a b : ℕ → ℝ) : ℕ → ℕ → ℝ
  | 0, _ => 0
  | d + 1, k => a k / (b k + tail a b d (k + 1))

/-- The finite steps settle on a limit, and from some step on none of them divides by zero. -/
def FractionConverges (a b : ℕ → ℝ) : Prop :=
  (∀ᶠ N in atTop, ∀ d k : ℕ, 1 ≤ k → d + k = N → b k + tail a b d (k + 1) ≠ 0) ∧
    ∃ L : ℝ, Tendsto (fun N => tail a b N 1) atTop (𝓝 L)

/-- The value of `a 1 / (b 1 + a 2 / (b 2 + ...))`. -/
noncomputable def fraction (a b : ℕ → ℝ) : ℝ :=
  limUnder atTop (fun N => tail a b N 1)

end Ramanujan
