import json

import pytest

from ramanujan import prover
from ramanujan.lean import Untranslatable, is_translatable, statement
from ramanujan.llm import BudgetExceeded
from ramanujan.models import ProofAttempt
from test_checker import TRUE, claim

N, X = ("n", "integer", 1, 9), ("x", "real", 0.1, 0.9)
SUPPORTED = {
    **{k: v for k, v in TRUE.items() if k not in ("gaussian integral", "near-integer", "different parts of 5m+3 are even")},
    "catalan fraction": claim("catalan", "==", "pi/8*log(2+sqrt(3))+(3/4)/ContFrac(2,-2*k*(2*k-1)^3,10*k^2+7*k+2,k)"),
    "partial sums": claim("catalan-3/8*Sum(1/((2*n+1)^2*binomial(2*n,n)),n,0,N-1)", "<", "1", ("N", "integer", 1, 9)),
    "negative powers": claim("Sum(2^(1-2*k)/k, k, 1, inf)", ">", "0"),
    "triangular powers": claim("Sum(x^(n*(n+1)/2), n, 0, inf)", ">=", "1", X),
    "real powers": claim("x^(1/3)+cbrt(x)+n^(1/2)", ">", "0", X, N),
    "functions": claim("sin(x)+cos(x)+tan(x)+asin(x)+acos(x)+atan(x)+sinh(x)+cosh(x)+tanh(x)+exp(-x)+log(x)+abs(x-1)+floor(x)+gamma(x)", ">", "0", X),
    "whole functions": claim("factorial(n)+binomial(2*n,n)+partitions(n)+sigma(n)+sigma(n,3)+fibonacci(n)+gcd(n,6)+n%5", ">", "0", N),
    "constants": claim("e+golden+euler_gamma+zeta(3)", ">", "0"),
    "infinite q-product": claim("qpoch(x,x)*Prod(1+x^k,k,1,inf)", ">", "0", X),
    "signed congruence": claim("(-1)^n*partitions(n)-n", "mod", "n-partitions(n)", N, modulus=2),
    "nested sums": claim("Sum(Sum(j*k, j, 0, k), k, 0, n)", ">=", "0", N),
}


def test_supported_claims_translate():
    for name, item in SUPPORTED.items():
        assert is_translatable(item), name


@pytest.mark.parametrize("item", [
    TRUE["gaussian integral"], TRUE["near-integer"], claim("besselj(0,x)", "<", "1", X),
    claim("n", ">", "-9", ("n", "integer", -3, 3)), claim("factorial(n-5)", ">", "0", N),
    claim("λ", ">", "0", ("λ", "real", 1, 2)), claim("x^2", "mod", "0", X, modulus=5),
])
def test_unsupported_claims_are_refused(item):
    assert not is_translatable(item)


def test_side_conditions_are_stated():
    text = statement(claim("Sum(1/(x-n), n, 0, inf)", "==", "log(x-1)+sqrt(x-1)", X))
    assert "Summable" in text and "≠ 0" in text and "0 < (x_x - (1 : ℝ))" in text and "0 ≤ (x_x" in text
    assert "∀ x_n : ℕ, (x_x - ((x_n : ℕ) : ℝ)) ≠ 0" in text


def test_whole_number_subtraction_never_wraps():
    # 0 - 1 is 0 for natural numbers in Lean, so n - 1 needs care when n can be 0.
    low = claim("Sum(k, k, 0, n-2)", ">=", "0", ("n", "integer", 0, 9))
    with pytest.raises(Untranslatable):
        statement(low)
    assert "((x_n) - (1))" in statement(claim("2^(n-1)", ">", "0", N))
    assert ": ℤ)" in statement(claim("2^(n-1)", ">", "0", ("n", "integer", 0, 9)))


def test_only_the_formula_sets_the_statement():
    item = claim("pi", ">", "3")
    text = prover.solution_text(item, "1912-03-01-2", "lemma a : True := trivial", "exact Real.pi_gt_three")
    assert "theorem claim_1912_03_01_2" in text and "Real.pi > (3 : ℝ)" in text
    assert text.endswith("  exact Real.pi_gt_three\n")


def day(date, *claims, problem=1):
    return {"date": date, "problem": {"number": problem}, "claims": [
        {**c, "link_to_problem": "yes", "meaning": "m", "result": {"verdict": v},
         "literature": {"status": s}} for c, v, s in claims]}


