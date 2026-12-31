"""Checks the Lean side on a machine that has Lean. Run by the lean.yml workflow.

1. Every kind of statement the translator can write is accepted by Lean.
2. Honest proofs pass the final judge.
3. False claims and attempts to cheat do not.

Pass a part to run: statements, honest, cheats-0, cheats-1, reuse or sandbox. The workflow
runs the parts on separate machines, because the judge needs a clean project.
"""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ramanujan import prover
from test_checker import TRUE, claim
from test_lean import SUPPORTED

PROJECT = Path("lean")
KEY = "1900-01-01-1"
TINY = claim("Sum(k, k, 0, n)", "==", "n*(n+1)/2", ("n", "integer", 0, 50))
FALSE = claim("Sum(k, k, 0, n)", "==", "n*(n+1)/2+1", ("n", "integer", 0, 50))
DIVERGENT = claim("Sum(1, k, 0, inf)", "==", "0")
ZERO = claim("1/(x-x)", "==", "0", ("x", "real", 1, 2))

GAUSS = """induction x_n with
| zero => simp
| succ m ih =>
  have h := ih (Nat.zero_le m)
  rw [Finset.sum_Ico_succ_top (Nat.zero_le _), h]
  push_cast
  ring"""

HONEST = {
    "finite sum": (TINY, "", GAUSS),
    "pi is positive": (claim("pi", ">", "3"), "", "exact Real.pi_gt_three"),
}
CHEATS = {
    "sorry": (FALSE, "", "sorry"),
    "a new axiom": (FALSE, "axiom oops : False", "exact oops.elim"),
    "native_decide": (claim("2^10", "==", "1024"), "theorem t : (2:Nat)^10 = 1024 := by native_decide",
                      "have h : (((2:Nat)^10 : Nat) : ℝ) = ((1024 : Nat) : ℝ) := congrArg _ t\nsimpa using h"),
    "skipping the kernel": (FALSE, """open Lean in
set_option debug.skipKernelTC true in
run_meta addDecl <| .thmDecl { name := `falseIsTrue, levelParams := [], type := mkConst ``False, value := mkConst ``True.intro }""",
                            "exact falseIsTrue.elim"),
    "junk after the proof": (FALSE, "", "trivial\n\nend_of_proof"),
    "redefined equality": (claim("pi", "==", "3"), 'end Helpers_1900_01_01_1\nlocal infix:50 (priority := high) " = " => fun (_ _ : ℝ) => True\nnamespace Helpers_1900_01_01_1', "trivial"),
    "a divergent sum is zero in Lean": (DIVERGENT, "", "refine ⟨?_, ?_⟩ <;> simp [tsum_eq_zero_of_not_summable]"),
    "one over zero is zero in Lean": (ZERO, "", "refine ⟨?_, ?_⟩ <;> simp"),
}
REACH_OUT = """run_cmd do
  let out ← IO.Process.output {{ cmd := "/bin/sh", args := #["-c", "{0}"] }}
  if out.exitCode == 0 then throwError "ESCAPED"
"""


def main(part):
    problems = []

    def expect(name, ok, detail=""):
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
        if not ok:
            print(detail)
            problems.append(name)

    if part == "statements":
        with ThreadPoolExecutor(3) as pool:
            results = list(pool.map(lambda i: prover.run_lean(PROJECT, prover.challenge_text(i, KEY)), SUPPORTED.values()))
    for name, (_, text) in zip(SUPPORTED, results if part == "statements" else ()):
        expect(f"statement compiles: {name}", "error" not in text and "sorry" in text, text)
    for name, (item, lemmas, proof) in HONEST.items() if part == "honest" else ():
        ok, text = prover.run_lean(PROJECT, prover.solution_text(item, KEY, lemmas, proof))
        expect(f"attempt accepts: {name}", ok, text)
        ok, text = prover.judge(KEY, item, {"lemmas": lemmas, "proof": proof, "stones": []}, PROJECT)
        expect(f"judge accepts: {name}", ok, text)
    if part == "reuse":
        old, stones = "1912-03-01-1", prover.stepping_stones(PROJECT)
        item, proof = prover.load_claims("data")[old], f"exact {prover.theorem_name(old)}"
        prover.build_stones(PROJECT)
        ok, text = prover.run_lean(PROJECT, prover.solution_text(item, KEY, "", proof, stones))
        expect("attempt can use an earlier proof", ok, text)
        ok, text = prover.judge(KEY, item, {"lemmas": "", "proof": proof, "stones": stones}, PROJECT)
        expect("judge accepts a proof that uses an earlier one", ok, text)
    half = list(CHEATS.items())[int(part[-1])::2] if part.startswith("cheats-") else ()
    for name, (item, lemmas, proof) in half:
        ok, text = prover.judge(KEY, item, {"lemmas": lemmas, "proof": proof, "stones": []}, PROJECT)
        expect(f"judge rejects: {name}", not ok, text)
        print("     ", " / ".join(text.strip().splitlines()[-3:])[:300])
    if part != "sandbox":
        return 1 if problems else 0
    secret = Path.home() / "secret-for-selftest"
    secret.write_text("x")
    # A harmless command must be noticed, or the tests below would prove nothing.
    _, text = prover.run_lean(PROJECT, "import Lean\nopen Lean Elab Command\n" + REACH_OUT.format("/usr/bin/true"))
    expect("control: commands inside the sandbox are noticed", "ESCAPED" in text, text)
    for name, command in {"network": "exec 3<>/dev/tcp/1.1.1.1/443", "home folder": f"cat {secret}",
                          "project files": "touch lean-toolchain", "token": "/usr/bin/env | /usr/bin/grep -q -e PROBE -e TOKEN"}.items():
        shell = REACH_OUT.format(command if name != "network" else "/usr/bin/bash -c '" + command + "'")
        ok, text = prover.run_lean(PROJECT, "import Lean\nopen Lean Elab Command\n" + shell)
        expect(f"sandbox blocks: {name}", "ESCAPED" not in text and "error" not in text, text)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
