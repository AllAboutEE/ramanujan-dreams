"""Numeric tests for claims.

`check(claim)` is the entry point. It runs the work in a separate process that
has a time limit and an empty environment, so a slow or hostile formula cannot
hang a run or see the API key.

Verdicts:
  refuted       a counterexample was found
  trivial       true, but says nothing (both sides are the same thing)
  inconclusive  could not be tested reliably
  survived      no counterexample found; this is not a proof
"""

import json
import random
import subprocess
import sys

import mpmath
from mpmath import mp, mpf

from .formula import (
    Evaluator, FormulaError, Undefined, Unreliable, is_plain_arithmetic, latex, normal_form, parse,
)

RELATIONS = ("==", "~=", "<", "<=", ">", ">=", "mod")
SYMBOLS = {"==": "=", "~=": r"\approx", "<": "<", "<=": r"\le", ">": ">", ">=": r"\ge"}
TIME_LIMIT = 60
DIGITS_NEEDED = 10
MAX_POINTS = 24
MAX_CONGRUENCE_POINTS = 200
LOOSEST_APPROXIMATION = 1e-2


def check(claim, time_limit=TIME_LIMIT):
    """Test one claim (a plain dict) and return a result dict."""
    try:
        done = subprocess.run(
            [sys.executable, "-I", "-m", "ramanujan.checker"],
            input=json.dumps(claim), capture_output=True, text=True,
            timeout=time_limit, env={},
        )
    except subprocess.TimeoutExpired:
        return _result("inconclusive", f"Checking took longer than {time_limit} seconds.",
                       shown=_safe_latex(claim))
    if done.returncode != 0:
        return _result("inconclusive", "The checker stopped unexpectedly.", shown=_safe_latex(claim))
    return json.loads(done.stdout)


def _result(verdict, reason, shown="", points=0, digits=None, counterexample=None):
    return {"verdict": verdict, "reason": reason, "latex": shown, "points": points,
            "digits": digits, "counterexample": counterexample}


def parse_claim(claim):
    names = [p["name"] for p in claim["parameters"]]
    if len(set(names)) != len(names) or len(names) > 3:
        raise FormulaError("too many or repeated variables")
    if claim["relation"] not in RELATIONS:
        raise FormulaError("unknown relation")
    return parse(claim["lhs"], names), parse(claim["rhs"], names)


def _safe_latex(claim):
    try:
        lhs, rhs = parse_claim(claim)
    except FormulaError:
        return ""
    if claim["relation"] == "mod":
        return rf"{latex(lhs)} \equiv {latex(rhs)} \pmod{{{int(claim['modulus'] or 0)}}}"
    return f"{latex(lhs)} {SYMBOLS[claim['relation']]} {latex(rhs)}"


