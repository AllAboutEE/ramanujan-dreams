import Ramanujan.Basic

open Filter Finset
open scoped Topology BigOperators

namespace Helpers_1912_03_01_1

theorem cat_const (f : ℝ → ℝ) (a b : ℝ) (hab : a < b) (hc : ContinuousOn f (Set.Icc a b))
    (hd : ∀ x ∈ Set.Ioo a b, HasDerivAt f 0 x) : f b = f a := by
  obtain ⟨c, hc', h⟩ := exists_hasDerivAt_eq_slope f (fun _ => 0) hab hc hd
  have hne : b - a ≠ 0 := sub_ne_zero.mpr hab.ne'
  have h2 : (f b - f a) / (b - a) = 0 := h.symm
  rcases div_eq_zero_iff.mp h2 with h1 | h1
  · linarith
  · exact absurd h1 hne

theorem cat_mvt (f f' : ℝ → ℝ) (θ K : ℝ) (h0 : 0 ≤ θ) (hd : ∀ x, HasDerivAt f (f' x) x)
    (hb : ∀ x ∈ Set.Icc (0:ℝ) θ, ‖f' x - 1‖ ≤ K) (hf : f 0 = 0) : ‖f θ - θ‖ ≤ K * θ := by
  rcases eq_or_lt_of_le h0 with h | h
  · rw [← h, hf]
    simp
  · have hc : ContinuousOn f (Set.Icc 0 θ) :=
      fun x _ => (hd x).continuousAt.continuousWithinAt
    obtain ⟨c, hc1, hc2⟩ := exists_hasDerivAt_eq_slope f f' h hc (fun x _ => hd x)
    rw [hf, sub_zero, sub_zero, eq_div_iff h.ne'] at hc2
    have e : f θ - θ = (f' c - 1) * θ := by linear_combination -hc2
    rw [e, norm_mul, Real.norm_of_nonneg h0]
    exact mul_le_mul_of_nonneg_right (hb c ⟨hc1.1.le, hc1.2.le⟩) h0

theorem cat_comp (f g : ℝ → ℝ) (f' g' x : ℝ) (hf : HasDerivAt f f' (g x))
    (hg : HasDerivAt g g' x) : HasDerivAt (fun y => f (g y)) (f' * g') x :=
  hf.comp x hg

theorem cat_compOn (f g : ℝ → ℝ) (s t : Set ℝ) (hf : ContinuousOn f t)
    (hg : ContinuousOn g s) (m : Set.MapsTo g s t) : ContinuousOn (fun x => f (g x)) s :=
  hf.comp hg m

theorem cat_pow_deriv (a : ℕ → ℝ) (ha : ∀ n, |a n| ≤ 1) (y : ℝ) (hy : |y| < 1) :
    HasDerivAt (fun z : ℝ => ∑' n : ℕ, a n * z ^ (2*n+1) / (2*(n:ℝ)+1))
      (∑' n : ℕ, a n * y ^ (2*n)) y := by
  obtain ⟨r, hyr, hr1⟩ := exists_between hy
  have hr0 : 0 < r := lt_of_le_of_lt (abs_nonneg y) hyr
  have hr2 : r^2 < 1 := by nlinarith
  have hu : Summable (fun n : ℕ => (r^2)^n) := summable_geometric_of_lt_one (by positivity) hr2
  have h0 : (0:ℝ) ∈ Set.Ioo (-r) r := ⟨by linarith, hr0⟩
  have hy' : y ∈ Set.Ioo (-r) r := abs_lt.mp hyr
  refine hasDerivAt_tsum_of_isPreconnected
    (g := fun (n : ℕ) (z : ℝ) => a n * z ^ (2*n+1) / (2*(n:ℝ)+1))
    (g' := fun (n : ℕ) (z : ℝ) => a n * z^(2*n)) hu isOpen_Ioo isPreconnected_Ioo ?_ ?_ h0 ?_ hy'
  · intro n z _
    show HasDerivAt (fun z : ℝ => a n * z ^ (2*n+1) / (2*(n:ℝ)+1)) (a n * z^(2*n)) z
    have hn : (2*(n:ℝ)+1) ≠ 0 := by positivity
    have h : HasDerivAt (fun z : ℝ => a n * z ^ (2*n+1) / (2*(n:ℝ)+1))
        (a n * (((2*n+1 : ℕ):ℝ) * z^(2*n+1-1)) / (2*(n:ℝ)+1)) z :=
      ((hasDerivAt_pow (2*n+1) z).const_mul (a n)).div_const (2*(n:ℝ)+1)
    have e : a n * z^(2*n) = a n * (((2*n+1 : ℕ):ℝ) * z^(2*n+1-1)) / (2*(n:ℝ)+1) := by
      rw [Nat.add_sub_cancel, eq_div_iff hn]
      push_cast
      ring
    rw [e]
    exact h
  · intro n z hz
    have hz' : |z| ≤ r := (abs_lt.mpr hz).le
    show ‖a n * z^(2*n)‖ ≤ (r^2)^n
    have e : ‖a n * z^(2*n)‖ = |a n| * (|z|^2)^n := by
      rw [Real.norm_eq_abs, abs_mul, abs_pow, pow_mul]
    rw [e]
    calc |a n| * (|z|^2)^n ≤ 1 * (r^2)^n :=
          mul_le_mul (ha n) (pow_le_pow_left₀ (by positivity)
            (pow_le_pow_left₀ (abs_nonneg z) hz' 2) n) (by positivity) zero_le_one
      _ = (r^2)^n := one_mul _
  · show Summable (fun n : ℕ => a n * (0:ℝ)^(2*n+1) / (2*(n:ℝ)+1))
    have e : (fun n : ℕ => a n * (0:ℝ)^(2*n+1) / (2*(n:ℝ)+1)) = fun _ => 0 := by
      funext n
      simp
    rw [e]
    exact summable_zero

noncomputable def catT (t : ℝ) : ℝ :=
  ∑' n : ℕ, ((-1:ℝ)^n / (2*(n:ℝ)+1)) * t^(2*n+1) / (2*(n:ℝ)+1)

noncomputable def catb (n : ℕ) : ℝ := 4^n / ((2*(n:ℝ)+1) * ((Nat.choose (2*n) n : ℕ) : ℝ))

noncomputable def catB (t : ℝ) : ℝ := ∑' n : ℕ, catb n * t^(2*n+1) / (2*(n:ℝ)+1)

noncomputable def catF (x : ℝ) : ℝ := catT (Real.tan x)

noncomputable def catL (x : ℝ) : ℝ := Real.log (Real.tan x)

theorem catT_zero : catT 0 = 0 := by
  have h : ∀ n : ℕ, ((-1:ℝ)^n / (2*(n:ℝ)+1)) * (0:ℝ)^(2*n+1) / (2*(n:ℝ)+1) = 0 := by
    intro n
    simp
  exact (tsum_congr h).trans tsum_zero

theorem catB_zero : catB 0 = 0 := by
  have h : ∀ n : ℕ, catb n * (0:ℝ)^(2*n+1) / (2*(n:ℝ)+1) = 0 := by
    intro n
    simp
  exact (tsum_congr h).trans tsum_zero

theorem catT_one : Ramanujan.catalan = catT 1 := by
  have k : ∀ a D : ℝ, a / D^2 = a / D * 1 / D := by
    intro a D
    ring
  unfold Ramanujan.catalan catT
  refine tsum_congr fun n => ?_
  rw [one_pow]
  exact k _ _

theorem catT_deriv (t : ℝ) (h0 : 0 < t) (h1 : t < 1) : HasDerivAt catT (Real.arctan t / t) t := by
  have ha : ∀ n : ℕ, |(-1:ℝ)^n / (2*(n:ℝ)+1)| ≤ 1 := by
    intro n
    have hn : (0:ℝ) ≤ n := Nat.cast_nonneg n
    have hp : (0:ℝ) < 2*(n:ℝ)+1 := by positivity
    rw [abs_div, abs_pow, abs_neg, abs_one, one_pow, abs_of_pos hp, div_le_one hp]
    linarith
  have ht : |t| < 1 := by
    rw [abs_of_pos h0]
    exact h1
  have h : HasDerivAt catT (∑' n : ℕ, (-1:ℝ)^n / (2*(n:ℝ)+1) * t^(2*n)) t :=
    cat_pow_deriv (fun n : ℕ => (-1:ℝ)^n / (2*(n:ℝ)+1)) ha t ht
  have hs := Real.hasSum_arctan (x := t) (by rw [Real.norm_eq_abs]; exact ht)
  have e : (∑' n : ℕ, (-1:ℝ)^n / (2*(n:ℝ)+1) * t^(2*n)) = Real.arctan t / t := by
    rw [← hs.tsum_eq, ← tsum_div_const]
    refine tsum_congr fun n => ?_
    push_cast
    rw [eq_div_iff h0.ne', pow_succ]
    ring
  rw [e] at h
  exact h

theorem catT_cont : ContinuousOn catT (Set.Icc (-1) 1) := by
  have hu : Summable (fun n : ℕ => 1 / (((n+1 : ℕ):ℝ))^2) :=
    (summable_nat_add_iff (f := fun n : ℕ => 1 / (n:ℝ)^2) 1).mpr
      (Real.summable_one_div_nat_pow.mpr (by norm_num))
  have key : ∀ p X : ℝ, 1 / p * X / p = X / p^2 := by
    intro p X
    ring
  have h : ContinuousOn (fun t : ℝ =>
      ∑' n : ℕ, ((-1:ℝ)^n / (2*(n:ℝ)+1)) * t^(2*n+1) / (2*(n:ℝ)+1)) (Set.Icc (-1) 1) := by
    refine continuousOn_tsum (fun n => ?_) hu ?_
    · exact ((continuous_const.mul (continuous_pow (2*n+1))).div_const _).continuousOn
    · intro n x hx
      have hx' : |x| ≤ 1 := abs_le.mpr hx
      have hn : (0:ℝ) ≤ n := Nat.cast_nonneg n
      have hp : (0:ℝ) < 2*(n:ℝ)+1 := by positivity
      have e : ‖((-1:ℝ)^n / (2*(n:ℝ)+1)) * x^(2*n+1) / (2*(n:ℝ)+1)‖
          = |x|^(2*n+1) / (2*(n:ℝ)+1)^2 := by
        rw [Real.norm_eq_abs, abs_div, abs_mul, abs_div, abs_pow, abs_neg, abs_one, one_pow,
          abs_pow, abs_of_pos hp]
        exact key _ _
      rw [e]
      have hX : |x|^(2*n+1) ≤ 1 := pow_le_one₀ (abs_nonneg x) hx'
      calc |x|^(2*n+1) / (2*(n:ℝ)+1)^2 ≤ 1 / (2*(n:ℝ)+1)^2 :=
            div_le_div_of_nonneg_right hX (by positivity)
        _ ≤ 1 / (((n+1 : ℕ):ℝ))^2 := by
            apply one_div_le_one_div_of_le (by positivity)
            push_cast
            nlinarith [mul_nonneg hn hn]
  exact h

theorem cat_c_pos (n : ℕ) : (0:ℝ) < ((Nat.choose (2*n) n : ℕ) : ℝ) := by
  have h : 0 < Nat.choose (2*n) n := Nat.choose_pos (by omega)
  exact_mod_cast h

theorem cat_c_succ (n : ℕ) : ((n:ℝ)+1) * ((Nat.choose (2*(n+1)) (n+1) : ℕ) : ℝ)
    = 2*(2*(n:ℝ)+1) * ((Nat.choose (2*n) n : ℕ) : ℝ) := by
  have h := Nat.succ_mul_centralBinom_succ n
  simp only [Nat.centralBinom_eq_two_mul_choose] at h
  exact_mod_cast h

theorem cat_c_four (n : ℕ) : (4:ℝ)^n ≤ (2*(n:ℝ)+1) * ((Nat.choose (2*n) n : ℕ) : ℝ) := by
  induction n with
  | zero => simp
  | succ k ih =>
    have h := cat_c_succ k
    have hk : (0:ℝ) ≤ k := Nat.cast_nonneg k
    have hk1 : (0:ℝ) < (k:ℝ)+1 := by positivity
    have h4 : (0:ℝ) < 4^k := by positivity
    have e : ((k+1 : ℕ):ℝ) = (k:ℝ)+1 := Nat.cast_succ k
    rw [e, pow_succ]
    refine le_of_mul_le_mul_left ?_ hk1
    calc ((k:ℝ)+1) * (4^k*4) ≤ 2*(2*(k:ℝ)+3) * 4^k := by nlinarith
      _ ≤ 2*(2*(k:ℝ)+3) * ((2*(k:ℝ)+1) * ((Nat.choose (2*k) k : ℕ) : ℝ)) :=
          mul_le_mul_of_nonneg_left ih (by positivity)
      _ = ((k:ℝ)+1) * ((2*((k:ℝ)+1)+1) * ((Nat.choose (2*(k+1)) (k+1) : ℕ) : ℝ)) := by
          linear_combination (-(2*(k:ℝ)+3)) * h

theorem catb_nonneg (n : ℕ) : 0 ≤ catb n := by
  unfold catb
  positivity

theorem catb_le (n : ℕ) : catb n ≤ 1 := by
  unfold catb
  rw [div_le_one (mul_pos (by positivity) (cat_c_pos n))]
  exact cat_c_four n

theorem catb_abs (n : ℕ) : |catb n| ≤ 1 := by
  rw [abs_of_nonneg (catb_nonneg n)]
  exact catb_le n

theorem catB_deriv (z : ℝ) (hz : |z| < 1) : HasDerivAt catB (∑' n : ℕ, catb n * z^(2*n)) z :=
  cat_pow_deriv catb catb_abs z hz

theorem cat_P_deriv (N : ℕ) (θ : ℝ) :
    HasDerivAt (fun x : ℝ => (∑ n ∈ Finset.range N, catb n * Real.sin x^(2*n+1)) * Real.cos x)
      (1 - Real.sin θ^(2*N) * (4^N / ((Nat.choose (2*N) N : ℕ) : ℝ))) θ := by
  induction N with
  | zero =>
    have e1 : (fun x : ℝ => (∑ n ∈ Finset.range 0, catb n * Real.sin x^(2*n+1)) * Real.cos x)
        = fun _ => (0:ℝ) := by
      funext x
      simp
    have e2 : (1 - Real.sin θ^(2*0) * (4^0 / ((Nat.choose (2*0) 0 : ℕ) : ℝ))) = 0 := by simp
    rw [e1, e2]
    exact hasDerivAt_const θ (0:ℝ)
  | succ k ih =>
    have h0 : HasDerivAt (fun x : ℝ => Real.sin x^(2*k+1))
        (((2*k+1 : ℕ):ℝ) * Real.sin θ^(2*k+1-1) * Real.cos θ) θ :=
      (hasDerivAt_pow (2*k+1) (Real.sin θ)).comp θ (Real.hasDerivAt_sin θ)
    have h1 : HasDerivAt (fun x : ℝ => catb k * Real.sin x^(2*k+1) * Real.cos x)
        (catb k * (((2*k+1 : ℕ):ℝ) * Real.sin θ^(2*k+1-1) * Real.cos θ) * Real.cos θ
          + catb k * Real.sin θ^(2*k+1) * (-Real.sin θ)) θ := by
      have h := (h0.const_mul (catb k)).mul (Real.hasDerivAt_cos θ)
      exact h
    have h2 := ih.add h1
    have e1 : (fun x : ℝ => (∑ n ∈ Finset.range (k+1), catb n * Real.sin x^(2*n+1)) * Real.cos x)
        = fun x : ℝ => (∑ n ∈ Finset.range k, catb n * Real.sin x^(2*n+1)) * Real.cos x
          + catb k * Real.sin x^(2*k+1) * Real.cos x := by
      funext x
      rw [Finset.sum_range_succ]
      ring
    have hc := cat_c_pos k
    have hc' := cat_c_pos (k+1)
    have hs := cat_c_succ k
    have hk : (0:ℝ) < 2*(k:ℝ)+1 := by positivity
    have hb1 : catb k * (2*(k:ℝ)+1) = 4^k / ((Nat.choose (2*k) k : ℕ) : ℝ) := by
      unfold catb
      rw [div_mul_eq_mul_div, div_eq_div_iff (mul_pos hk hc).ne' hc.ne']
      ring
    have hb2 : catb k * (2*(k:ℝ)+2) = 4^(k+1) / ((Nat.choose (2*(k+1)) (k+1) : ℕ) : ℝ) := by
      unfold catb
      rw [div_mul_eq_mul_div, div_eq_div_iff (mul_pos hk hc).ne' hc'.ne']
      linear_combination (2*4^k) * hs
    have e2 : 1 - Real.sin θ^(2*(k+1)) * (4^(k+1) / ((Nat.choose (2*(k+1)) (k+1) : ℕ) : ℝ))
        = (1 - Real.sin θ^(2*k) * (4^k / ((Nat.choose (2*k) k : ℕ) : ℝ)))
          + (catb k * (((2*k+1 : ℕ):ℝ) * Real.sin θ^(2*k+1-1) * Real.cos θ) * Real.cos θ
          + catb k * Real.sin θ^(2*k+1) * (-Real.sin θ)) := by
      rw [← hb1, ← hb2, Nat.add_sub_cancel]
      push_cast
      linear_combination (-(catb k)*(2*(k:ℝ)+1)*Real.sin θ^(2*k)) * Real.sin_sq_add_cos_sq θ
    rw [e1, e2]
    exact h2

theorem cat_sin_lt (x : ℝ) (h0 : 0 ≤ x) (h1 : x < Real.pi/2) : 0 ≤ Real.sin x ∧ Real.sin x < 1 := by
  have hpi := Real.pi_pos
  constructor
  · exact Real.sin_nonneg_of_nonneg_of_le_pi h0 (by linarith)
  · have h := Real.sin_lt_sin_of_lt_of_le_pi_div_two (x := x) (y := Real.pi/2) (by linarith) le_rfl h1
    rwa [Real.sin_pi_div_two] at h

theorem cat_bd_pt (N : ℕ) (θ x : ℝ) (h1 : θ < Real.pi/2) (hx0 : 0 ≤ x) (hx1 : x ≤ θ) :
    ‖(1 - Real.sin x^(2*N) * (4^N / ((Nat.choose (2*N) N : ℕ) : ℝ))) - 1‖
      ≤ (2*(N:ℝ)+1) * (Real.sin θ^2)^N := by
  have hpi := Real.pi_pos
  have hs0 : 0 ≤ Real.sin x := Real.sin_nonneg_of_nonneg_of_le_pi hx0 (by linarith)
  have hs1 : Real.sin x ≤ Real.sin θ :=
    Real.sin_le_sin_of_le_of_le_pi_div_two (by linarith) h1.le hx1
  have hc := cat_c_pos N
  have h4 : 4^N / ((Nat.choose (2*N) N : ℕ) : ℝ) ≤ 2*(N:ℝ)+1 :=
    (div_le_iff₀ hc).mpr (cat_c_four N)
  have hn0 : 0 ≤ 4^N / ((Nat.choose (2*N) N : ℕ) : ℝ) := by positivity
  have e : ‖(1 - Real.sin x^(2*N) * (4^N / ((Nat.choose (2*N) N : ℕ) : ℝ))) - 1‖
      = (4^N / ((Nat.choose (2*N) N : ℕ) : ℝ)) * (Real.sin x^2)^N := by
    have e' : (1 - Real.sin x^(2*N) * (4^N / ((Nat.choose (2*N) N : ℕ) : ℝ))) - 1
        = -((4^N / ((Nat.choose (2*N) N : ℕ) : ℝ)) * (Real.sin x^2)^N) := by
      rw [pow_mul]
      ring
    rw [e', norm_neg, Real.norm_of_nonneg (mul_nonneg hn0 (by positivity))]
  rw [e]
  exact mul_le_mul h4 (pow_le_pow_left₀ (by positivity) (pow_le_pow_left₀ hs0 hs1 2) N)
    (by positivity) (by positivity)

theorem cat_arcsin_bd (θ : ℝ) (h0 : 0 ≤ θ) (h1 : θ < Real.pi/2) (N : ℕ) :
    ‖(∑ n ∈ Finset.range N, catb n * Real.sin θ^(2*n+1)) * Real.cos θ - θ‖
      ≤ ((2*(N:ℝ)+1) * (Real.sin θ^2)^N) * θ := by
  have hf : (∑ n ∈ Finset.range N, catb n * Real.sin 0^(2*n+1)) * Real.cos 0 = 0 := by
    simp [Real.sin_zero]
  exact cat_mvt
    (fun x : ℝ => (∑ n ∈ Finset.range N, catb n * Real.sin x^(2*n+1)) * Real.cos x)
    (fun x : ℝ => 1 - Real.sin x^(2*N) * (4^N / ((Nat.choose (2*N) N : ℕ) : ℝ)))
    θ ((2*(N:ℝ)+1) * (Real.sin θ^2)^N) h0 (fun x => cat_P_deriv N x)
    (fun x hx => cat_bd_pt N θ x h1 hx.1 hx.2) hf

theorem cat_lim (r θ : ℝ) (h0 : 0 ≤ r) (h1 : r < 1) :
    Filter.Tendsto (fun N : ℕ => ((2*(N:ℝ)+1) * r^N) * θ) Filter.atTop (nhds 0) := by
  have a1 : Filter.Tendsto (fun N : ℕ => (N:ℝ) * r^N) Filter.atTop (nhds 0) :=
    tendsto_self_mul_const_pow_of_lt_one h0 h1
  have a2 : Filter.Tendsto (fun N : ℕ => r^N) Filter.atTop (nhds 0) :=
    tendsto_pow_atTop_nhds_zero_of_lt_one h0 h1
  have a3 : Filter.Tendsto (fun N : ℕ => (2*((N:ℝ) * r^N) + r^N) * θ) Filter.atTop
      (nhds ((2*0+0)*θ)) := ((a1.const_mul 2).add a2).mul_const θ
  have a5 : (2*0+0)*θ = (0:ℝ) := by ring
  rw [a5] at a3
  refine a3.congr ?_
  intro N
  ring

theorem cat_arcsin (θ : ℝ) (h0 : 0 ≤ θ) (h1 : θ < Real.pi/2) :
    HasSum (fun n : ℕ => catb n * Real.sin θ^(2*n+1) * Real.cos θ) θ := by
  have hpi := Real.pi_pos
  obtain ⟨hq0, hq1⟩ := cat_sin_lt θ h0 h1
  have hr1 : Real.sin θ^2 < 1 := by nlinarith
  have hlim := cat_lim (Real.sin θ^2) θ (sq_nonneg _) hr1
  have h : Filter.Tendsto (fun N : ℕ =>
      (∑ n ∈ Finset.range N, catb n * Real.sin θ^(2*n+1)) * Real.cos θ)
      Filter.atTop (nhds θ) := by
    rw [tendsto_iff_norm_sub_tendsto_zero]
    exact squeeze_zero (fun _ => norm_nonneg _) (fun N => cat_arcsin_bd θ h0 h1 N) hlim
  refine (hasSum_iff_tendsto_nat_of_nonneg ?_ _).mpr ?_
  · intro n
    exact mul_nonneg (mul_nonneg (catb_nonneg n) (pow_nonneg hq0 _))
      (Real.cos_nonneg_of_neg_pi_div_two_le_of_le (by linarith) h1.le)
  · refine h.congr ?_
    intro N
    rw [Finset.sum_mul]

theorem cat_tan_bds (x : ℝ) (h0 : 0 ≤ x) (h1 : x ≤ Real.pi/4) :
    0 ≤ Real.tan x ∧ Real.tan x ≤ 1 := by
  have hpi := Real.pi_pos
  constructor
  · exact Real.tan_nonneg_of_nonneg_of_le_pi_div_two h0 (by linarith)
  · rcases eq_or_lt_of_le h1 with h | h
    · rw [h, Real.tan_pi_div_four]
    · have h2 := Real.tan_lt_tan_of_lt_of_lt_pi_div_two (x := x) (y := Real.pi/4)
        (by linarith) (by linarith) h
      rw [Real.tan_pi_div_four] at h2
      exact h2.le

theorem catF_deriv (y : ℝ) (h0 : 0 < y) (h1 : y < Real.pi/4) :
    HasDerivAt catF (y / (Real.sin y * Real.cos y)) y := by
  have hpi := Real.pi_pos
  have hcos : 0 < Real.cos y := Real.cos_pos_of_mem_Ioo ⟨by linarith, by linarith⟩
  have hsin : 0 < Real.sin y := Real.sin_pos_of_pos_of_lt_pi h0 (by linarith)
  have ht0 : 0 < Real.tan y := Real.tan_pos_of_pos_of_lt_pi_div_two h0 (by linarith)
  have ht1 : Real.tan y < 1 := by
    have h2 := Real.tan_lt_tan_of_lt_of_lt_pi_div_two (x := y) (y := Real.pi/4)
      (by linarith) (by linarith) h1
    rwa [Real.tan_pi_div_four] at h2
  have harc : Real.arctan (Real.tan y) = y := Real.arctan_tan (by linarith) (by linarith)
  have h := (catT_deriv (Real.tan y) ht0 ht1).comp y (Real.hasDerivAt_tan hcos.ne')
  rw [harc] at h
  have hs' := hsin.ne'
  have hc' := hcos.ne'
  have e : y / (Real.sin y * Real.cos y) = y / Real.tan y * (1 / Real.cos y^2) := by
    rw [Real.tan_eq_sin_div_cos]
    field_simp
  rw [e]
  exact h

theorem catL_deriv (y : ℝ) (h0 : 0 < y) (h1 : y < Real.pi/2) :
    HasDerivAt catL (1 / (Real.sin y * Real.cos y)) y := by
  have hpi := Real.pi_pos
  have hcos : 0 < Real.cos y := Real.cos_pos_of_mem_Ioo ⟨by linarith, by linarith⟩
  have hsin : 0 < Real.sin y := Real.sin_pos_of_pos_of_lt_pi h0 (by linarith)
  have ht0 : 0 < Real.tan y := Real.tan_pos_of_pos_of_lt_pi_div_two h0 (by linarith)
  have h := (Real.hasDerivAt_tan hcos.ne').log ht0.ne'
  have hs' := hsin.ne'
  have hc' := hcos.ne'
  have e : 1 / (Real.sin y * Real.cos y) = 1 / Real.cos y^2 / Real.tan y := by
    rw [Real.tan_eq_sin_div_cos]
    field_simp
  rw [e]
  exact h

theorem catF_cont : ContinuousOn catF (Set.Icc 0 (Real.pi/4)) := by
  have hpi := Real.pi_pos
  have h1 : ContinuousOn Real.tan (Set.Icc 0 (Real.pi/4)) := by
    intro x hx
    obtain ⟨a, b⟩ := hx
    have hcos : 0 < Real.cos x := Real.cos_pos_of_mem_Ioo ⟨by linarith, by linarith⟩
    exact (Real.continuousAt_tan.mpr hcos.ne').continuousWithinAt
  have h2 : Set.MapsTo Real.tan (Set.Icc 0 (Real.pi/4)) (Set.Icc (-1) 1) := by
    intro x hx
    obtain ⟨a, b⟩ := cat_tan_bds x hx.1 hx.2
    exact ⟨by linarith, b⟩
  exact catT_cont.comp h1 h2

theorem cat_abs_sin (x : ℝ) (a : 0 ≤ x) (b : x < Real.pi/2) : |Real.sin x| < 1 := by
  obtain ⟨c, d⟩ := cat_sin_lt x a b
  rw [abs_of_nonneg c]
  exact d

theorem catBs_deriv (x : ℝ) (a : 0 ≤ x) (b : x < Real.pi/2) :
    HasDerivAt (fun y : ℝ => catB (Real.sin y))
      ((∑' n : ℕ, catb n * Real.sin x^(2*n)) * Real.cos x) x :=
  cat_comp catB Real.sin _ _ x (catB_deriv (Real.sin x) (cat_abs_sin x a b))
    (Real.hasDerivAt_sin x)

theorem catBs_val (x : ℝ) (a : 0 < x) (b : x < Real.pi/2) :
    (∑' n : ℕ, catb n * Real.sin x^(2*n)) * Real.cos x = x / Real.sin x := by
  have hpi := Real.pi_pos
  have hs : 0 < Real.sin x := Real.sin_pos_of_pos_of_lt_pi a (by linarith)
  have h : HasSum (fun n : ℕ => catb n * Real.sin x^(2*n+1) * Real.cos x / Real.sin x)
      (x / Real.sin x) := (cat_arcsin x a.le b).div_const (Real.sin x)
  have e : (fun n : ℕ => catb n * Real.sin x^(2*n) * Real.cos x)
      = fun n : ℕ => catb n * Real.sin x^(2*n+1) * Real.cos x / Real.sin x := by
    funext n
    rw [eq_div_iff hs.ne', pow_succ]
    ring
  have h' : HasSum (fun n : ℕ => catb n * Real.sin x^(2*n) * Real.cos x) (x / Real.sin x) := by
    rw [e]
    exact h
  rw [← tsum_mul_right]
  exact h'.tsum_eq

theorem catFh_deriv (x : ℝ) (a : 0 < x) (b : x < Real.pi/2) :
    HasDerivAt (fun y : ℝ => catF (y/2))
      ((x/2) / (Real.sin (x/2) * Real.cos (x/2)) * (1/2)) x :=
  cat_comp catF (fun y : ℝ => y/2) _ _ x (catF_deriv (x/2) (by linarith) (by linarith))
    ((hasDerivAt_id' x).div_const 2)

theorem catFh_cont (β : ℝ) (h1 : β < Real.pi/2) :
    ContinuousOn (fun x : ℝ => catF (x/2)) (Set.Icc 0 β) := by
  have m : Set.MapsTo (fun x : ℝ => x/2) (Set.Icc 0 β) (Set.Icc 0 (Real.pi/4)) := by
    intro x hx
    obtain ⟨a, b⟩ := hx
    show 0 ≤ x/2 ∧ x/2 ≤ Real.pi/4
    constructor <;> linarith
  have hc : Continuous (fun x : ℝ => x/2) := by fun_prop
  exact cat_compOn catF (fun x : ℝ => x/2) _ _ catF_cont hc.continuousOn m

theorem catBF_deriv (x : ℝ) (a : 0 < x) (b : x < Real.pi/2) :
    HasDerivAt (fun y : ℝ => catB (Real.sin y) - 2 * catF (y/2)) 0 x := by
  have d1 := catBs_deriv x a.le b
  rw [catBs_val x a b] at d1
  have d2 := catFh_deriv x a b
  have hV : HasDerivAt (fun y : ℝ => catB (Real.sin y) - 2 * catF (y/2))
      (x / Real.sin x - 2 * ((x/2) / (Real.sin (x/2) * Real.cos (x/2)) * (1/2))) x :=
    d1.sub (d2.const_mul 2)
  refine hV.congr_deriv ?_
  have hs2 : Real.sin x = 2 * Real.sin (x/2) * Real.cos (x/2) := by
    rw [← Real.sin_two_mul]
    congr 1
    ring
  rw [hs2]
  ring

theorem catB_eq (β : ℝ) (h0 : 0 < β) (h1 : β < Real.pi/2) :
    catB (Real.sin β) = 2 * catF (β/2) := by
  have c1 : ContinuousOn (fun x : ℝ => catB (Real.sin x)) (Set.Icc 0 β) := by
    intro x hx
    exact (catBs_deriv x hx.1 (lt_of_le_of_lt hx.2 h1)).continuousAt.continuousWithinAt
  have c2 := catFh_cont β h1
  have c3 : ContinuousOn (fun x : ℝ => catB (Real.sin x) - 2 * catF (x/2)) (Set.Icc 0 β) :=
    c1.sub (continuousOn_const.mul c2)
  have h : catB (Real.sin β) - 2 * catF (β/2) = catB (Real.sin 0) - 2 * catF (0/2) :=
    cat_const (fun x : ℝ => catB (Real.sin x) - 2 * catF (x/2)) 0 β h0 c3
      (fun x hx => catBF_deriv x hx.1 (lt_trans hx.2 h1))
  have hF0 : catF 0 = 0 := by
    unfold catF
    rw [Real.tan_zero, catT_zero]
  rw [Real.sin_zero, zero_div, catB_zero, hF0] at h
  linarith

theorem cat_frac (s M Q k1 k2 : ℝ) (hs : s ≠ 0) (hM : M ≠ 0) (hQ : Q ≠ 0)
    (h : 5 - 256*M*Q + 128*k1*s^2*Q - 128*k2*s^2*M = 0) :
    5/(128*s*M*Q) - 2/s + k1*s/M - k2*s/Q = 0 := by
  have e : 5/(128*s*M*Q) - 2/s + k1*s/M - k2*s/Q
      = (5 - 256*M*Q + 128*k1*s^2*Q - 128*k2*s^2*M)/(128*s*M*Q) := by
    field_simp <;> ring
  rw [e, h, zero_div]

theorem cat_key_alg (w s cu a1 a2 p5 p1 m n q r : ℝ) (hw : w^2 = 5) (hcu : s^2 + cu^2 = 1)
    (ha1 : a1^2 = (5+w)/8) (ha2 : a2^2 = (5-w)/8)
    (h5 : 2*p5 = 16*s^5 - 20*s^3 + 5*s) (h1 : 2*p1 = s)
    (h2m : 2*m = a1*cu - (w-1)/4*s) (h2n : 2*n = a1*cu + (w-1)/4*s)
    (h2q : 2*q = a2*cu + (1+w)/4*s) (h2r : 2*r = a2*cu - (1+w)/4*s)
    (hs : s ≠ 0) (hm : m ≠ 0) (hn : n ≠ 0) (hq : q ≠ 0) (hr : r ≠ 0) :
    5/p5 - 1/p1 + 1/m - 1/n + 1/q - 1/r = 0 := by
  have hA1 : a1^2 + ((w-1)/4)^2 = 1 := by linear_combination ha1 + hw/16
  have hA2 : a2^2 + ((1+w)/4)^2 = 1 := by linear_combination ha2 + hw/16
  have h4M : 4*(m*n) = (5+w)/8 - s^2 := by
    linear_combination 2*n*h2m + (a1*cu - (w-1)/4*s)*h2n + a1^2*hcu - s^2*hA1 + ha1
  have h4Q : 4*(q*r) = (5-w)/8 - s^2 := by
    linear_combination 2*r*h2q + (a2*cu + (1+w)/4*s)*h2r + a2^2*hcu - s^2*hA2 + ha2
  have hp5 : p5 = 128*s*(m*n)*(q*r) := by
    linear_combination (1/2)*h5 - 32*s*(q*r)*h4M - 8*s*((5+w)/8 - s^2)*h4Q + (s/8)*hw
  have hp1 : p1 = s/2 := by linarith
  have e1 : 1/m - 1/n = (w-1)/4*s/(m*n) := by
    rw [div_sub_div _ _ hm hn]
    congr 1
    linear_combination (h2n - h2m)/2
  have e2 : 1/q - 1/r = -((1+w)/4*s/(q*r)) := by
    rw [div_sub_div _ _ hq hr, ← neg_div]
    congr 1
    linear_combination (h2r - h2q)/2
  have h := cat_frac s (m*n) (q*r) ((w-1)/4) ((1+w)/4) hs (mul_ne_zero hm hn) (mul_ne_zero hq hr)
    (by linear_combination (-(64*(q*r)) - 8*(1+w)*s^2)*h4M
          + (-16*((5+w)/8 - s^2) + 8*(w-1)*s^2)*h4Q + (1/4 - 2*s^2)*hw)
  rw [hp5, hp1]
  linear_combination h + e1 + e2

theorem cat_sin_five (u : ℝ) :
    Real.sin (5*u) = 16*Real.sin u^5 - 20*Real.sin u^3 + 5*Real.sin u := by
  rw [show 5*u = 3*u + 2*u by ring, Real.sin_add, Real.sin_three_mul, Real.cos_three_mul,
    Real.sin_two_mul, Real.cos_two_mul]
  linear_combination (8*Real.sin u - 16*Real.sin u^3 + 8*Real.sin u*Real.cos u^2)
    * Real.sin_sq_add_cos_sq u

theorem cat_w : Real.sqrt 5^2 = 5 := Real.sq_sqrt (by norm_num)

theorem cat_cos2 : Real.cos (2*(Real.pi/5)) = (Real.sqrt 5 - 1)/4 := by
  rw [Real.cos_two_mul, Real.cos_pi_div_five]
  linear_combination cat_w/8

theorem cat_sinsq1 : Real.sin (Real.pi/5)^2 = (5 - Real.sqrt 5)/8 := by
  have h := Real.sin_sq_add_cos_sq (Real.pi/5)
  rw [Real.cos_pi_div_five] at h
  linear_combination h - cat_w/16

theorem cat_sinsq2 : Real.sin (2*(Real.pi/5))^2 = (5 + Real.sqrt 5)/8 := by
  have h := Real.sin_sq_add_cos_sq (2*(Real.pi/5))
  rw [cat_cos2] at h
  linear_combination h - cat_w/16

theorem cat_sc_pos (y : ℝ) (h0 : 0 < y) (h1 : y < Real.pi/2) : 0 < Real.sin y * Real.cos y := by
  have hpi := Real.pi_pos
  exact mul_pos (Real.sin_pos_of_pos_of_lt_pi h0 (by linarith))
    (Real.cos_pos_of_mem_Ioo ⟨by linarith, by linarith⟩)

theorem cat_key (x : ℝ) (h0 : 0 < x) (h1 : x < Real.pi/20) :
    5/(Real.sin (5*x) * Real.cos (5*x)) - 1/(Real.sin x * Real.cos x)
      + 1/(Real.sin (Real.pi/5 - x) * Real.cos (Real.pi/5 - x))
      - 1/(Real.sin (Real.pi/5 + x) * Real.cos (Real.pi/5 + x))
      + 1/(Real.sin (Real.pi/10 + x) * Real.cos (Real.pi/10 + x))
      - 1/(Real.sin (Real.pi/10 - x) * Real.cos (Real.pi/10 - x)) = 0 := by
  have hpi := Real.pi_pos
  have hs : 0 < Real.sin (2*x) := Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith)
  have q5 := Real.sin_two_mul (5*x)
  rw [show 2*(5*x) = 5*(2*x) by ring, cat_sin_five] at q5
  have q1 := Real.sin_two_mul x
  have qm := Real.sin_two_mul (Real.pi/5 - x)
  rw [show 2*(Real.pi/5 - x) = 2*(Real.pi/5) - 2*x by ring, Real.sin_sub, cat_cos2] at qm
  have qn := Real.sin_two_mul (Real.pi/5 + x)
  rw [show 2*(Real.pi/5 + x) = 2*(Real.pi/5) + 2*x by ring, Real.sin_add, cat_cos2] at qn
  have qq := Real.sin_two_mul (Real.pi/10 + x)
  rw [show 2*(Real.pi/10 + x) = Real.pi/5 + 2*x by ring, Real.sin_add, Real.cos_pi_div_five] at qq
  have qr := Real.sin_two_mul (Real.pi/10 - x)
  rw [show 2*(Real.pi/10 - x) = Real.pi/5 - 2*x by ring, Real.sin_sub, Real.cos_pi_div_five] at qr
  exact cat_key_alg (Real.sqrt 5) (Real.sin (2*x)) (Real.cos (2*x)) (Real.sin (2*(Real.pi/5)))
    (Real.sin (Real.pi/5)) _ _ _ _ _ _ cat_w (Real.sin_sq_add_cos_sq (2*x)) cat_sinsq2 cat_sinsq1
    (by linear_combination -q5) (by linear_combination -q1) (by linear_combination -qm)
    (by linear_combination -qn) (by linear_combination -qq) (by linear_combination -qr)
    hs.ne' (cat_sc_pos _ (by linarith) (by linarith)).ne'
    (cat_sc_pos _ (by linarith) (by linarith)).ne'
    (cat_sc_pos _ (by linarith) (by linarith)).ne'
    (cat_sc_pos _ (by linarith) (by linarith)).ne'

theorem catD : catF (3*Real.pi/20) - catF (Real.pi/20)
    = 2/5 * catT 1 + Real.pi/20 * (3 * catL (3*Real.pi/20) - catL (Real.pi/20)) := by
  have hpi := Real.pi_pos
  have cF : ∀ g : ℝ → ℝ, Continuous g →
      (∀ x ∈ Set.Icc (0:ℝ) (Real.pi/20), 0 ≤ g x ∧ g x ≤ Real.pi/4) →
      ContinuousOn (fun x => catF (g x)) (Set.Icc 0 (Real.pi/20)) :=
    fun g hg hm => catF_cont.comp hg.continuousOn (fun x hx => hm x hx)
  have cL : ∀ g : ℝ → ℝ, Continuous g →
      (∀ x ∈ Set.Icc (0:ℝ) (Real.pi/20), 0 < g x ∧ g x < Real.pi/2) →
      ContinuousOn (fun x => catL (g x)) (Set.Icc 0 (Real.pi/20)) := by
    intro g hg hm x hx
    obtain ⟨a, b⟩ := hm x hx
    have h : ContinuousAt (fun x => catL (g x)) x :=
      ContinuousAt.comp (f := g) (g := catL) (catL_deriv (g x) a b).continuousAt hg.continuousAt
    exact h.continuousWithinAt
  have c1 := cF (fun x => 5*x) (by fun_prop) (by
    intro x hx
    obtain ⟨a, b⟩ := hx
    show 0 ≤ 5*x ∧ 5*x ≤ Real.pi/4
    constructor <;> linarith)
  have c2 := cF (fun x => x) (by fun_prop) (by
    intro x hx
    obtain ⟨a, b⟩ := hx
    show 0 ≤ x ∧ x ≤ Real.pi/4
    constructor <;> linarith)
  have c3 := cF (fun x => Real.pi/5 - x) (by fun_prop) (by
    intro x hx
    obtain ⟨a, b⟩ := hx
    show 0 ≤ Real.pi/5 - x ∧ Real.pi/5 - x ≤ Real.pi/4
    constructor <;> linarith)
  have c4 := cF (fun x => Real.pi/5 + x) (by fun_prop) (by
    intro x hx
    obtain ⟨a, b⟩ := hx
    show 0 ≤ Real.pi/5 + x ∧ Real.pi/5 + x ≤ Real.pi/4
    constructor <;> linarith)
  have c5 := cF (fun x => Real.pi/10 + x) (by fun_prop) (by
    intro x hx
    obtain ⟨a, b⟩ := hx
    show 0 ≤ Real.pi/10 + x ∧ Real.pi/10 + x ≤ Real.pi/4
    constructor <;> linarith)
  have c6 := cF (fun x => Real.pi/10 - x) (by fun_prop) (by
    intro x hx
    obtain ⟨a, b⟩ := hx
    show 0 ≤ Real.pi/10 - x ∧ Real.pi/10 - x ≤ Real.pi/4
    constructor <;> linarith)
  have l1 := cL (fun x => Real.pi/5 + x) (by fun_prop) (by
    intro x hx
    obtain ⟨a, b⟩ := hx
    show 0 < Real.pi/5 + x ∧ Real.pi/5 + x < Real.pi/2
    constructor <;> linarith)
  have l2 := cL (fun x => Real.pi/5 - x) (by fun_prop) (by
    intro x hx
    obtain ⟨a, b⟩ := hx
    show 0 < Real.pi/5 - x ∧ Real.pi/5 - x < Real.pi/2
    constructor <;> linarith)
  have l3 := cL (fun x => Real.pi/10 - x) (by fun_prop) (by
    intro x hx
    obtain ⟨a, b⟩ := hx
    show 0 < Real.pi/10 - x ∧ Real.pi/10 - x < Real.pi/2
    constructor <;> linarith)
  have l4 := cL (fun x => Real.pi/10 + x) (by fun_prop) (by
    intro x hx
    obtain ⟨a, b⟩ := hx
    show 0 < Real.pi/10 + x ∧ Real.pi/10 + x < Real.pi/2
    constructor <;> linarith)
  have hcont : ContinuousOn (fun x : ℝ => catF (5*x)/5 - catF x + catF (Real.pi/5 - x)
      - catF (Real.pi/5 + x) + catF (Real.pi/10 + x) - catF (Real.pi/10 - x)
      + Real.pi/5 * (catL (Real.pi/5 + x) - catL (Real.pi/5 - x))
      + Real.pi/10 * (catL (Real.pi/10 - x) - catL (Real.pi/10 + x))) (Set.Icc 0 (Real.pi/20)) :=
    (((((((c1.div_const 5).sub c2).add c3).sub c4).add c5).sub c6).add
      (continuousOn_const.mul (l1.sub l2))).add (continuousOn_const.mul (l3.sub l4))
  have hder : ∀ x ∈ Set.Ioo (0:ℝ) (Real.pi/20),
      HasDerivAt (fun x : ℝ => catF (5*x)/5 - catF x + catF (Real.pi/5 - x)
      - catF (Real.pi/5 + x) + catF (Real.pi/10 + x) - catF (Real.pi/10 - x)
      + Real.pi/5 * (catL (Real.pi/5 + x) - catL (Real.pi/5 - x))
      + Real.pi/10 * (catL (Real.pi/10 - x) - catL (Real.pi/10 + x))) 0 x := by
    intro x hx
    obtain ⟨h0, h1⟩ := hx
    have AF : ∀ (g : ℝ → ℝ) (g' : ℝ), HasDerivAt g g' x → 0 < g x → g x < Real.pi/4 →
        HasDerivAt (fun y => catF (g y)) (g x / (Real.sin (g x) * Real.cos (g x)) * g') x :=
      fun g g' hg a b => (catF_deriv (g x) a b).comp x hg
    have AL : ∀ (g : ℝ → ℝ) (g' : ℝ), HasDerivAt g g' x → 0 < g x → g x < Real.pi/2 →
        HasDerivAt (fun y => catL (g y)) (1 / (Real.sin (g x) * Real.cos (g x)) * g') x :=
      fun g g' hg a b => (catL_deriv (g x) a b).comp x hg
    have h5 : HasDerivAt (fun y : ℝ => 5*y) 5 x := by
      simpa using (hasDerivAt_id' x).const_mul (5:ℝ)
    have hm : ∀ a : ℝ, HasDerivAt (fun y : ℝ => a - y) (-1) x :=
      fun a => (hasDerivAt_id' x).const_sub a
    have hp : ∀ a : ℝ, HasDerivAt (fun y : ℝ => a + y) 1 x :=
      fun a => (hasDerivAt_id' x).const_add a
    have d1 : HasDerivAt (fun y : ℝ => catF (5*y))
        (5*x / (Real.sin (5*x) * Real.cos (5*x)) * 5) x :=
      AF (fun y => 5*y) 5 h5 (by show 0 < 5*x; linarith) (by show 5*x < Real.pi/4; linarith)
    have d2 : HasDerivAt (fun y : ℝ => catF y) (x / (Real.sin x * Real.cos x)) x :=
      catF_deriv x h0 (by linarith)
    have d3 : HasDerivAt (fun y : ℝ => catF (Real.pi/5 - y))
        ((Real.pi/5 - x) / (Real.sin (Real.pi/5 - x) * Real.cos (Real.pi/5 - x)) * (-1)) x :=
      AF (fun y => Real.pi/5 - y) (-1) (hm _) (by show 0 < Real.pi/5 - x; linarith)
        (by show Real.pi/5 - x < Real.pi/4; linarith)
    have d4 : HasDerivAt (fun y : ℝ => catF (Real.pi/5 + y))
        ((Real.pi/5 + x) / (Real.sin (Real.pi/5 + x) * Real.cos (Real.pi/5 + x)) * 1) x :=
      AF (fun y => Real.pi/5 + y) 1 (hp _) (by show 0 < Real.pi/5 + x; linarith)
        (by show Real.pi/5 + x < Real.pi/4; linarith)
    have d5 : HasDerivAt (fun y : ℝ => catF (Real.pi/10 + y))
        ((Real.pi/10 + x) / (Real.sin (Real.pi/10 + x) * Real.cos (Real.pi/10 + x)) * 1) x :=
      AF (fun y => Real.pi/10 + y) 1 (hp _) (by show 0 < Real.pi/10 + x; linarith)
        (by show Real.pi/10 + x < Real.pi/4; linarith)
    have d6 : HasDerivAt (fun y : ℝ => catF (Real.pi/10 - y))
        ((Real.pi/10 - x) / (Real.sin (Real.pi/10 - x) * Real.cos (Real.pi/10 - x)) * (-1)) x :=
      AF (fun y => Real.pi/10 - y) (-1) (hm _) (by show 0 < Real.pi/10 - x; linarith)
        (by show Real.pi/10 - x < Real.pi/4; linarith)
    have e1 : HasDerivAt (fun y : ℝ => catL (Real.pi/5 + y))
        (1 / (Real.sin (Real.pi/5 + x) * Real.cos (Real.pi/5 + x)) * 1) x :=
      AL (fun y => Real.pi/5 + y) 1 (hp _) (by show 0 < Real.pi/5 + x; linarith)
        (by show Real.pi/5 + x < Real.pi/2; linarith)
    have e2 : HasDerivAt (fun y : ℝ => catL (Real.pi/5 - y))
        (1 / (Real.sin (Real.pi/5 - x) * Real.cos (Real.pi/5 - x)) * (-1)) x :=
      AL (fun y => Real.pi/5 - y) (-1) (hm _) (by show 0 < Real.pi/5 - x; linarith)
        (by show Real.pi/5 - x < Real.pi/2; linarith)
    have e3 : HasDerivAt (fun y : ℝ => catL (Real.pi/10 - y))
        (1 / (Real.sin (Real.pi/10 - x) * Real.cos (Real.pi/10 - x)) * (-1)) x :=
      AL (fun y => Real.pi/10 - y) (-1) (hm _) (by show 0 < Real.pi/10 - x; linarith)
        (by show Real.pi/10 - x < Real.pi/2; linarith)
    have e4 : HasDerivAt (fun y : ℝ => catL (Real.pi/10 + y))
        (1 / (Real.sin (Real.pi/10 + x) * Real.cos (Real.pi/10 + x)) * 1) x :=
      AL (fun y => Real.pi/10 + y) 1 (hp _) (by show 0 < Real.pi/10 + x; linarith)
        (by show Real.pi/10 + x < Real.pi/2; linarith)
    have hV := (((((((d1.div_const 5).sub d2).add d3).sub d4).add d5).sub d6).add
      ((e1.sub e2).const_mul (Real.pi/5))).add ((e3.sub e4).const_mul (Real.pi/10))
    refine hV.congr_deriv ?_
    linear_combination x * cat_key x h0 h1
  have h : catF (5*(Real.pi/20))/5 - catF (Real.pi/20) + catF (Real.pi/5 - Real.pi/20)
      - catF (Real.pi/5 + Real.pi/20) + catF (Real.pi/10 + Real.pi/20)
      - catF (Real.pi/10 - Real.pi/20)
      + Real.pi/5 * (catL (Real.pi/5 + Real.pi/20) - catL (Real.pi/5 - Real.pi/20))
      + Real.pi/10 * (catL (Real.pi/10 - Real.pi/20) - catL (Real.pi/10 + Real.pi/20))
      = catF (5*0)/5 - catF 0 + catF (Real.pi/5 - 0)
      - catF (Real.pi/5 + 0) + catF (Real.pi/10 + 0) - catF (Real.pi/10 - 0)
      + Real.pi/5 * (catL (Real.pi/5 + 0) - catL (Real.pi/5 - 0))
      + Real.pi/10 * (catL (Real.pi/10 - 0) - catL (Real.pi/10 + 0)) :=
    cat_const (fun x : ℝ => catF (5*x)/5 - catF x + catF (Real.pi/5 - x)
      - catF (Real.pi/5 + x) + catF (Real.pi/10 + x) - catF (Real.pi/10 - x)
      + Real.pi/5 * (catL (Real.pi/5 + x) - catL (Real.pi/5 - x))
      + Real.pi/10 * (catL (Real.pi/10 - x) - catL (Real.pi/10 + x))) 0 (Real.pi/20)
      (by positivity) hcont hder
  have hF0 : catF 0 = 0 := by
    unfold catF
    rw [Real.tan_zero, catT_zero]
  have hF1 : catF (Real.pi/4) = catT 1 := by
    unfold catF
    rw [Real.tan_pi_div_four]
  have hL1 : catL (Real.pi/4) = 0 := by
    unfold catL
    rw [Real.tan_pi_div_four, Real.log_one]
  have r1 : 5*(Real.pi/20) = Real.pi/4 := by ring
  have r2 : Real.pi/5 - Real.pi/20 = 3*Real.pi/20 := by ring
  have r3 : Real.pi/5 + Real.pi/20 = Real.pi/4 := by ring
  have r4 : Real.pi/10 + Real.pi/20 = 3*Real.pi/20 := by ring
  have r5 : Real.pi/10 - Real.pi/20 = Real.pi/20 := by ring
  have r6 : (5:ℝ)*0 = 0 := by ring
  simp only [r1, r2, r3, r4, r5, r6, sub_zero, add_zero, hF0, hF1, hL1] at h
  linear_combination h/2

theorem cat_fib (p q : ℝ) (hp : p^2 = p+1) (hq : q^2 = 1-q) (hpq : p - q = 1) (n : ℕ) :
    (((Nat.fib (2*n) : ℕ):ℝ) + ((Nat.fib (2*n+2) : ℕ):ℝ) = p^(2*n+1) - q^(2*n+1)) ∧
    (((Nat.fib (2*n+1) : ℕ):ℝ) + ((Nat.fib (2*n+3) : ℕ):ℝ) = p^(2*n+2) + q^(2*n+2)) := by
  induction n with
  | zero =>
    have f0 : Nat.fib (2*0) = 0 := by rfl
    have f1 : Nat.fib (2*0+1) = 1 := by rfl
    have f2 : Nat.fib (2*0+2) = 1 := by rfl
    have f3 : Nat.fib (2*0+3) = 2 := by rfl
    constructor
    · rw [f0, f2]
      push_cast
      linear_combination -hpq
    · rw [f1, f3]
      push_cast
      linear_combination -hp - hq - hpq
  | succ k ih =>
    obtain ⟨a, b⟩ := ih
    have g2 : Nat.fib (2*k+2) = Nat.fib (2*k) + Nat.fib (2*k+1) := Nat.fib_add_two
    have g3 : Nat.fib (2*k+3) = Nat.fib (2*k+1) + Nat.fib (2*k+2) := Nat.fib_add_two
    have g4 : Nat.fib (2*k+4) = Nat.fib (2*k+2) + Nat.fib (2*k+3) := Nat.fib_add_two
    have g5 : Nat.fib (2*k+5) = Nat.fib (2*k+3) + Nat.fib (2*k+4) := Nat.fib_add_two
    have g2' : ((Nat.fib (2*k+2) : ℕ):ℝ) = (Nat.fib (2*k) : ℕ) + (Nat.fib (2*k+1) : ℕ) := by
      exact_mod_cast g2
    have g3' : ((Nat.fib (2*k+3) : ℕ):ℝ) = (Nat.fib (2*k+1) : ℕ) + (Nat.fib (2*k+2) : ℕ) := by
      exact_mod_cast g3
    have g4' : ((Nat.fib (2*k+4) : ℕ):ℝ) = (Nat.fib (2*k+2) : ℕ) + (Nat.fib (2*k+3) : ℕ) := by
      exact_mod_cast g4
    have g5' : ((Nat.fib (2*k+5) : ℕ):ℝ) = (Nat.fib (2*k+3) : ℕ) + (Nat.fib (2*k+4) : ℕ) := by
      exact_mod_cast g5
    have A : ((Nat.fib (2*k+2) : ℕ):ℝ) + ((Nat.fib (2*k+4) : ℕ):ℝ) = p^(2*k+3) - q^(2*k+3) := by
      linear_combination g2' + g4' + a + b - p^(2*k+1)*hp + q^(2*k+1)*hq
    have B : ((Nat.fib (2*k+3) : ℕ):ℝ) + ((Nat.fib (2*k+5) : ℕ):ℝ) = p^(2*k+4) + q^(2*k+4) := by
      linear_combination g3' + g5' + b + A - p^(2*k+2)*hp - q^(2*k+2)*hq
    have i1 : 2*(k+1) = 2*k+2 := by ring
    rw [i1]
    exact ⟨A, B⟩

theorem catB_summable (z : ℝ) (h0 : 0 ≤ z) (h1 : z < 1) :
    Summable (fun n : ℕ => catb n * z^(2*n+1) / (2*(n:ℝ)+1)) := by
  have hg : Summable (fun n : ℕ => (z^2)^n) :=
    summable_geometric_of_lt_one (by positivity) (by nlinarith)
  refine Summable.of_nonneg_of_le (fun n => ?_) (fun n => ?_) hg
  · have := catb_nonneg n
    positivity
  · have hb := catb_nonneg n
    have hn : (0:ℝ) ≤ n := Nat.cast_nonneg n
    calc catb n * z^(2*n+1) / (2*(n:ℝ)+1) ≤ catb n * z^(2*n+1) :=
          div_le_self (by positivity) (by linarith)
      _ = catb n * ((z^2)^n * z) := by rw [pow_succ, pow_mul]
      _ ≤ 1 * (z^2)^n :=
          mul_le_mul (catb_le n) (mul_le_of_le_one_right (by positivity) h1.le)
            (by positivity) zero_le_one
      _ = (z^2)^n := one_mul _

theorem cat_main_sum (u v : ℝ) (hu0 : 0 ≤ u) (hu1 : u < 1) (hv0 : 0 ≤ v) (hv1 : v < 1)
    (hF : ∀ n : ℕ, ((Nat.fib (2*n) : ℕ):ℝ) + ((Nat.fib (2*n+2) : ℕ):ℝ)
      = (2*u)^(2*n+1) - (2*v)^(2*n+1)) :
    HasSum (fun x_n : ℕ => (((((Nat.fib ((2 * x_n))) : ℕ) : ℝ) + (((Nat.fib (((2 * x_n) + 2))) : ℕ) : ℝ)) / (((((2 : ℝ) * ((x_n : ℕ) : ℝ)) + (1 : ℝ)) ^ (2 : ℕ)) * (((Nat.choose ((2 * x_n)) (x_n)) : ℕ) : ℝ))))
      (2 * catB u - 2 * catB v) := by
  have alg : ∀ A D c U V : ℝ, (2*A*U - 2*A*V)/(D^2*c)
      = 2*(A/(D*c)*U/D) - 2*(A/(D*c)*V/D) := by
    intro A D c U V
    ring
  have h : HasSum (fun n : ℕ => 2 * (catb n * u^(2*n+1) / (2*(n:ℝ)+1))
      - 2 * (catb n * v^(2*n+1) / (2*(n:ℝ)+1))) (2 * catB u - 2 * catB v) :=
    ((catB_summable u hu0 hu1).hasSum.mul_left 2).sub ((catB_summable v hv0 hv1).hasSum.mul_left 2)
  have e : (fun x_n : ℕ => (((((Nat.fib ((2 * x_n))) : ℕ) : ℝ) + (((Nat.fib (((2 * x_n) + 2))) : ℕ) : ℝ)) / (((((2 : ℝ) * ((x_n : ℕ) : ℝ)) + (1 : ℝ)) ^ (2 : ℕ)) * (((Nat.choose ((2 * x_n)) (x_n)) : ℕ) : ℝ))))
      = fun n : ℕ => 2 * (catb n * u^(2*n+1) / (2*(n:ℝ)+1))
      - 2 * (catb n * v^(2*n+1) / (2*(n:ℝ)+1)) := by
    funext n
    have h4 : (2:ℝ)^(2*n) = 4^n := by
      rw [pow_mul]
      norm_num
    have hz : ∀ z : ℝ, (2*z)^(2*n+1) = 2*4^n*z^(2*n+1) := by
      intro z
      rw [mul_pow, pow_succ (2:ℝ) (2*n), h4]
      ring
    rw [hF n, hz u, hz v]
    unfold catb
    exact alg _ _ _ _ _
  rw [e]
  exact h

theorem cat_tan_half (h : ℝ) (hc : Real.cos h ≠ 0) :
    Real.tan h * Real.sin (2*h) = 1 - Real.cos (2*h) := by
  have e : Real.sin h / Real.cos h * (2 * Real.sin h * Real.cos h) = 2 * Real.sin h^2 := by
    field_simp
  rw [Real.tan_eq_sin_div_cos, Real.sin_two_mul, Real.cos_two_mul]
  linear_combination e + 2 * Real.sin_sq_add_cos_sq h

theorem cat_ratio (w C t1 t3 : ℝ) (hw : w^2 = 5) (hC : C^2 = (5-w)/8)
    (ht1 : t1 * ((w-1)/4) = 1 - C*(w+1)/2) (ht3 : t3 * ((1+w)/4) = 1 - C)
    (hw2 : 2 < w) (hd : 10 - (6-2*w)*C ≠ 0) (h3 : t3 ≠ 0) :
    (10 + (6-2*w)*C) / (10 - (6-2*w)*C) = t1 / t3^3 := by
  have h1 : (1-C)^3 = ((23-3*w) - (29-w)*C)/8 := by linear_combination (3 - C)*hC
  have h2 : (10+(6-2*w)*C)*((23-3*w)-(29-w)*C) = (75+33*w) - (122+54*w)*C := by
    linear_combination (-(6-2*w)*(29-w))*hC + (w/4 - 37/4 + 6*C)*hw
  have h3' : (10-(6-2*w)*C)*(1 - C*(w+1)/2) = (15+3*w)/2 - (11+3*w)*C := by
    linear_combination ((3-w)*(w+1))*hC + ((w-7)/8)*hw
  have h4 : ((1+w)/4)^3 = (2+w)/8 := by linear_combination ((w+3)/64)*hw
  have h5 : ((75+33*w) - (122+54*w)*C)/8*((w-1)/4)
      = ((15+3*w)/2 - (11+3*w)*C)*((2+w)/8) := by
    linear_combination (27/32 - 42/32*C)*hw
  have core : (10+(6-2*w)*C)*(1-C)^3*((w-1)/4)
      = (1 - C*(w+1)/2)*(10-(6-2*w)*C)*((1+w)/4)^3 := by
    linear_combination (10+(6-2*w)*C)*((w-1)/4)*h1 + ((w-1)/32)*h2 + h5
      - ((1+w)/4)^3*h3' - ((15+3*w)/2 - (11+3*w)*C)*h4
  have hv : (w-1)/4 ≠ 0 := by
    have : 0 < (w-1)/4 := by linarith
    exact this.ne'
  have hu : (1+w)/4 ≠ 0 := by
    have : 0 < (1+w)/4 := by linarith
    exact this.ne'
  rw [div_eq_div_iff hd (pow_ne_zero 3 h3)]
  refine mul_right_cancel₀ (mul_ne_zero hv (pow_ne_zero 3 hu)) ?_
  calc (10 + (6-2*w)*C) * t3^3 * ((w-1)/4 * ((1+w)/4)^3)
      = (10 + (6-2*w)*C) * (t3*((1+w)/4))^3 * ((w-1)/4) := by ring
    _ = (t1*((w-1)/4)) * (10-(6-2*w)*C) * ((1+w)/4)^3 := by rw [ht3, ht1]; exact core
    _ = t1 * (10 - (6-2*w)*C) * ((w-1)/4 * ((1+w)/4)^3) := by ring

end Helpers_1912_03_01_1

open Helpers_1912_03_01_1

theorem claim_1912_03_01_1  :
    (∀ x_n : ℕ, (((((2 : ℝ) * ((x_n : ℕ) : ℝ)) + (1 : ℝ)) ^ (2 : ℕ)) * (((Nat.choose ((2 * x_n)) (x_n)) : ℕ) : ℝ)) ≠ 0) ∧
    (Summable (fun x_n : ℕ => (((((Nat.fib ((2 * x_n))) : ℕ) : ℝ) + (((Nat.fib (((2 * x_n) + 2))) : ℕ) : ℝ)) / (((((2 : ℝ) * ((x_n : ℕ) : ℝ)) + (1 : ℝ)) ^ (2 : ℕ)) * (((Nat.choose ((2 * x_n)) (x_n)) : ℕ) : ℝ))))) ∧
    (0 ≤ ((50 : ℝ) - ((22 : ℝ) * (Real.sqrt (5 : ℝ))))) ∧
    (((10 : ℝ) - (Real.sqrt ((50 : ℝ) - ((22 : ℝ) * (Real.sqrt (5 : ℝ)))))) ≠ 0) ∧
    (0 < (((10 : ℝ) + (Real.sqrt ((50 : ℝ) - ((22 : ℝ) * (Real.sqrt (5 : ℝ)))))) / ((10 : ℝ) - (Real.sqrt ((50 : ℝ) - ((22 : ℝ) * (Real.sqrt (5 : ℝ)))))))) ∧
    (((((5 : ℝ) / (8 : ℝ)) * (∑' x_n : ℕ, (((((Nat.fib ((2 * x_n))) : ℕ) : ℝ) + (((Nat.fib (((2 * x_n) + 2))) : ℕ) : ℝ)) / (((((2 : ℝ) * ((x_n : ℕ) : ℝ)) + (1 : ℝ)) ^ (2 : ℕ)) * (((Nat.choose ((2 * x_n)) (x_n)) : ℕ) : ℝ))))) + ((Real.pi / (8 : ℝ)) * (Real.log (((10 : ℝ) + (Real.sqrt ((50 : ℝ) - ((22 : ℝ) * (Real.sqrt (5 : ℝ)))))) / ((10 : ℝ) - (Real.sqrt ((50 : ℝ) - ((22 : ℝ) * (Real.sqrt (5 : ℝ)))))))))) = Ramanujan.catalan) := by
  have hpi := Real.pi_pos
  have hw := cat_w
  have hwn : 0 ≤ Real.sqrt 5 := Real.sqrt_nonneg 5
  have hw2 : 2 < Real.sqrt 5 := by nlinarith
  have hw3 : Real.sqrt 5 < 9/4 := by nlinarith
  obtain ⟨C, hCdef⟩ : ∃ C : ℝ, C = Real.sin (Real.pi/5) := ⟨_, rfl⟩
  have hC : C^2 = (5 - Real.sqrt 5)/8 := by
    rw [hCdef]
    exact cat_sinsq1
  have hC0 : 0 < C := by
    rw [hCdef]
    exact Real.sin_pos_of_pos_of_lt_pi (by linarith) (by linarith)
  have hC1 : C ≤ 1 := by
    rw [hCdef]
    exact Real.sin_le_one _
  have s3 : Real.sin (3*Real.pi/10) = (1 + Real.sqrt 5)/4 := by
    rw [show 3*Real.pi/10 = Real.pi/2 - Real.pi/5 by ring, Real.sin_pi_div_two_sub, Real.cos_pi_div_five]
  have k3 : Real.cos (3*Real.pi/10) = C := by
    rw [show 3*Real.pi/10 = Real.pi/2 - Real.pi/5 by ring, Real.cos_pi_div_two_sub, hCdef]
  have s1 : Real.sin (Real.pi/10) = (Real.sqrt 5 - 1)/4 := by
    rw [show Real.pi/10 = Real.pi/2 - 2*(Real.pi/5) by ring, Real.sin_pi_div_two_sub, cat_cos2]
  have k1 : Real.cos (Real.pi/10) = C*(Real.sqrt 5 + 1)/2 := by
    rw [show Real.pi/10 = Real.pi/2 - 2*(Real.pi/5) by ring, Real.cos_pi_div_two_sub, Real.sin_two_mul, Real.cos_pi_div_five, hCdef]
    ring
  have ht1p : 0 < Real.tan (Real.pi/20) :=
    Real.tan_pos_of_pos_of_lt_pi_div_two (by linarith) (by linarith)
  have ht3p : 0 < Real.tan (3*Real.pi/20) :=
    Real.tan_pos_of_pos_of_lt_pi_div_two (by linarith) (by linarith)
  have ht1 := cat_tan_half (Real.pi/20)
    (Real.cos_pos_of_mem_Ioo ⟨by linarith, by linarith⟩).ne'
  rw [show 2*(Real.pi/20) = Real.pi/10 by ring, s1, k1] at ht1
  have ht3 := cat_tan_half (3*Real.pi/20)
    (Real.cos_pos_of_mem_Ioo ⟨by linarith, by linarith⟩).ne'
  rw [show 2*(3*Real.pi/20) = 3*Real.pi/10 by ring, s3, k3] at ht3
  have hX0 : 0 ≤ (6 - 2*Real.sqrt 5)*C := mul_nonneg (by linarith) hC0.le
  have hX1 : (6 - 2*Real.sqrt 5)*C ≤ (6 - 2*Real.sqrt 5)*1 :=
    mul_le_mul_of_nonneg_left hC1 (by linarith)
  have hd : 0 < 10 - (6 - 2*Real.sqrt 5)*C := by linarith
  have hn : 0 < 10 + (6 - 2*Real.sqrt 5)*C := by linarith
  have hsq : (50:ℝ) - 22*Real.sqrt 5 = ((6 - 2*Real.sqrt 5)*C)^2 := by
    linear_combination (-(6 - 2*Real.sqrt 5)^2)*hC - (11/2 - Real.sqrt 5/2)*hw
  have hs : Real.sqrt ((50:ℝ) - 22*Real.sqrt 5) = (6 - 2*Real.sqrt 5)*C := by
    rw [hsq, Real.sqrt_sq hX0]
  have hR := cat_ratio (Real.sqrt 5) C _ _ hw hC ht1 ht3 hw2 hd.ne' ht3p.ne'
  have hF : ∀ n : ℕ, ((Nat.fib (2*n) : ℕ):ℝ) + ((Nat.fib (2*n+2) : ℕ):ℝ)
      = (2*((1 + Real.sqrt 5)/4))^(2*n+1) - (2*((Real.sqrt 5 - 1)/4))^(2*n+1) := by
    intro n
    exact (cat_fib (2*((1 + Real.sqrt 5)/4)) (2*((Real.sqrt 5 - 1)/4))
      (by linear_combination hw/4) (by linear_combination hw/4) (by ring) n).1
  have hS := cat_main_sum ((1 + Real.sqrt 5)/4) ((Real.sqrt 5 - 1)/4)
    (by linarith) (by linarith) (by linarith) (by linarith) hF
  have b3 := catB_eq (3*Real.pi/10) (by linarith) (by linarith)
  rw [s3, show 3*Real.pi/10/2 = 3*Real.pi/20 by ring] at b3
  have b1 := catB_eq (Real.pi/10) (by linarith) (by linarith)
  rw [s1, show Real.pi/10/2 = Real.pi/20 by ring] at b1
  have hlog : Real.log ((10 + (6 - 2*Real.sqrt 5)*C) / (10 - (6 - 2*Real.sqrt 5)*C))
      = catL (Real.pi/20) - 3 * catL (3*Real.pi/20) := by
    rw [hR, Real.log_div ht1p.ne' (pow_ne_zero 3 ht3p.ne'), Real.log_pow]
    unfold catL
    push_cast
    ring
  refine ⟨?_, hS.summable, ?_, ?_, ?_, ?_⟩
  · intro n
    exact mul_ne_zero (pow_ne_zero 2 (by positivity)) (cat_c_pos n).ne'
  · rw [hsq]
    exact sq_nonneg _
  · rw [hs]
    exact hd.ne'
  · rw [hs]
    exact div_pos hn hd
  · rw [hS.tsum_eq, hs, hlog, b3, b1, catT_one]
    linear_combination (5/2) * catD