def test_picking():
    easy, long = claim("pi", ">", "3"), claim("pi+pi+pi+pi", ">", "3")
    days = [day("1912-03-01", (long, "survived", "known"), (easy, "refuted", None), (easy, "survived", "no match found"),
                (TRUE["near-integer"], "survived", "no match found")),
            day("1912-03-08", (easy, "survived", "known"), problem=2)]
    assert prover.pick(days, [], open_problem=1) == ["1912-03-01-3", "1912-03-01-1"]
    assert prover.pick(days, []) == ["1912-03-01-3"]
    assert prover.pick(days, [{"id": "1912-03-01-3", "proven": True}]) == []
    assert prover.pick(days, [{"id": "1912-03-01-3", "proven": False}] * 3) == []


class Pretend:
    def __init__(self, stop=False):
        self.stop, self.ledger = stop, type("L", (), {"this_run": 0.0, "path": "/nonexistent"})()

    def ask(self, *_):
        if self.stop:
            raise BudgetExceeded("limit")
        self.ledger.this_run += 0.5
        return ProofAttempt(plan="p", lemmas="", proof="simp", look_up=[]), []


@pytest.fixture
def project(tmp_path):
    (tmp_path / "lean/Ramanujan").mkdir(parents=True)
    (tmp_path / "lean/Ramanujan/Basic.lean").write_text("")
    (tmp_path / "lean/Proved").mkdir()
    return tmp_path / "lean"


def test_a_session_is_saved_only_when_verified(tmp_path, project, monkeypatch):
    claims = prover.all_claims([day("1912-03-01", (claim("pi", ">", "3"), "survived", None), (claim("e", ">", "2"), "survived", None))])
    replies = iter([(False, "error"), (True, ""), (True, "")])
    monkeypatch.setattr(prover, "run_lean", lambda *a: next(replies))
    report = prover.session(list(claims), claims, Pretend(), project, "prompt", tmp_path / "out", say=lambda *_: None)
    assert [(r["accepted"], r["rounds"], r["usd"]) for r in report] == [(True, 2, 1.0), (True, 1, 0.5)]
    entries = prover.save(tmp_path, project, claims, tmp_path / "out", {"1912-03-01-1": True, "1912-03-01-2": False})
    assert [e["proven"] for e in entries] == [True, False]
    assert (project / "Proved/P_1912_03_01_1.lean").exists() and not (project / "Proved/P_1912_03_01_2.lean").exists()
    assert "independent check" in json.loads((tmp_path / "proofs.jsonl").read_text().splitlines()[1])["note"]


def test_the_budget_ends_a_session(tmp_path, project):
    claims = prover.all_claims([day("1912-03-01", (claim("pi", ">", "3"), "survived", None))])
    assert prover.session(list(claims), claims, Pretend(stop=True), project, "p", tmp_path / "out", say=lambda *_: None) == []


def test_unexpected_solution_files_are_skipped(tmp_path):
    good = json.dumps({"lemmas": "", "proof": "x", "stones": ["../../evil", "P_1912_03_01_1"]})
    for name in ("1912-03-01-1", "1999-01-01-1", "..evil", "a"):
        (tmp_path / f"{name}.json").write_text(good)
    found = prover.read_solutions(tmp_path, {"1912-03-01-1": {}})
    assert list(found) == ["1912-03-01-1"] and found["1912-03-01-1"]["stones"] == ["P_1912_03_01_1"]


def test_answers_are_found_among_other_text():
    from ramanujan.llm import _find_answer
    good = json.dumps({"plan": "p", "lemmas": "a {b} \\frac{1}{2}", "proof": "simp", "look_up": []})
    for text in (good, f"```json\n{good}\n```", f"The set {{1, 2}} and \\frac{{1}}{{2}}.\n{good}\nDone }}",
                 f'{{"plan": "draft"}} then {good}', good.replace("\\n", "\n")):
        assert _find_answer(text, ProofAttempt).proof == "simp"
    assert _find_answer("no answer {", ProofAttempt) is None


def test_earlier_proofs_are_shown_without_their_proofs():
    text = open("lean/Proved/P_1912_03_01_1.lean").read()
    short = prover.outline(text)
    assert "theorem catT_one : Ramanujan.catalan = catT 1" in short and "theorem claim_1912_03_01_1" in short
    assert "linear_combination" not in short and len(short) < len(text) / 2
