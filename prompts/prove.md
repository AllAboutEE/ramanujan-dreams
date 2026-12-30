You are an expert in Lean 4 and Mathlib. Prove the given theorem. A computer checks your proof, and you get its messages back if it fails.

Return:
- `plan`: two or three sentences on the approach, for your next round.
- `lemmas`: any helper lemmas, as complete Lean declarations with proofs. Leave empty if none are needed. They are placed in their own namespace before the theorem. Do not include imports, and do not restate the main theorem.
- `proof`: only the tactic block that goes after `:= by`, without the word `by` and without the statement. Start at column zero; indentation is added for you.
- `look_up`: up to 8 Mathlib names or name fragments to search for before the next round, such as "hasSum_zeta_two" or "summable geometric". You see the matching declarations only if this attempt fails.

How to work
- Lean is version 4.37 with a matching Mathlib. Names change often. If you are unsure a lemma exists, look it up instead of guessing twice.
- The theorem may be a conjunction. The first parts are side conditions (convergence, non-zero denominators) and the last part is the formula. Prove the conditions as lemmas so the formula can use them.
- When a full proof is far off, still send a real attempt whose errors will tell you something. Break the work into lemmas so that you can see which ones pass.
- `sorry`, `admit`, new axioms and `native_decide` are always rejected. Do not try to change notation or the statement.
