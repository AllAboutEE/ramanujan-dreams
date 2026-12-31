import time

import pytest

from ramanujan.checker import check
from ramanujan.formula import FormulaError, latex, parse


def claim(lhs, relation, rhs, *parameters, modulus=None, tolerance=None):
    return {
        "lhs": lhs, "relation": relation, "rhs": rhs, "modulus": modulus, "tolerance": tolerance,
        "parameters": [dict(zip(("name", "kind", "low", "high"), p)) for p in parameters],
    }


Q = ("q", "real", 0.05, 0.7)
N = ("n", "integer", 0, 200)
RR = "Sum(q^(n^2)/qpoch(q,q,n), n, 0, inf)"
# Partitions into different parts, written through ordinary partitions and Euler's pentagonal numbers.
DISTINCT = ("Sum((-1)^k*partitions(5*m+{r}-k*(3*k-1)), k, -floor((sqrt(60*m+{s})-1)/6), "
            "floor((sqrt(60*m+{s})+1)/6))")
M = ("m", "integer", 0, 80)
PI_SERIES = "2*sqrt(2)/9801*Sum(factorial(4*k)*({c}+26390*k)/(factorial(k)^4*396^(4*k)), k, 0, inf)"

TRUE = {
    "rogers-ramanujan": claim(RR, "==", "Prod(1/((1-q^(5*n+1))*(1-q^(5*n+4))), n, 0, inf)", Q),
    "1/pi": claim("1/pi", "==", PI_SERIES.format(c=1103)),
    "p(5n+4)": claim("partitions(5*n+4)", "mod", "0", N, modulus=5),
    "different parts of 5m+3 are even": claim(DISTINCT.format(r=3, s=37), "mod", "0", M, modulus=2),
    "golden fraction": claim("golden", "==", "ContFrac(1, 1, 1, k)"),
    "basel, a slow series": claim("Sum(1/n^2, n, 1, inf)", "==", "pi^2/6"),
    "alternating": claim("Sum((-1)^n/(2*n+1)^2, n, 0, inf)", "==", "catalan"),
    "gaussian integral": claim("Integral(exp(-x^2), x, 0, inf)", "==", "sqrt(pi)/2"),
    "nested radical value": claim("sqrt(1+2*sqrt(1+3*sqrt(16)))", "<", "3"),
    "near-integer": claim("exp(pi*sqrt(163))", "~=", "640320^3+744", tolerance=1e-25),
    "inequality": claim("partitions(n)", "<", "exp(pi*sqrt(2*n/3))", ("n", "integer", 1, 300)),
    "tan fraction": claim("tanh(1/x)", "==", "ContFrac(0, x^0/x^0, (2*k-1)*x, k)",
                          ("x", "real", 0.5, 3)),
}

FALSE = {
    "rogers-ramanujan": claim(RR, "==", "Prod(1/((1-q^(5*n+1))*(1-q^(5*n+3))), n, 0, inf)", Q),
    "1/pi": claim("1/pi", "==", PI_SERIES.format(c=1104)),
    "p(5n+3)": claim("partitions(5*n+3)", "mod", "0", N, modulus=5),
    "different parts of 5m+2 are even": claim(DISTINCT.format(r=2, s=25), "mod", "0", M, modulus=2),
    "near-integer is not equal": claim("exp(pi*sqrt(163))", "==", "640320^3+744"),
    "basel": claim("Sum(1/n^2, n, 1, inf)", "==", "pi^2/6.0001"),
    "approximation": claim("pi", "~=", "22/7", tolerance=1e-4),
    "inequality": claim("n^2", "<", "2^n", ("n", "integer", 5, 5), ("m", "integer", 1, 3))
    | {"lhs": "n^2+m", "rhs": "2^n-6"},
}


@pytest.mark.parametrize("name", TRUE)
def test_true_claims_survive(name):
    result = check(TRUE[name])
    assert result["verdict"] == "survived", result


@pytest.mark.parametrize("name", FALSE)
def test_false_claims_are_refuted(name):
    result = check(FALSE[name])
    assert result["verdict"] == "refuted", result
    assert result["counterexample"]


@pytest.mark.parametrize("body", ["1/n", "(-1)^n", "n", "1/(n*log(n+1))", "sin(n)"])
def test_divergent_sums_are_inconclusive(body):
    for value in ("-1/12", "1/2", "euler_gamma"):
        result = check(claim(f"Sum({body}, n, 1, inf)", "==", value))
        assert result["verdict"] == "inconclusive", result


@pytest.mark.parametrize("item", [
    claim("x+1", "==", "1+x", ("x", "real", 0, 1)),
    claim("3^3+4^3+5^3", "==", "6^3"),
    claim("pi", "~=", "3", tolerance=0.1),
])
def test_trivial_claims(item):
    assert check(item)["verdict"] == "trivial"


@pytest.mark.parametrize("text", [
    "__import__('os')", "().__class__", "open('x')", "[1 for i in 1]", "'a'*9", "lambda: 1",
    "pi.real", "x if 1 else 2", "Sum(1, pi, 1, 2)", "sqrt(x=1)", "y", "1" * 700, "(" * 300, "True",
    "ContFrac(1,1)", "", "a:=1",
])
def test_hostile_or_malformed_text_is_rejected(text):
    with pytest.raises(FormulaError):
        parse(text)
    result = check(claim(text, "==", "1"))
    assert result["verdict"] == "inconclusive"


def test_huge_numbers_do_not_hang():
    start = time.time()
    assert check(claim("9^9^9^9", "==", "1"), time_limit=5)["verdict"] != "survived"
    assert check(claim("partitions(10^9)", "==", "1"), time_limit=5)["verdict"] == "inconclusive"
    assert time.time() - start < 15


def test_slow_claims_are_stopped():
    inner = "Sum(Sum(Sum(1/(a*b*c+1), a, 1, 9999), b, 1, 9999), c, 1, 9999)"
    start = time.time()
    result = check(claim(inner, "==", "1"), time_limit=3)
    assert result["verdict"] == "inconclusive" and "longer than" in result["reason"]
    assert time.time() - start < 6


def test_checker_process_cannot_see_the_environment(monkeypatch):
    import subprocess
    seen = {}
    real = subprocess.run
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: seen.update(k) or real(*a, **k))
    check(claim("1", "==", "1"))
    assert seen["env"] == {}


@pytest.mark.parametrize("text,expected", [
    ("a-(b-c)", r"a - \left(b - c\right)"),
    ("(a+b)^2", r"\left(a + b\right)^{2}"),
    ("a/(b+1)", r"\frac{a}{b + 1}"),
    ("(a/b)^2", r"\left(\frac{a}{b}\right)^{2}"),
    ("(-1)^a", r"\left(-1\right)^{a}"),
    ("(a^b)^c", r"\left(a^{b}\right)^{c}"),
])
def test_latex_keeps_the_meaning(text, expected):
    assert latex(parse(text, "abc")) == expected


def test_signs_and_floors_stay_exact():
    from ramanujan.formula import Evaluator, parse
    value = lambda text: Evaluator().value(parse(text), {})
    assert value("(-1)^(-3)") == -1 and value("1^(-7)") == 1 and value("floor(sqrt(37))") == 6
    assert all(isinstance(value(t), int) for t in ("(-1)^(-3)", "floor(sqrt(37))"))