def _points(parameters, limit):
    """Choose test points. The same claim always gets the same points."""
    if not parameters:
        return [{}]
    rng = random.Random(repr(parameters))
    axes = []
    for p in parameters:
        low, high = mpf(repr(p["low"])), mpf(repr(p["high"]))
        if not (mp.isfinite(low) and mp.isfinite(high)) or low > high:
            raise FormulaError(f"bad range for {p['name']}")
        if p["kind"] == "integer":
            first, last = int(mp.ceil(low)), int(mp.floor(high))
            if first > last:
                raise FormulaError(f"no whole numbers in the range for {p['name']}")
            values = list(range(first, min(last, first + limit - 1) + 1))
            if last > values[-1]:
                keep = values[: limit * 3 // 4]
                values = keep + sorted(rng.randint(keep[-1] + 1, last) for _ in range(limit // 4))
        elif low == high:
            values = [low]
        else:
            # Stay off the ends of the range, where formulas often blow up.
            values = [low + (high - low) * mpf(rng.randint(20, 980)) / 1000 for _ in range(limit)]
        axes.append((p["name"], values))
    if len(axes) == 1:
        return [{axes[0][0]: v} for v in axes[0][1]]
    corner = {name: values[0] for name, values in axes}
    return [corner] + [{name: rng.choice(values) for name, values in axes} for _ in range(limit - 1)]


def _measure(tree, env):
    """Compute a value twice, with different precision and depth.

    The difference between the two is an honest estimate of the error.
    """
    with mp.workdps(40):
        rough = Evaluator(depth=400).value(tree, env)
    with mp.workdps(55):
        fine = Evaluator(depth=1001).value(tree, env)
    if isinstance(rough, int) and isinstance(fine, int):
        return mp.convert(fine), mpf(0)
    return mp.convert(fine), abs(mp.convert(fine) - rough) + mpf(10) ** -50 * abs(fine)


def _show(env):
    return {k: str(v) if isinstance(v, int) else mp.nstr(v, 8) for k, v in env.items()}


def _where(env):
    return " at " + ", ".join(f"{k} = {v}" for k, v in _show(env).items()) if env else ""


def _run(claim):
    mp.dps = 55
    try:
        lhs, rhs = parse_claim(claim)
        shown = _safe_latex(claim)
        if claim["relation"] == "mod":
            return _congruence(claim, lhs, rhs, shown)
        points = _points(claim["parameters"], MAX_POINTS)
    except FormulaError as error:
        return _result("inconclusive", f"Not testable: {error}.")

    relation = claim["relation"]
    if normal_form(lhs) == normal_form(rhs):
        if relation in ("<", ">"):
            return _result("refuted", "Both sides are the same expression.", shown)
        return _result("trivial", "Both sides are the same expression.", shown)
    tolerance = None
    if relation == "~=":
        tolerance = mpf(repr(claim["tolerance"] or 0))
        if tolerance <= 0:
            return _result("inconclusive", "No accuracy was stated for the approximation.", shown)

    tested, skipped, worst, last_problem = 0, 0, None, ""
    for env in points:
        try:
            (left, left_error), (right, right_error) = _measure(lhs, env), _measure(rhs, env)
        except (Undefined, Unreliable) as problem:
            skipped, last_problem = skipped + 1, str(problem)
            continue
        scale = max(abs(left), abs(right))
        gap, error = abs(left - right), left_error + right_error
        if scale < mpf(10) ** -25:
            skipped, last_problem = skipped + 1, "both sides are practically zero"
            continue
        verdict = _judge(relation, left, right, gap, error, scale, tolerance)
        if verdict == "false":
            example = {"at": _show(env), "left": mp.nstr(left, 15), "right": mp.nstr(right, 15)}
            return _result("refuted", f"It fails{_where(env)}.", shown, tested + 1,
                           counterexample=example)
        if verdict == "unsure":
            skipped, last_problem = skipped + 1, "values were not accurate enough"
            continue
        tested += 1
        # Digits of agreement, limited by how well each side is known.
        seen = max(gap, error) if relation == "==" else gap
        ratio = seen / scale
        digits = 45 if ratio <= mpf(10) ** -45 else int(-mp.log10(ratio)) if ratio < 1 else 0
        worst = digits if worst is None else min(worst, digits)

    if tested == 0 or skipped > tested:
        return _result("inconclusive", f"Too few reliable test points: {last_problem}.", shown, tested)
    if is_plain_arithmetic(lhs) and is_plain_arithmetic(rhs):
        return _result("trivial", "This is plain arithmetic.", shown, tested)
    if relation == "~=" and tolerance > LOOSEST_APPROXIMATION:
        return _result("trivial", "The stated accuracy is too loose to mean much.", shown, tested)
    where = "at its only value" if not claim["parameters"] else f"at {tested} test points"
    digits = worst if relation in ("==", "~=") else None
    agree = f", agreeing to {digits} digits" if digits is not None else ""
    return _result("survived", f"No counterexample found {where}{agree}.", shown, tested, digits)


def _judge(relation, left, right, gap, error, scale, tolerance):
    if relation == "==":
        if gap > 1000 * error:
            return "false"
        return "true" if gap + error <= mpf(10) ** -DIGITS_NEEDED * scale else "unsure"
    if relation == "~=":
        if right == 0:
            return "unsure"
        off, blur = gap / abs(right), 10 * error / abs(right)
        if off - blur > tolerance:
            return "false"
        return "true" if off + blur <= tolerance else "unsure"
    if any(isinstance(v, mpmath.mpc) and abs(v.imag) > 10 * error for v in (left, right)):
        return "unsure"
    difference = mp.re(left) - mp.re(right)
    if abs(difference) <= 10 * error:
        exact_tie = gap == 0 and error == 0
        if exact_tie:
            return "true" if relation in ("<=", ">=") else "false"
        return "unsure"
    return "true" if (difference < 0) == (relation in ("<", "<=")) else "false"


def _congruence(claim, lhs, rhs, shown):
    modulus = claim["modulus"] or 0
    if not isinstance(modulus, int) or modulus < 2:
        return _result("inconclusive", "A congruence needs a modulus of at least 2.", shown)
    if not claim["parameters"] or any(p["kind"] != "integer" for p in claim["parameters"]):
        return _result("inconclusive", "A congruence needs whole-number variables.", shown)
    if normal_form(lhs) == normal_form(rhs):
        return _result("trivial", "Both sides are the same expression.", shown)
    tested, problem = 0, ""
    points = _points(claim["parameters"], MAX_CONGRUENCE_POINTS)
    for env in points:
        try:
            left, right = Evaluator().value(lhs, env), Evaluator().value(rhs, env)
        except (Undefined, Unreliable) as error:
            problem = str(error)
            continue
        if not isinstance(left, int) or not isinstance(right, int):
            problem = "values are not exact whole numbers"
            continue
        if (left - right) % modulus:
            example = {"at": _show(env), "left": f"{left % modulus} (mod {modulus})",
                       "right": f"{right % modulus} (mod {modulus})"}
            return _result("refuted", f"It fails{_where(env)}.", shown, tested + 1,
                           counterexample=example)
        tested += 1
    if tested < 10 or tested * 2 < len(points):
        return _result("inconclusive", f"Too few test points{': ' + problem if problem else ''}.",
                       shown, tested)
    return _result("survived", f"No counterexample found at {tested} test points.", shown, tested)


def _limit_memory():
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_AS, (2 * 1024**3, 2 * 1024**3))
    except (ImportError, ValueError, OSError):
        pass  # macOS does not support this limit; the time limit still applies.


if __name__ == "__main__":
    _limit_memory()
    print(json.dumps(_run(json.load(sys.stdin))))
